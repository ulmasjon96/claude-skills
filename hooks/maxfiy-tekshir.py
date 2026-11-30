#!/usr/bin/env python3
"""Maxfiy ma'lumotni (token, parol, kalit) qidiradi. Naqshlar faqat shu faylda turadi.

Ishlatilishi:
  1. pre-himoya.py (PreToolUse) Claude `git commit` qilmoqchi bo'lganda hook_xabari() ni
     chaqiradi. Topilma bo'lsa, commit exit 2 bilan bloklanadi.
  2. `python3 maxfiy-tekshir.py`: commit qilinayotgan o'zgarishlar (git diff --cached,
     faqat qo'shilgan qatorlar). Loyihadagi git pre-commit hook shunday chaqiradi.
  3. `python3 maxfiy-tekshir.py --hammasi`: git kuzatadigan barcha fayllar (/topshir).
  4. `python3 maxfiy-tekshir.py --tarix`: butun git tarixi (`git log -p --all`, faqat
     qo'shilgan qatorlar, merge commit'lar ham) va tarixda bo'lgan `.env` fayllari (/topshir,
     gitleaks bo'lmasa).
     Natija oldida commit hash'i turadi. Tarix o'zgartirilmaydi.
  5. `python3 maxfiy-tekshir.py <fayl>...`: berilgan fayllar to'liq.

Natija `fayl:qator  tur: qator` ko'rinishida, qiymat o'rnida ***. Qiymatning o'zi hech
qayerga chiqarilmaydi. Bo'sh va namunaviy qiymatlar (<parol>, ${VAR}, change_me ...)
topilma hisoblanmaydi.

Chiqish kodi (2-5-rejimlar): 0 topilma yo'q, 1 topilma bor, 2 tekshirib bo'lmadi. 5-rejimda
berilgan fayl tekshirilmasa (topilmadi, ikkilik, 2 MB dan katta) ham 2. `--hammasi` o'tkazgan
fayllar (ikkilik, 2 MB dan katta, node_modules, vendor, dist, build ichidagilar) stderr'da
"tekshirilmadi" deb aytiladi; `.env` fayllari ular ichida ham topiladi.
Test: hooks/test_maxfiy_tekshir.py
"""

import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import time

GIT_TIMEOUT = 10
# pre-himoya o'rnatadi: time.monotonic() bo'yicha oxirgi muddat. Hook timeout'i (15 s) o'tsa,
# Claude Code amalni tekshiruvsiz bajaradi, shuning uchun git chaqiruvlari jami shu muddatgacha.
# Muddat o'tsa TekshiruvXatosi: commit bloklanadi. CLI (git pre-commit) da None.
MUDDAT = None
KORSATISH_CHEGARASI = 20
QATOR_UZUNLIGI = 120
FAYL_CHEGARASI = 2 * 1024 * 1024
OTKAZILADIGAN_PAPKALAR = {"node_modules", "vendor", ".venv", "venv", "dist", "build", ".git"}

_CHEGARA = r"(?<![A-Za-z0-9])"
# (tur, naqsh, maxfiy qism guruhi). Guruh 0: butun moslik.
NAQSHLAR = [
    # Bir qatorda `\n` bilan yozilgan kalit (service account JSON): tanasi yopuvchi qo'shtirnoqqacha.
    ("private key", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----[^\"'`]*"), 0),
    ("Telegram bot token",
     re.compile(r"(?<![0-9])[0-9]{8,10}:[A-Za-z0-9_-]{35}(?![A-Za-z0-9_-])"), 0),
    ("AWS kaliti", re.compile(_CHEGARA + r"AKIA[0-9A-Z]{16}(?![0-9A-Z])"), 0),
    ("GitHub token", re.compile(_CHEGARA + r"gh[pousr]_[A-Za-z0-9]{36}"), 0),
    ("GitHub fine-grained token", re.compile(_CHEGARA + r"github_pat_[A-Za-z0-9_]{22,}"), 0),
    ("API kalit (sk-)", re.compile(_CHEGARA + r"sk-[A-Za-z0-9_-]{20,}"), 0),
    ("Stripe kaliti", re.compile(_CHEGARA + r"sk_live_[A-Za-z0-9]{20,}"), 0),
    ("Google API kaliti", re.compile(_CHEGARA + r"AIza[0-9A-Za-z_-]{35}"), 0),
    ("Slack token", re.compile(_CHEGARA + r"xox[abprs]-[A-Za-z0-9-]{10,}"), 0),
    # Django startproject kaliti: muhitdan o'qishning standart qiymati (default=...) bo'lsa ham topilma.
    ("Django kaliti (django-insecure-)", re.compile(r"django-insecure-[^\s\"'`]{10,}"), 0),
    ("JWT", re.compile(_CHEGARA + r"eyJ[A-Za-z0-9_-]{8,}\.eyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}"), 0),
    ("Authorization sarlavhasi",
     re.compile(r"(?i)authorization[\"']?\s*[:=]\s*[\"']?(?:bearer|basic|token)\s+([A-Za-z0-9._~+/=-]{8,})"),
     1),
    ("paroli bor ulanish satri", re.compile(r"[a-z][a-z0-9+.-]*://[^:/@\s]*:([^@/\s]+)@"), 1),
    ("qiymati bor parol, secret yoki token",
     re.compile(r"(?i)(?:password|passwd|secret(?:[_-]?key)?|signing[_-]?key|token|api[_-]?key"
                r"|private[_-]?key|access[_-]?key|merchant[_-]?key|service[_-]?role[_-]?key"
                r"|payme[_-]?(?:test[_-]?)?key)"
                r"[\"']?\s*[:=]\s*[\"']([^\"' ]{8,})[\"']"),
     1),
]
# Env andozalarida (.env.example) qiymat qo'shtirnoqsiz yoziladi, shuning uchun alohida qoida.
# O'zgaruvchi nomi shu so'zlar bilan TUGASHI kerak: ACCESS_TOKEN_EXPIRE_MINUTES topilma emas.
# SECRET_KEY, JWT_SECRET_KEY, SIGNING_KEY KEY bilan tugaydi, shuning uchun alohida.
ENV_QATOR = re.compile(
    r"^\s*(?:export\s+)?[A-Za-z0-9_]*"
    r"(?:PASSWORD|PASSWD|SECRET|SECRET_?KEY|SIGNING_?KEY|TOKEN|API_?KEY|PRIVATE_?KEY|ACCESS_?KEY"
    r"|MERCHANT_?KEY|SERVICE_ROLE_?KEY|PAYME_(?:TEST_)?KEY)\s*=(.*)$",
    re.I,
)
ENV_ANDOZA_OXIRI = (".example", ".sample", ".template")

# Konfiguratsiya fayllarida qiymat ko'pincha qo'shtirnoqsiz: compose'dagi `POSTGRES_PASSWORD: v`
# va `- API_KEY=v`, Dockerfile'dagi `ENV TOKEN=v` va `ENV TOKEN v`, `.sh` dagi `export SECRET=v`,
# ini'dagi `password = v`. Nom shu so'zlar bilan TUGASHI kerak (`*_FILE`, `token_ttl` topilma emas).
_MAXFIY_NOM = (r"[\"']?[A-Za-z0-9_.-]*(?:PASSWORD|PASSWD|SECRET|SECRET[_-]?KEY|SIGNING[_-]?KEY|TOKEN"
               r"|API[_-]?KEY|PRIVATE[_-]?KEY|ACCESS[_-]?KEY|MERCHANT[_-]?KEY|SERVICE[_-]?ROLE[_-]?KEY"
               r"|PAYME[_-]?(?:TEST[_-]?)?KEY)[\"']?")
KONFIG_QATOR = re.compile(r"^\s*(?:-\s+)?(?:(?:export|ENV|ARG)\s+)?" + _MAXFIY_NOM + r"\s*[:=](.*)$",
                          re.IGNORECASE)
DOCKER_ENV_QATOR = re.compile(r"^\s*ENV\s+" + _MAXFIY_NOM + r"\s+(\S.*)$", re.IGNORECASE)
# Log fayllarida (`app.log`, `app.log.1`) qiymat qo'shtirnoqsiz: `?token=v&`, `password=v` (A-013).
LOG_FAYL = re.compile(r"\.log(?:\.\d+)?$", re.IGNORECASE)
LOG_QATOR = re.compile(r"(?i)(?<![A-Za-z0-9])(?:password|passwd|pwd|secret|token|api[_-]?key"
                       r"|access[_-]?key)=([^\s&\"',;]{8,})")
KONFIG_KENGAYTMALAR = (".yml", ".yaml", ".sh", ".bash", ".zsh", ".ini", ".cfg", ".conf", ".toml",
                       ".properties")
KONFIG_MIN = 8  # qo'shtirnoqli qoida kabi: `write`, `true` kabi qisqa qiymatlar topilma emas
# Qiymat emas, havola: `$VAR`, `$(buyruq)`, `` `buyruq` ``, YAML tegi (`!vault`) va alias (`*nom`).
KONFIG_HAVOLA_BOSHI = ("$", "`", "!", "*")

NAMUNA_TOLIQ = re.compile(
    r"<[^>]*>|\$\{[^}]*\}|\$[A-Za-z_][A-Za-z0-9_]*|\{\{.*\}\}|\{[^{}]*\}|%\([^)]*\)s|%s|\*+|\.{3,}|…"
)
NAMUNA_SOZLAR = ("example", "namuna", "misol", "placeholder", "changeme", "change_me",
                 "change-me", "your_", "your-", "dummy", "xxxx", "<", "${")
# `postgres`: CI va dev compose'dagi standart parol (`POSTGRES_PASSWORD: postgres`), maxfiy emas.
NAMUNA_ANIQ = {"password", "passwd", "parol", "secret", "token", "pass", "none", "null",
               "changeit", "postgres"}

ADD_INTERAKTIV = {"-p", "--patch", "-i", "--interactive", "-e", "--edit", "-n", "--dry-run"}
COMMIT_QIYMATLI = {"-m", "-F", "-C", "-c", "-t", "--message", "--file", "--reuse-message",
                   "--reedit-message", "--template", "--author", "--date", "--fixup", "--squash",
                   "--cleanup", "--trailer", "--pathspec-from-file"}
COMMIT_QISQA_QIYMATLI = set("mFCct")
DIFF_YOL_ARGS = ("--src-prefix=a/", "--dst-prefix=b/", "--no-relative")
HUNK = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,\d+)? @@")

HOOK_XABAR = (
    "Bloklandi (pre-himoya hook): commit qilinayotgan o'zgarishlarda maxfiy ma'lumot topildi:\n"
    "{}\n"
    "Qiymatni kodga yozma: uni `.env` ga ko'chirish va qiymatini o'zi yozishini foydalanuvchiga ayt, "
    "kod uni muhit o'zgaruvchisidan o'qisin. `.env.example` da qiymat bo'sh yoki `<...>` ko'rinishida "
    "bo'lsin. Tuzatib, faylni qayta stage qil. Topilma noto'g'ri bo'lsa, foydalanuvchidan commit'ni "
    "o'zi qilishini so'ra."
)
GIT_HOOK_XABAR = (
    "Commit to'xtatildi (maxfiy-tekshir): maxfiy ma'lumot topildi:\n"
    "{}\n"
    "Qiymatni .env ga ko'chiring, .env.example da bo'sh yoki <...> qiymat qoldiring va faylni qayta "
    "stage qiling.\n"
    "Topilma noto'g'ri bo'lsa: git commit --no-verify"
)


class TekshiruvXatosi(Exception):
    pass


def git(gdir, args, muhit=None, xato_mumkin=False):
    timeout = GIT_TIMEOUT
    if MUDDAT is not None:
        timeout = min(timeout, MUDDAT - time.monotonic())
        if timeout <= 0:
            raise TekshiruvXatosi(f"git {args[0]}: tekshiruv muddati tugadi")
    try:
        r = subprocess.run(["git", "-C", gdir, "-c", "core.quotePath=false", *args],
                           capture_output=True, text=True, encoding="utf-8", errors="replace",
                           timeout=timeout, env=muhit)
    except subprocess.TimeoutExpired as xato:
        # TekshiruvXatosi: repo_ildizi() uni "git repo emas" deb yutib yubormaydi.
        raise TekshiruvXatosi(f"git {args[0]}: {timeout:.1f} s da tugamadi") from xato
    if r.returncode != 0 and not xato_mumkin:
        raise TekshiruvXatosi(f"git {args[0]}: {r.stderr.strip()[:200]}")
    return r.stdout


def namunami(qiymat):
    """Bo'sh yoki namunaviy qiymat (`<parol>`, `${VAR}`, `change_me` ...) bo'lsa True."""
    q = qiymat.strip().strip("\"'").strip()
    if not q:
        return True
    k = q.lower()
    return bool(NAMUNA_TOLIQ.fullmatch(q)) or k in NAMUNA_ANIQ or any(s in k for s in NAMUNA_SOZLAR)


def env_nomimi(nom):
    """pre-himoya `env_faylmi` bilan bir xil qoida: `.env`, `.envrc`, `.env.*`, `*.env`."""
    return nom in (".env", ".envrc") or nom.startswith(".env.") or nom.endswith(".env")


def env_faylmi(yol):
    """`.env`, `.env.local`, `prod.env`, `.envrc` kabi haqiqiy env fayli bo'lsa True (andozalar emas).

    `env.py` (Alembic), `env.ts`, `env.d.ts` env fayli emas: ular kod sifatida tekshiriladi.
    """
    nom = os.path.basename(yol).lower()
    return env_nomimi(nom) and not nom.endswith(ENV_ANDOZA_OXIRI)


def env_andozami(yol):
    """`.env.example`, `prod.env.sample`, `env.example` kabi andoza bo'lsa True."""
    nom = os.path.basename(yol).lower()
    for oxir in ENV_ANDOZA_OXIRI:
        if nom.endswith(oxir):
            asos = nom[: -len(oxir)]
            return asos == "env" or env_nomimi(asos)
    return False


def konfig_faylmi(yol):
    """Qo'shtirnoqsiz `KALIT: qiymat` / `KALIT=qiymat` qoidasi qo'llanadigan fayl."""
    nom = os.path.basename(yol).lower()
    return (nom.endswith(KONFIG_KENGAYTMALAR) or nom.startswith(("dockerfile", "containerfile"))
            or nom.endswith(".dockerfile"))


def konfig_qiymatimi(qiymat):
    """Konfiguratsiyadagi qo'shtirnoqsiz qiymat haqiqiy maxfiy qiymatga o'xshasa True."""
    q = qiymat.strip().strip("\"'")
    return (len(q) >= KONFIG_MIN and not namunami(q) and not q.startswith(KONFIG_HAVOLA_BOSHI)
            and "$(" not in q)


def env_qiymat_oraligi(m):
    """ENV_QATOR mosligidan qiymatning (bosh, oxir) oralig'i: qo'shtirnoq va izohsiz."""
    bosh, xom = m.start(1), m.group(1)
    ochiq = len(xom) - len(xom.lstrip())
    bosh, xom = bosh + ochiq, xom.lstrip()
    if xom[:1] in ("'", '"'):
        yopish = xom.find(xom[0], 1)
        ichki = xom[1:yopish] if yopish > 0 else xom[1:]
        return bosh + 1, bosh + 1 + len(ichki)
    ichki = re.split(r"\s+#", xom, maxsplit=1)[0].rstrip()
    return bosh, bosh + len(ichki)


def maskala(qator, oraliqlar):
    """Oraliqlarni `***` qiladi. Yashirilgan qiymat qatorda yana uchrasa, u ham (A-011):
    `-e PAROL=<p> -e URL=postgres://u:<p>@db` da ikkala nusxa."""
    oraliqlar = list(oraliqlar)
    for qiymat in {qator[b:e] for b, e in oraliqlar if e - b >= 4}:
        i = qator.find(qiymat)
        while i != -1:
            oraliqlar.append((i, i + len(qiymat)))
            i = qator.find(qiymat, i + 1)
    birlashgan = []
    for bosh, oxir in sorted(oraliqlar):
        if birlashgan and bosh <= birlashgan[-1][1]:
            birlashgan[-1][1] = max(birlashgan[-1][1], oxir)
        else:
            birlashgan.append([bosh, oxir])
    for bosh, oxir in reversed(birlashgan):
        qator = qator[:bosh] + "***" + qator[oxir:]
    qator = qator.strip()
    return qator if len(qator) <= QATOR_UZUNLIGI else qator[:QATOR_UZUNLIGI] + "…"


def qatorni_tekshir(yol, raqam, qator):
    """Qatorda maxfiy qiymat bo'lsa, `fayl:qator  tur: ***` matnini qaytaradi."""
    turlar, oraliqlar = [], []
    for tur, naqsh, guruh in NAQSHLAR:
        for m in naqsh.finditer(qator):
            if namunami(m.group(guruh)):
                continue
            oraliqlar.append(m.span(guruh))
            if tur not in turlar:
                turlar.append(tur)
    if env_andozami(yol):
        m = ENV_QATOR.match(qator)
        if m:
            bosh, oxir = env_qiymat_oraligi(m)
            if not namunami(qator[bosh:oxir]):
                oraliqlar.append((bosh, oxir))
                turlar.append("qiymati bor maxfiy o'zgaruvchi")
    elif not turlar and konfig_faylmi(yol):
        m = KONFIG_QATOR.match(qator) or DOCKER_ENV_QATOR.match(qator)
        if m:
            bosh, oxir = env_qiymat_oraligi(m)
            if konfig_qiymatimi(qator[bosh:oxir]):
                oraliqlar.append((bosh, oxir))
                turlar.append("qiymati bor maxfiy o'zgaruvchi")
    elif not turlar and LOG_FAYL.search(yol):
        for m in LOG_QATOR.finditer(qator):
            if not namunami(m.group(1)):
                oraliqlar.append(m.span(1))
                if not turlar:
                    turlar.append("logdagi maxfiy qiymat")
    if not turlar:
        return None
    return f"{yol}:{raqam}  {', '.join(turlar)}: {maskala(qator, oraliqlar)}"


def env_topilmasi(yol):
    """Kuzatilayotgan faylga `.gitignore` ta'sir qilmaydi: indeksdan ham chiqariladi (A-076)."""
    return (f"{yol}  `.env` fayli: u git'ga tushmasligi kerak (.gitignore ga qo'shing va indeksdan "
            f"chiqaring: `git rm --cached {shlex.quote(yol)}`; commit'larga tushgan bo'lsa: /git-yordam)")


C_ESCAPE = {"a": 7, "b": 8, "t": 9, "n": 10, "v": 11, "f": 12, "r": 13}


def diff_yoli(q):
    """`+++ b/yo'l` qatoridagi yo'l yoki None (A-014). Bo'sh joyli yo'l oxiridagi TAB olinadi,
    qo'shtirnoqli nomdagi C-escape (`\\"`, `\\303\\251`) ochiladi."""
    nom = q[4:].rstrip("\t")
    if len(nom) >= 2 and nom[0] == nom[-1] == '"':
        ichki, baytlar, i = nom[1:-1], bytearray(), 0
        while i < len(ichki):
            if ichki[i] == "\\" and i + 1 < len(ichki):
                sakkizlik = re.match(r"[0-7]{3}", ichki[i + 1:i + 4])
                if sakkizlik:
                    baytlar.append(int(sakkizlik.group(), 8))
                    i += 4
                    continue
                baytlar.append(C_ESCAPE.get(ichki[i + 1], ord(ichki[i + 1]) & 0xFF))
                i += 2
                continue
            baytlar += ichki[i].encode("utf-8")
            i += 1
        nom = baytlar.decode("utf-8", errors="replace")
    if nom == "/dev/null":
        return None
    return nom[2:] if nom.startswith("b/") else nom


def diff_qatorlari(diff):
    """`git diff -U0` matnidan qo'shilgan qatorlar: (fayl, qator raqami, matn)."""
    yol, raqam, hunkda = None, 0, False
    for q in diff.split("\n"):
        if q.startswith("diff --git "):
            yol, hunkda = None, False
        elif not hunkda:
            if q.startswith("+++ "):
                yol = diff_yoli(q)
            elif q.startswith("@@"):
                m = HUNK.match(q)
                raqam, hunkda = (int(m.group(1)) if m else 0), True
        elif q.startswith("@@"):
            m = HUNK.match(q)
            raqam = int(m.group(1)) if m else 0
        elif q.startswith("+"):
            if yol:
                yield yol, raqam, q[1:]
            raqam += 1
        elif q.startswith(" "):
            raqam += 1


def commit_tahlili(args):
    """`git commit` argumentlaridan: (-a/--all bormi, fayl yo'llari)."""
    hammasi, yollar, i = False, [], 0
    while i < len(args):
        a = args[i]
        if a == "--":
            yollar.extend(args[i + 1:])
            break
        if a.startswith("--"):
            if a == "--all":
                hammasi = True
            elif a in COMMIT_QIYMATLI:
                i += 1
        elif a.startswith("-") and len(a) > 1:
            for j, c in enumerate(a[1:], start=1):
                if c == "a":
                    hammasi = True
                if c in COMMIT_QISQA_QIYMATLI:
                    if j == len(a) - 1:
                        i += 1
                    break
        else:
            yollar.append(a)
        i += 1
    return hammasi, yollar


def repo_ildizi(gdir):
    try:
        ildiz = git(gdir, ["rev-parse", "--show-toplevel"], xato_mumkin=True).strip()
    except (OSError, subprocess.SubprocessError):
        return None
    return os.path.realpath(ildiz) if ildiz else None


def commit_diffi(gdir, add_buyruqlari=(), commit_args=()):
    """Commit'ga kiradigan o'zgarishlar: (diff matni, fayl nomlari).

    PreToolUse paytida bir buyruqdagi `git add` hali bajarilmagan bo'ladi. Shuning uchun
    ular indeksning vaqtinchalik nusxasida (GIT_INDEX_FILE) takrorlanadi. Haqiqiy indeksga
    tegilmaydi.
    """
    ildiz = repo_ildizi(gdir)
    qoshimcha = [(d, a) for d, a in add_buyruqlari
                 if not ADD_INTERAKTIV.intersection(a) and repo_ildizi(d) == ildiz]
    hammasi, yollar = commit_tahlili(list(commit_args))
    if hammasi:
        qoshimcha.append((gdir, ["-u"]))
    if yollar:
        qoshimcha.append((gdir, ["--", *yollar]))
    # diff.mnemonicPrefix, diff.noprefix va diff.relative sozlamalaridan qat'i nazar (A-014).
    diff_args = ["diff", "--cached", "--no-color", "--no-ext-diff", "--no-textconv", "-U0",
                 "--diff-filter=ACMR", *DIFF_YOL_ARGS]
    nom_args = ["diff", "--cached", "--name-only", "-z", "--diff-filter=ACMR", "--no-relative"]
    if not qoshimcha:
        return git(gdir, diff_args), git(gdir, nom_args)

    asl = git(gdir, ["rev-parse", "--git-path", "index"]).strip()
    asl = asl if os.path.isabs(asl) else os.path.join(gdir, asl)
    fd, vaqtincha = tempfile.mkstemp(prefix="maxfiy-index-")
    os.close(fd)
    try:
        if os.path.exists(asl):
            shutil.copyfile(asl, vaqtincha)
        else:
            os.unlink(vaqtincha)  # yangi repo: indeksni git o'zi yaratadi
        muhit = {**os.environ, "GIT_INDEX_FILE": vaqtincha}
        for d, a in qoshimcha:
            git(d, ["add", *a], muhit=muhit, xato_mumkin=True)
        return git(gdir, diff_args, muhit=muhit), git(gdir, nom_args, muhit=muhit)
    finally:
        for f in (vaqtincha, vaqtincha + ".lock"):
            if os.path.exists(f):
                os.unlink(f)


def diffni_tekshir(diff, nomlar):
    env_fayllar = [n for n in nomlar.split("\0") if n and env_faylmi(n)]
    topilmalar = [env_topilmasi(n) for n in env_fayllar]
    for yol, raqam, qator in diff_qatorlari(diff):
        if yol not in env_fayllar:
            t = qatorni_tekshir(yol, raqam, qator)
            if t:
                topilmalar.append(t)
    return topilmalar


IKKILIK = "ikkilik fayl"
OTKAZILGAN_PAPKA = "node_modules, vendor, .venv, dist, build ichida"
KATTA = f"{FAYL_CHEGARASI // (1024 * 1024)} MB dan katta: bo'laklab tekshiring (`split -C 2M`)"


def faylni_tekshir(toliq_yol, korinadigan_yol):
    """Faylni to'liq tekshiradi: (topilmalar, tekshirilmagan bo'lsa sababi yoki None) (A-015)."""
    if os.path.islink(toliq_yol):
        return [], "symlink"
    if not os.path.exists(toliq_yol):
        return [], "fayl topilmadi"
    if not os.path.isfile(toliq_yol):
        return [], "oddiy fayl emas"
    if os.path.getsize(toliq_yol) > FAYL_CHEGARASI:
        return [], KATTA
    with open(toliq_yol, "rb") as f:
        baytlar = f.read()
    if b"\0" in baytlar[:8000]:
        return [], IKKILIK
    topilmalar = []
    for raqam, qator in enumerate(baytlar.decode("utf-8", errors="replace").splitlines(), start=1):
        t = qatorni_tekshir(korinadigan_yol, raqam, qator)
        if t:
            topilmalar.append(t)
    return topilmalar, None


def hammasini_tekshir(gdir):
    """git kuzatadigan barcha fayllar: (topilmalar, [(tekshirilmagan fayl, sabab)]). node_modules,
    vendor, .venv, dist, build ichidagi fayllar o'tkaziladi, lekin `.env` ular ichida ham (A-016)."""
    ildiz = git(gdir, ["rev-parse", "--show-toplevel"]).strip()
    topilmalar, otkazilgan = [], []
    for n in git(ildiz, ["ls-files", "-z"]).split("\0"):
        if not n:
            continue
        if env_faylmi(n):
            topilmalar.append(env_topilmasi(n))
            continue
        if OTKAZILADIGAN_PAPKALAR.intersection(n.split("/")[:-1]):
            otkazilgan.append((n, OTKAZILGAN_PAPKA))
            continue
        t, sabab = faylni_tekshir(os.path.join(ildiz, n), n)
        topilmalar.extend(t)
        if sabab:
            otkazilgan.append((n, sabab))
    return topilmalar, otkazilgan


def otkazilganlar_matni(otkazilgan):
    """Tekshirilmagan fayllar: ikkilik va o'tkaziladigan papkadagilar soni, qolganlari ro'yxat bilan."""
    sanoq = {}
    for _, sabab in otkazilgan:
        if sabab in (IKKILIK, OTKAZILGAN_PAPKA):
            sanoq[sabab] = sanoq.get(sabab, 0) + 1
    matn = f"maxfiy-tekshir: tekshirilmadi: {len(otkazilgan)} ta fayl"
    if sanoq:
        matn += " (" + ", ".join(f"{n} ta {s}" for s, n in sanoq.items()) + ")"
    boshqalar = [f"{y} ({s})" for y, s in otkazilgan if s not in (IKKILIK, OTKAZILGAN_PAPKA)]
    return matn + (":\n" + royxat(boshqalar, len(boshqalar)) if boshqalar else "")


COMMIT_BELGI = "\x01"  # `git log --format` dagi commit qatori: diff qatorlari bunday boshlanmaydi


def tarix_qismini_tekshir(commit, qatorlar, topilmalar, korilgan):
    """Bitta commit diff'idagi qo'shilgan qatorlar. Bir xil topilma faqat bir marta yoziladi."""
    for yol, raqam, qator in diff_qatorlari("\n".join(qatorlar)):
        if env_faylmi(yol):
            t = env_topilmasi(yol)
        elif OTKAZILADIGAN_PAPKALAR.intersection(yol.split("/")[:-1]):
            continue
        else:
            t = qatorni_tekshir(yol, raqam, qator)
        if t and t not in korilgan:
            korilgan.add(t)
            topilmalar.append(f"{commit} {t}")


def tarixni_tekshir(gdir):
    """Barcha branch va teglar tarixi: `git log -p --all` ning qo'shilgan qatorlari. Merge commit
    birinchi ota-commit'ga nisbatan olinadi (`--diff-merges=first-parent`, A-077): konflikt
    yechimida qo'shilgan qiymat faqat shu diff'da ko'rinadi. Takroriy topilmani `korilgan` tushiradi.

    Chiqish qatorma-qator o'qiladi, xotirada faqat joriy commit diff'i turadi. Hech narsa yozilmaydi.
    """
    ildiz = git(gdir, ["rev-parse", "--show-toplevel"]).strip()
    buyruq = ["git", "-C", ildiz, "-c", "core.quotePath=false", "log", "--all", "-p", "-U0",
              "--diff-merges=first-parent", "--no-color", "--no-ext-diff", "--no-textconv", *DIFF_YOL_ARGS,
              f"--format={COMMIT_BELGI}%h"]
    topilmalar, korilgan, commit, qatorlar = [], set(), None, []
    with tempfile.TemporaryFile() as xatolar:
        with subprocess.Popen(buyruq, stdout=subprocess.PIPE, stderr=xatolar, text=True,
                              encoding="utf-8", errors="replace") as jarayon:
            for q in jarayon.stdout:
                q = q.rstrip("\n")
                if q.startswith(COMMIT_BELGI):
                    if commit:
                        tarix_qismini_tekshir(commit, qatorlar, topilmalar, korilgan)
                    commit, qatorlar = q[1:], []
                else:
                    qatorlar.append(q)
        if commit:
            tarix_qismini_tekshir(commit, qatorlar, topilmalar, korilgan)
        if jarayon.returncode != 0:
            xatolar.seek(0)
            matn = xatolar.read().decode("utf-8", "replace").strip()[:200]
            raise TekshiruvXatosi(f"git log: {matn}")
    return topilmalar


def royxat(topilmalar, chegara=KORSATISH_CHEGARASI):
    qatorlar = [f"  {t}" for t in topilmalar[:chegara]]
    if len(topilmalar) > chegara:
        qatorlar.append(f"  ... va yana {len(topilmalar) - chegara} ta")
    return "\n".join(qatorlar)


def hook_xabari(gdir, add_buyruqlari=(), commit_args=()):
    """pre-himoya uchun: topilma bo'lsa bloklash matni, aks holda None.

    add_buyruqlari: shu buyruqda commit'dan oldin kelgan `git add` lar, [(papka, argumentlar)].
    Tekshirib bo'lmasa, istisno ko'tariladi va pre-himoya commit'ni bloklaydi.
    """
    if repo_ildizi(gdir) is None:
        return None  # git repo emas: commit baribir bajarilmaydi
    topilmalar = diffni_tekshir(*commit_diffi(gdir, add_buyruqlari, commit_args))
    return HOOK_XABAR.format(royxat(topilmalar)) if topilmalar else None


def main(argv):
    if argv[:1] in (["-h"], ["--help"]):
        print(__doc__)
        return 0
    otkazilgan = []
    try:
        if argv[:1] == ["--hammasi"]:
            topilmalar, otkazilgan = hammasini_tekshir(os.getcwd())
        elif argv[:1] == ["--tarix"]:
            topilmalar = tarixni_tekshir(os.getcwd())
        elif argv:
            topilmalar = []
            for yol in argv:
                t, sabab = faylni_tekshir(yol, yol)
                topilmalar.extend(t)
                if sabab:
                    otkazilgan.append((yol, sabab))
        else:
            topilmalar = diffni_tekshir(*commit_diffi(os.getcwd()))
    except (TekshiruvXatosi, OSError, subprocess.SubprocessError) as xato:
        print(f"maxfiy-tekshir: tekshirib bo'lmadi: {xato}", file=sys.stderr)
        return 2
    if not argv:
        if topilmalar:
            print(GIT_HOOK_XABAR.format(royxat(topilmalar)), file=sys.stderr)
            return 1
        return 0
    if otkazilgan:
        print(otkazilganlar_matni(otkazilgan), file=sys.stderr)
    if topilmalar:
        print(f"Maxfiy ma'lumot nomzodlari ({len(topilmalar)} ta):\n"
              f"{royxat(topilmalar, len(topilmalar))}")
        return 1
    if otkazilgan and argv[0] not in ("--hammasi", "--tarix"):
        return 2  # berilgan fayl tekshirilmadi: "toza" emas (A-015)
    print("Maxfiy ma'lumot topilmadi.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
