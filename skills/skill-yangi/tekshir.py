#!/usr/bin/env python3
"""claude-tizim skill'larini README 3.1 tekshiruv ro'yxati bo'yicha tekshiradi.

Ishlatish:
  python3 tekshir.py <skill papkasi yoki nomi> ...   tanlangan skill'lar
  python3 tekshir.py --hammasi                         skills/ dagi barcha skill'lar
  python3 tekshir.py --havolalar                       repo'dagi barcha .md havolalari va #anchor'lar,
                                                       `~/.claude/...` yo'llari va "`fayl.md`, N-bo'lim" havolalari
  Bayroqlarni birga berish mumkin: --hammasi --havolalar

Chiqish kodi: 0 xato yo'q (ogohlantirish bo'lishi mumkin), 1 xato bor, 2 noto'g'ri ishlatish.
Faqat Python standart kutubxonasi. Hech narsani o'zgartirmaydi.
"""

import os
import re
import stat
import subprocess
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
SKILLS = os.path.join(REPO, "skills")
MAJBURIY = ("name", "description", "argument-hint", "disable-model-invocation", "allowed-tools")
NOM_NAQSH = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
BAND_NOMLAR = {"synced"}
MAX_QATOR = 100
MAX_TAVSIF = 1536
VAQT_NAQSH = re.compile(r"\b20\d\d\b|@v\d+|\bv\d+\.\d+|\b\d+\.\d+\.\d+\b")
HAVOLA = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
# Kod bloki chegarasi (CommonMark): kamida 3 ta ` yoki ~, keyin info satri.
FENCE = re.compile(r"^\s*(`{3,}|~{3,})(.*)$")
SKIP_PAPKA = {".git", "node_modules", "__pycache__", ".venv"}
# Skill ichidagi andoza papkalari: ulardagi .md fayllar yordamchi emas, loyihaga nusxalanadigan andoza.
ANDOZA_PAPKA = {"fayllar", "andozalar"}
# `~/.claude/<papka>/...` repo'dagi shu papkaga symlink orqali ulanadi (README, 1-bo'lim).
CLAUDE_YOL = re.compile(r"~/\.claude/((?:umumiy|shablonlar|skills|hooks|agents)(?:/[^\s`'\")\]>,;|]*)?|CLAUDE\.md)")
SKILL_DIR_YOL = re.compile(r"\$\{CLAUDE_SKILL_DIR\}/([^\s`'\")\]>,;|]+)")
# "`ish-tartibi.md`, 4-bo'lim", "`postgres.md` ning 4-bo'limi", "`redis.md` (5–6-bo'limlar)".
BOLIM_HAVOLA = re.compile(r"`([A-Za-z0-9_./~-]+\.md)`((?:\s|,|\(|ning|va|–|\d|\.)*?\d)-bo'lim")


def frontmatter(qatorlar):
    """(maydonlar, oxirgi_qator_indeksi) yoki (None, 0)."""
    if not qatorlar or qatorlar[0].strip() != "---":
        return None, 0
    maydon = {}
    for i, q in enumerate(qatorlar[1:], start=1):
        if q.strip() == "---":
            return maydon, i
        m = re.match(r"^([A-Za-z_-]+):\s*(.*)$", q)
        if m:
            maydon[m.group(1)] = m.group(2).strip().strip("\"'")
    return None, 0


def kod_holati(qatorlar):
    """Har qator uchun (raqam, qator, kodmi): chegara qatorlari ham kod hisoblanadi.

    CommonMark qoidasi: blokni faqat ochuvchi bilan bir xil belgidagi (` yoki ~), kamida shunday
    uzunlikdagi va info satrsiz chegara yopadi. Shuning uchun ```` ichidagi ``` blokni yopmaydi.
    Backtick chegaraning info satrida backtick bo'lmaydi (```a``` chegara emas).
    """
    ochuvchi = None
    for n, q in enumerate(qatorlar, start=1):
        m = FENCE.match(q)
        if ochuvchi is None:
            if m and not (m.group(1)[0] == "`" and "`" in m.group(2)):
                ochuvchi = m.group(1)
                yield n, q, True
            else:
                yield n, q, False
            continue
        if m and m.group(1)[0] == ochuvchi[0] and len(m.group(1)) >= len(ochuvchi) and not m.group(2).strip():
            ochuvchi = None
        yield n, q, True


def kod_tashqarisi(qatorlar):
    """Kod bloklaridan tashqaridagi (raqam, qator) juftlari; inline kod olib tashlanadi."""
    for n, q, kodmi in kod_holati(qatorlar):
        if not kodmi:
            yield n, re.sub(r"`[^`]*`", "", q)


def nisbiy_havolalar(qatorlar):
    for n, q in kod_tashqarisi(qatorlar):
        for m in HAVOLA.finditer(q):
            nishon = m.group(1).strip().split(" ")[0].strip("<>")
            if not nishon or re.match(r"^[a-z]+:", nishon) or nishon.startswith(("/", "~")):
                continue
            if any(c in nishon for c in "<>${}*"):
                continue  # o'rinbosar yoki andoza
            yield n, nishon


def skill_tekshir(papka):
    xato, ogoh = [], []
    nom = os.path.basename(os.path.normpath(papka))
    yol = os.path.join(papka, "SKILL.md")
    if not os.path.isfile(yol):
        return [f"{yol} topilmadi"], []
    with open(yol, encoding="utf-8") as f:
        qatorlar = f.read().splitlines()

    maydon, oxiri = frontmatter(qatorlar)
    if maydon is None:
        xato.append("frontmatter 1-qatordagi `---` dan boshlanib, `---` bilan yopilishi kerak")
        maydon = {}
    for k in MAJBURIY:
        if k not in maydon:
            xato.append(f"frontmatter'da `{k}` yo'q")
    if maydon.get("name") and maydon["name"] != nom:
        xato.append(f"`name: {maydon['name']}` papka nomiga (`{nom}`) teng emas")
    if not NOM_NAQSH.match(nom) or nom in BAND_NOMLAR:
        xato.append(f"nom `{nom}`: kichik lotin harflari va tire bilan bo'lishi, `synced` bo'lmasligi kerak")
    tavsif = maydon.get("description", "")
    if tavsif and "Qachon:" not in tavsif:
        xato.append("`description` da \"Qachon:\" yo'q")
    if len(tavsif) > MAX_TAVSIF:
        ogoh.append(f"`description` {len(tavsif)} belgi, {MAX_TAVSIF} dan keyin kesiladi")
    if "disable-model-invocation" in maydon and maydon["disable-model-invocation"] != "true":
        xato.append("`disable-model-invocation: true` bo'lishi kerak")

    if len(qatorlar) > MAX_QATOR:
        xato.append(f"SKILL.md {len(qatorlar)} qator, ko'pi bilan {MAX_QATOR}")
    tana = qatorlar[oxiri + 1:]
    if not any(FENCE.match(q) for q in tana):
        xato.append("kod bloki bilan misol yo'q")

    havola_qilingan = set()
    for n, nishon in nisbiy_havolalar(qatorlar):
        fayl = nishon.split("#")[0]
        if not fayl:
            continue
        toliq = os.path.normpath(os.path.join(papka, fayl))
        havola_qilingan.add(toliq)
        if not os.path.exists(toliq):
            xato.append(f"SKILL.md:{n}: havola qilingan fayl yo'q: {fayl}")

    for ildiz, papkalar, fayllar in os.walk(papka):
        papkalar[:] = [p for p in papkalar if p not in SKIP_PAPKA | ANDOZA_PAPKA]
        for f in fayllar:
            if not f.endswith(".md") or f == "SKILL.md":
                continue
            toliq = os.path.normpath(os.path.join(ildiz, f))
            nisbiy = os.path.relpath(toliq, papka)
            if os.path.normpath(ildiz) != os.path.normpath(papka):
                ogoh.append(f"{nisbiy}: yordamchi fayl ichki papkada, bir darajada bo'lishi kerak")
            elif toliq not in havola_qilingan:
                ogoh.append(f"{nisbiy}: SKILL.md dan havola yo'q")

    for n, q in kod_tashqarisi(qatorlar[oxiri + 1:]):
        if VAQT_NAQSH.search(q):
            ogoh.append(f"SKILL.md:{n + oxiri + 1}: vaqtga bog'liq bo'lishi mumkin: {q.strip()[:80]}")
    return xato, ogoh


def slug(matn):
    """GitHub uslubidagi anchor."""
    matn = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", matn)
    matn = re.sub(r"(`+) ?(.*?) ?\1", r"\2", matn)  # kod span ko'rsatilganidek: chetdagi bitta bo'sh joysiz
    matn = re.sub(r"[^\w\- ]", "", matn.strip().lower())
    return matn.replace(" ", "-")


def anchorlar(qatorlar):
    natija, sanoq = set(), {}
    for _, q, kodmi in kod_holati(qatorlar):
        m = None if kodmi else re.match(r"^#{1,6}\s+(.*?)\s*#*\s*$", q)
        if m:
            s = slug(m.group(1))
            if s in sanoq:
                sanoq[s] += 1
                s = f"{s}-{sanoq[s]}"
            else:
                sanoq[s] = 0
            natija.add(s)
    return natija


def tizim_faylimi(nisbiy):
    """Tizim fayllari: qollanma/ dan faqat 10-ish-tizimi.md (qolganlari Claude Code'ning umumiy qo'llanmasi)."""
    return not nisbiy.startswith("qollanma/") or nisbiy == "qollanma/10-ish-tizimi.md"


def skill_papkasi(yol):
    """skills/<nom>/... ichidagi fayl uchun skill papkasi, aks holda None."""
    qism = os.path.relpath(yol, REPO).split(os.sep)
    return os.path.join(REPO, "skills", qism[1]) if len(qism) > 2 and qism[0] == "skills" else None


def bolim_fayli(nom, manba):
    """Bo'lim havolasidagi fayl nomini repo'dagi faylga aylantiradi; aniqlanmasa None."""
    if nom.startswith("~/.claude/"):
        toliq = os.path.join(REPO, nom[len("~/.claude/"):])
        return toliq if os.path.isfile(toliq) else None
    if "/" in nom:
        toliq = os.path.join(REPO, nom)
        return toliq if os.path.isfile(toliq) else None
    nomzodlar = [os.path.join(os.path.dirname(manba), nom)]
    skill = skill_papkasi(manba)
    if skill:
        nomzodlar.append(os.path.join(skill, nom))
    nomzodlar += [os.path.join(REPO, "umumiy", nom), os.path.join(REPO, nom)]
    for n in nomzodlar:
        if os.path.isfile(n):
            return n
    boshqa = [os.path.join(SKILLS, d, nom) for d in os.listdir(SKILLS)
              if os.path.isfile(os.path.join(SKILLS, d, nom))]
    return boshqa[0] if len(boshqa) == 1 else None  # bir nechta skill'da bo'lsa, noaniq


def bolim_raqamlari(qatorlar):
    """`## 4. Sarlavha`, `### 1.2. Sarlavha` ko'rinishidagi bo'lim raqamlari."""
    natija = set()
    for _, q, kodmi in kod_holati(qatorlar):
        m = None if kodmi else re.match(r"^#{1,6}\s+(\d+(?:\.\d+)*)\.?\s", q)
        if m:
            natija.add(m.group(1))
    return natija


def yol_va_bolim_tekshir(yol, qatorlar, oqi):
    """`~/.claude/...`, `${CLAUDE_SKILL_DIR}/...` yo'llari va "`fayl.md`, N-bo'lim" havolalari."""
    xato, joy0 = [], os.path.relpath(yol, REPO)
    skill = skill_papkasi(yol)
    for n, q in enumerate(qatorlar, start=1):
        joy = f"{joy0}:{n}"
        # `@~/.claude/...` import namunasi (README 3.2 dagi faraziy tur) tekshirilmaydi.
        nomzodlar = [(m.group(0), m.group(1), REPO) for m in CLAUDE_YOL.finditer(q)
                     if q[m.start() - 1:m.start()] != "@"]
        if skill:
            nomzodlar += [(m.group(0), m.group(1), skill) for m in SKILL_DIR_YOL.finditer(q)]
        for asl, ichki, asos in nomzodlar:
            ichki = ichki.rstrip(".:")
            if any(c in ichki for c in "<>*${}") or ichki.startswith("skills/synced"):
                continue  # o'rinbosar, glob yoki claude.ai sinxronlaydigan papka
            if not os.path.exists(os.path.join(asos, ichki)):
                xato.append(f"{joy}: yo'l yo'q: {asl.rstrip('.:')}")
        for m in BOLIM_HAVOLA.finditer(q):
            maqsad = bolim_fayli(m.group(1), yol)
            if not maqsad:
                continue  # loyiha fayli (docs/...) yoki noaniq nom
            bor = bolim_raqamlari(oqi(maqsad))
            for r in re.findall(r"\d+(?:\.\d+)?", m.group(2)):
                if r not in bor:
                    xato.append(f"{joy}: `{m.group(1)}` da {r}-bo'lim yo'q")
    return xato


def kuzatilganlar():
    """git kuzatadigan fayllar (REPO ga nisbatan). git yo'q yoki REPO repo emas: bo'sh to'plam."""
    try:
        r = subprocess.run(["git", "-C", REPO, "ls-files", "-z"], capture_output=True, text=True,
                           timeout=30, check=False)
    except (OSError, subprocess.SubprocessError):
        return set()
    return set(r.stdout.split("\0")) - {""} if r.returncode == 0 else set()


def oddiy_oqiladigan(yol):
    """Oddiy fayl va o'qiladi. Sandbox placeholder'i (/dev/null char device) yoki FIFO: False."""
    try:
        return stat.S_ISREG(os.stat(yol).st_mode) and os.access(yol, os.R_OK)
    except OSError:
        return False


def havolalar_tekshir():
    """(fayllar soni, xatolar, o'tkazilganlar). O'tkaziladi: oddiy fayl emas yoki o'qilmaydi va git kuzatmaydi.
    Sandbox ichida bular placeholder'lar: buyruq ishlayotganda himoyalangan yo'lga qo'yiladigan /dev/null.
    Faqat git ls-files emas: hali stage qilinmagan yangi .md ham tekshirilsin."""
    kuzatilgan = kuzatilganlar()
    fayllar, otkazildi = [], []
    for ildiz, papkalar, nomlar in os.walk(REPO):
        papkalar[:] = [p for p in papkalar if p not in SKIP_PAPKA]
        for nom in nomlar:
            if not nom.endswith(".md"):
                continue
            yol = os.path.join(ildiz, nom)
            if oddiy_oqiladigan(yol) or os.path.relpath(yol, REPO) in kuzatilgan:
                fayllar.append(yol)
            else:
                otkazildi.append(os.path.relpath(yol, REPO))
    kesh, xato = {}, []

    def oqi(yol):
        if yol not in kesh:
            try:
                with open(yol, encoding="utf-8") as f:
                    kesh[yol] = f.read().splitlines()
            except OSError as e:
                kesh[yol] = []
                xato.append(f"{os.path.relpath(yol, REPO)}: o'qib bo'lmadi: {e.strerror}")
        return kesh[yol]

    for yol in sorted(fayllar):
        for n, nishon in nisbiy_havolalar(oqi(yol)):
            fayl, _, anchor = nishon.partition("#")
            maqsad = os.path.normpath(os.path.join(os.path.dirname(yol), fayl)) if fayl else yol
            joy = f"{os.path.relpath(yol, REPO)}:{n}"
            if not os.path.exists(maqsad):
                xato.append(f"{joy}: fayl yo'q: {nishon}")
            elif anchor and maqsad.endswith(".md") and anchor not in anchorlar(oqi(maqsad)):
                xato.append(f"{joy}: anchor yo'q: {nishon}")
        if tizim_faylimi(os.path.relpath(yol, REPO)):
            xato += yol_va_bolim_tekshir(yol, oqi(yol), oqi)
    return len(fayllar), xato, sorted(otkazildi)


def main(argv):
    if not argv or argv[0] in ("-h", "--help", "--yordam"):
        print(__doc__.strip())
        return 0 if argv else 2
    papkalar, havola = [], False
    for a in argv:
        if a == "--hammasi":
            papkalar += sorted(
                os.path.join(SKILLS, d) for d in os.listdir(SKILLS)
                if os.path.isfile(os.path.join(SKILLS, d, "SKILL.md")))
        elif a == "--havolalar":
            havola = True
        elif a.startswith("-"):
            print(f"Noma'lum bayroq: {a}", file=sys.stderr)
            return 2
        else:
            p = a if os.path.isdir(a) else os.path.join(SKILLS, a)
            if not os.path.isdir(p):
                print(f"Papka topilmadi: {a}", file=sys.stderr)
                return 2
            papkalar.append(os.path.abspath(p))

    jami_xato = 0
    for p in papkalar:
        xato, ogoh = skill_tekshir(p)
        belgi = "❌" if xato else ("⚠️ " if ogoh else "✅")
        print(f"{belgi} {os.path.basename(os.path.normpath(p))}")
        for x in xato:
            print(f"   xato: {x}")
        for o in ogoh:
            print(f"   ogohlantirish: {o}")
        jami_xato += len(xato)
    if papkalar:
        print(f"\nSkill'lar: {len(papkalar)}, xatolar: {jami_xato}")

    if havola:
        soni, xato, otkazildi = havolalar_tekshir()
        print(f"\nHavolalar: {soni} ta .md fayl, buzilgan: {len(xato)}")
        if otkazildi:
            print(f"   o'tkazildi (oddiy fayl emas yoki o'qilmaydi, git kuzatmaydi): {', '.join(otkazildi)}")
        for x in xato:
            print(f"   {x}")
        jami_xato += len(xato)
    return 1 if jami_xato else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
