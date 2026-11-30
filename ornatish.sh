#!/usr/bin/env bash
# Claude Code ish tizimini shu kompyuterga ulaydi.
#   1. ~/.claude ichida claude-tizim/ fayllariga symlink'lar yaratadi.
#   2. settings.tizim.json dagi hooks, permissions.deny va tizim kalitlarini (attribution,
#      includeCoAuthoredBy, sandbox) ~/.claude/settings.json ga qo'shadi.
#      Boshqa kalitlarga (model, autoMode, theme va hokazo) tegmaydi.
# Mavjud fayllar ustidan yozilmaydi: ular avval ~/claude-tizim-zaxira/ornatish-<vaqt>/ ga ko'chiriladi.
# Qayta ishga tushirish xavfsiz: o'zgarish bo'lmasa, hech narsa yozilmaydi.
#
# Ishlatish:
#   bash ornatish.sh            o'rnatish yoki yangilash
#   bash ornatish.sh --dry-run  nima qilinishini ko'rsatadi, hech narsani o'zgartirmaydi
#   bash ornatish.sh -h         shu yordam
set -euo pipefail

SINOV=0
case "${1:-}" in
  --dry-run) SINOV=1 ;;
  -h | --help | --yordam)
    sed -n '2,13p' "${BASH_SOURCE[0]}" | sed 's/^# \{0,1\}//'
    exit 0
    ;;
  "") ;;
  *)
    echo "Noma'lum parametr: $1 (yordam: bash ornatish.sh -h)" >&2
    exit 64
    ;;
esac

info() { printf '%s\n' "$*"; }
ogoh() { printf 'OGOHLANTIRISH: %s\n' "$*" >&2; }
xato() {
  printf 'XATO: %s\n' "$*" >&2
  exit 1
}

# --- Tizim papkasi: shu skript turgan joy ---
skript="${BASH_SOURCE[0]}"
skript_haqiqiy=$(readlink -f -- "$skript" 2>/dev/null || true)
[ -n "$skript_haqiqiy" ] || skript_haqiqiy="$skript"
TIZIM=$(cd -P -- "$(dirname -- "$skript_haqiqiy")" && pwd)

[ -n "${HOME:-}" ] || xato "HOME o'zgaruvchisi bo'sh."
CLAUDE_DIR="$HOME/.claude"
VAQT=$(date +%Y%m%d-%H%M%S)
ZAXIRA="$HOME/claude-tizim-zaxira/ornatish-$VAQT"
ASOSIY=(CLAUDE.md shablonlar agents hooks umumiy)
ZARUR_SKILLAR=(yangi-loyiha tahlil tuzat yakunla topshir)

[ "$SINOV" = 1 ] && info "=== SINOV REJIMI (--dry-run): hech narsa o'zgartirilmaydi ==="
info "Tizim papkasi: $TIZIM"
info "Claude papkasi: $CLAUDE_DIR"
info ""

# --- 1. Tekshiruvlar ---
[ "$(readlink -f -- "$CLAUDE_DIR" 2>/dev/null || echo "$CLAUDE_DIR")" != "$TIZIM" ] ||
  xato "claude-tizim repo'si ($TIZIM) ~/.claude ning o'zi bo'lmasligi kerak. Repo'ni boshqa joyga klonlang."
# ~/.claude yoki ~/.claude/skills repo ichiga ko'rsatsa, 2-bo'limdagi mv repo'dagi skill'larni
# zaxiraga ko'chiradi va ln -s ularning o'rniga o'ziga ko'rsatadigan symlink yaratadi.
for p in "$CLAUDE_DIR" "$CLAUDE_DIR/skills"; do
  h=$(readlink -f -- "$p" 2>/dev/null || echo "$p")
  case "$h" in
    "$TIZIM" | "$TIZIM"/*)
      xato "~${p#"$HOME"} repo ichiga ko'rsatadi ($h). Uni olib tashlang (symlink bo'lsa: rm ~${p#"$HOME"}) va qayta ishga tushiring: skill'lar har biri alohida ulanadi. Hech narsa o'zgartirilmadi."
      ;;
  esac
done

command -v python3 >/dev/null 2>&1 ||
  xato "python3 topilmadi. Hook'lar python3 bilan ishlaydi. Avval uni o'rnating (masalan: sudo apt install python3)."
python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)' ||
  xato "python3 3.9 yoki undan yangi bo'lishi kerak. Hozirgisi: $(python3 --version 2>&1)."

# Sandbox (settings.tizim.json: sandbox.failIfUnavailable): bubblewrap ishlamasa Claude Code ochilmaydi.
sandbox_yoq=()
for t in bwrap socat; do
  command -v "$t" >/dev/null 2>&1 || sandbox_yoq+=("$t")
done
[ "${#sandbox_yoq[@]}" -eq 0 ] ||
  xato "sandbox uchun ${sandbox_yoq[*]} topilmadi. O'rnating: sudo apt-get install bubblewrap socat. Busiz Claude Code ishga tushmaydi (sandbox.failIfUnavailable). Hech narsa o'zgartirilmadi."
# AppArmor (Ubuntu): pastdagi oddiy bwrap sinovi o'tsa ham, bwrap-userns-restrict profili bwrap ichidagi
# jarayonlarga unpriv_bwrap qo'yadi. apply-seccomp sys_admin'siz yiqiladi va sandbox'dagi barcha Bash
# buyruqlari ishlamaydi. sbin qo'shilgan: Debian'da u oddiy foydalanuvchi PATH'ida yo'q.
# ORNATISH_APPARMOR_DIR faqat test uchun (test_ornatish.py).
apparmor="${ORNATISH_APPARMOR_DIR:-/etc/apparmor.d}"
userns_cheklov=$(PATH="$PATH:/usr/sbin:/sbin" sysctl -n kernel.apparmor_restrict_unprivileged_userns 2>/dev/null || true)
if [ "$userns_cheklov" = 1 ]; then
  apparmor_sabab=""
  [ -e "$apparmor/bwrap" ] || apparmor_sabab="$apparmor/bwrap profili yo'q"
  if [ -e "$apparmor/bwrap-userns-restrict" ] && [ ! -e "$apparmor/disable/bwrap-userns-restrict" ] &&
    [ ! -L "$apparmor/disable/bwrap-userns-restrict" ]; then
    apparmor_sabab="${apparmor_sabab:+$apparmor_sabab; }bwrap-userns-restrict yoqilgan ($apparmor/disable/ da yo'q)"
  fi
  [ -z "$apparmor_sabab" ] ||
    xato "AppArmor: kernel.apparmor_restrict_unprivileged_userns=1, $apparmor_sabab. Sandbox ichida apply-seccomp \"write /proc/self/setgroups ... capability-restricted\" bilan yiqiladi va barcha Bash buyruqlari ishlamay qoladi (oddiy bwrap sinovi buni ko'rmaydi). Tuzatish: README.md, 2.1-bo'lim (AppArmor). Hech narsa o'zgartirilmadi."
fi
bwrap --ro-bind / / --dev /dev --proc /proc --unshare-net --unshare-pid --die-with-parent true >/dev/null 2>&1 ||
  xato "bubblewrap ishga tushmadi (bwrap --unshare-net sinovi). Ubuntu'da sabab odatda AppArmor: README.md, 2.1-bo'lim. Busiz Claude Code ishga tushmaydi. Hech narsa o'zgartirilmadi."

# settings.json buzuq bo'lsa, symlink'larga ham tegmasdan oldinroq to'xtaymiz.
if [ -e "$CLAUDE_DIR/settings.json" ]; then
  python3 - "$CLAUDE_DIR/settings.json" <<'PY' || xato "~/.claude/settings.json ni tuzating va qayta ishga tushiring. Hech narsa o'zgartirilmadi."
import json
import sys

try:
    with open(sys.argv[1], encoding="utf-8-sig") as f:
        matn = f.read()
    d = json.loads(matn) if matn.strip() else {}
    if not isinstance(d, dict):
        raise ValueError("JSON obyekt emas")
    p, h = d.get("permissions", {}), d.get("hooks", {})
    if not isinstance(p, dict) or not isinstance(p.get("deny", []), list) or not isinstance(h, dict):
        raise ValueError("'permissions', 'permissions.deny' yoki 'hooks' turi noto'g'ri")
except (OSError, ValueError) as e:
    print(f"XATO: {sys.argv[1]} o'qilmadi: {e}", file=sys.stderr)
    sys.exit(1)
PY
fi

yetishmaydi=()
for f in "${ASOSIY[@]}" hooks/pre-himoya.py hooks/post-format.py hooks/maxfiy-tekshir.py hooks/git-shaxs.py settings.tizim.json \
  "${ZARUR_SKILLAR[@]/#/skills/}"; do
  [ -e "$TIZIM/$f" ] || yetishmaydi+=("$f")
done
for s in "${ZARUR_SKILLAR[@]}"; do
  [ -f "$TIZIM/skills/$s/SKILL.md" ] || yetishmaydi+=("skills/$s/SKILL.md")
done
[ "${#yetishmaydi[@]}" -eq 0 ] ||
  xato "$TIZIM ichida quyidagilar yo'q: ${yetishmaydi[*]}. Repo to'liq klonlanganini tekshiring."

# settings.tizim.json ham symlink va zaxiralardan oldin tekshiriladi (3-bo'lim uni keyin o'qiydi).
python3 - "$TIZIM/settings.tizim.json" <<'PY' || xato "settings.tizim.json ni tuzating (git diff -- settings.tizim.json) va qayta ishga tushiring. Hech narsa o'zgartirilmadi."
import json
import sys

try:
    with open(sys.argv[1], encoding="utf-8-sig") as f:
        d = json.load(f)
    if not isinstance(d, dict):
        raise ValueError("JSON obyekt emas")
    p, h = d.get("permissions", {}), d.get("hooks", {})
    if not isinstance(p, dict) or not isinstance(p.get("deny", []), list) or not isinstance(h, dict):
        raise ValueError("'permissions', 'permissions.deny' yoki 'hooks' turi noto'g'ri")
except (OSError, ValueError) as e:
    print(f"XATO: {sys.argv[1]} o'qilmadi: {e}", file=sys.stderr)
    sys.exit(1)
PY

# Zaxira papkalari faqat egasiga ochiq (zaxira.sh dagidek): ichida settings.json nusxasi bo'ladi.
zaxira_papka() { (umask 077 && mkdir -p -- "$1"); }

# Ulanadiganlar: asosiy elementlar va claude-tizim/skills/ dagi har bir skill (keyin qo'shilganlari ham).
ELEMENTLAR=("${ASOSIY[@]}")
for d in "$TIZIM"/skills/*/; do
  d="${d%/}"
  n="${d##*/}"
  [ -f "$d/SKILL.md" ] || continue
  if [ "$n" = synced ]; then
    ogoh "$TIZIM/skills/synced o'tkazib yuborildi: bu nom claude.ai sinxronlashi uchun band."
    continue
  fi
  ELEMENTLAR+=("skills/$n")
done
SKILL_SONI=$((${#ELEMENTLAR[@]} - ${#ASOSIY[@]}))

crlf=$(grep -rlI $'\r' "$TIZIM" --exclude-dir=zaxira --exclude-dir=.git \
  --exclude=settings.NUSXA-faqat-korish.json 2>/dev/null || true)
if [ -n "$crlf" ]; then
  ogoh "quyidagi fayllarda CRLF qator oxiri bor. Ular LF bo'lishi kerak (.gitattributes va .editorconfig; README.md, 1-bo'lim):"
  while IFS= read -r f; do printf '  %s\n' "${f#"$TIZIM"/}" >&2; done <<<"$crlf"
  ogoh "tuzatish: sed -i 's/\r\$//' <fayl>"
fi

yoq=()
for t in git ruff prettier eslint php php-cs-fixer; do
  # WSL'da Windows dasturlari (/mnt/...) hisobga olinmaydi: post-format hook ularni ishlatmaydi.
  p=$(command -v "$t" 2>/dev/null || true)
  [ -n "$p" ] && [ "${p#/mnt/}" = "$p" ] || yoq+=("$t")
done
if [ "${#yoq[@]}" -gt 0 ]; then
  info "Global o'rnatilmagan dasturlar: ${yoq[*]}"
  info "  git skill'lar uchun kerak. Formatter'lar ixtiyoriy: post-format hook loyihadagi"
  info "  (node_modules, .venv, vendor) vositani ham topadi, hech biri bo'lmasa jim o'tadi."
  info ""
fi

# --- 2. Symlink'lar ---
zaxira_kerak=0
ortiqcha=()

info "Symlink'lar:"
[ "$SINOV" = 1 ] || mkdir -p -- "$CLAUDE_DIR/skills"
for e in "${ELEMENTLAR[@]}"; do
  yol="$CLAUDE_DIR/$e"
  kerak="$TIZIM/$e"

  if [ -L "$yol" ] && [ "$(readlink -f -- "$yol" 2>/dev/null || true)" = "$(readlink -f -- "$kerak")" ]; then
    info "  ok      ~/.claude/$e (allaqachon ulangan)"
    continue
  fi

  if [ -e "$yol" ] || [ -L "$yol" ]; then
    if [ -L "$yol" ]; then
      tavsif="boshqa joyga ko'rsatadigan symlink: $(readlink -- "$yol")"
    elif [ -d "$yol" ]; then
      tavsif="papka"
    else
      tavsif="fayl"
    fi

    # Tizimda yo'q fayllar zaxiraga o'tgach ishlamay qoladi: foydalanuvchiga aytamiz.
    if [ -d "$yol" ] && [ ! -L "$yol" ]; then
      while IFS= read -r -d '' f; do
        f="${f#./}"
        [ -e "$kerak/$f" ] || ortiqcha+=("~/.claude/$e/$f")
      done < <(cd -- "$yol" && find . -type f -print0)
    elif [ -f "$yol" ] && [ ! -L "$yol" ] && ! cmp -s -- "$yol" "$kerak"; then
      ortiqcha+=("~/.claude/$e (tizimdagi nusxadan farq qiladi)")
    fi

    if [ "$SINOV" = 1 ]; then
      info "  zaxira  ~/.claude/$e ($tavsif) -> $ZAXIRA/.claude/$e"
    else
      zaxira_papka "$(dirname -- "$ZAXIRA/.claude/$e")"
      mv -- "$yol" "$ZAXIRA/.claude/$e"
      info "  zaxira  ~/.claude/$e ($tavsif) -> $ZAXIRA/.claude/$e"
    fi
    zaxira_kerak=1
  fi

  if [ "$SINOV" = 1 ]; then
    info "  ulanadi ~/.claude/$e -> $kerak"
  else
    ln -s -- "$kerak" "$yol"
    info "  ulandi  ~/.claude/$e -> $kerak"
  fi
done
# Repo'dan o'chirilgan skill'larning uzilgan symlink'lari zaxiraga o'tadi (`tizim holat` sonlari
# to'g'ri bo'lsin). Faqat claude-tizim/skills/ ga ko'rsatganlari: boshqa symlink'larga tegilmaydi.
for l in "$CLAUDE_DIR"/skills/*; do
  [ -L "$l" ] && [ ! -e "$l" ] || continue
  case "$(readlink -- "$l")" in "$TIZIM"/skills/*) ;; *) continue ;; esac
  n="${l##*/}"
  if [ "$SINOV" != 1 ]; then
    zaxira_papka "$ZAXIRA/.claude/skills"
    mv -- "$l" "$ZAXIRA/.claude/skills/$n"
  fi
  info "  zaxira  ~/.claude/skills/$n (skill repo'da yo'q, uzilgan symlink) -> $ZAXIRA/.claude/skills/$n"
  zaxira_kerak=1
done
info ""

# --- 3. settings.json: tizim qismini qo'shib birlashtirish ---
info "Sozlamalar (~/.claude/settings.json):"
python3 - "$TIZIM/settings.tizim.json" "$CLAUDE_DIR/settings.json" "$ZAXIRA" "$SINOV" <<'PY'
import copy
import json
import os
import shutil
import stat
import sys
import tempfile

qism_yoli, sozlama_yoli, zaxira, sinov = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4] == "1"
# Tizim hook'lari buyruqdagi shu belgilar bo'yicha topiladi (eski mutlaq yo'lli shakli ham).
BELGILAR = ("pre-himoya.py", "post-format.py", "git-shaxs.py", "settings.NUSXA-faqat-korish")


def xato(matn):
    print(f"XATO: {matn} Hech narsa o'zgartirilmadi.", file=sys.stderr)
    sys.exit(1)


def tizimniki(h):
    return isinstance(h, dict) and any(b in str(h.get("command", "")) for b in BELGILAR)


try:
    with open(qism_yoli, encoding="utf-8-sig") as f:
        qism = json.load(f)
except (OSError, json.JSONDecodeError) as e:
    xato(f"{qism_yoli} o'qilmadi: {e}.")
qism_deny = qism.get("permissions", {}).get("deny", [])
qism_hooks = qism.get("hooks", {})
if not isinstance(qism_deny, list) or not isinstance(qism_hooks, dict):
    xato(f"{qism_yoli} tuzilishi noto'g'ri.")
# Tizim kalitlari (attribution, includeCoAuthoredBy, sandbox): settings.json ga tizim qiymati bilan
# yoziladi, foydalanuvchining eski qiymati to'liq almashadi.
TIZIM_KALITLARI = [k for k in qism if k not in ("$schema", "permissions", "hooks")]

haqiqiy = os.path.realpath(sozlama_yoli)
bor = os.path.exists(haqiqiy)
s = {}
if bor:
    try:
        with open(haqiqiy, encoding="utf-8-sig") as f:
            matn = f.read()
        s = json.loads(matn) if matn.strip() else {}
    except (OSError, json.JSONDecodeError) as e:
        xato(f"{sozlama_yoli} JSON sifatida o'qilmadi: {e}. Faylni tuzating va qayta ishga tushiring.")
    if not isinstance(s, dict):
        xato(f"{sozlama_yoli} ichida JSON obyekt emas.")

yangi = copy.deepcopy(s)

perm = yangi.setdefault("permissions", {})
if not isinstance(perm, dict):
    xato("settings.json dagi 'permissions' obyekt emas.")
deny = perm.setdefault("deny", [])
if not isinstance(deny, list):
    xato("settings.json dagi 'permissions.deny' ro'yxat emas.")
deny_qoshildi = [q for q in qism_deny if q not in deny]
deny.extend(deny_qoshildi)
# `!` istisnosi (`Read(!.env.example)`) u yopadigan qoidalardan keyin turishi shart: oxiriga
# qo'shilgan `Read(.env.*)` istisnodan keyin tushsa, .env.example hamma joyda yopiladi. Istisno
# andozada o'zidan oldin turgan shu tool qoidalarining oxirgisidan keyinga o'tkaziladi.
for istisno in [q for q in qism_deny if "(!" in q]:
    tool = istisno.split("(", 1)[0]
    oldingilar = {q for q in qism_deny[:qism_deny.index(istisno)] if q.split("(", 1)[0] == tool}
    oxirgi = max((i for i, q in enumerate(deny) if q in oldingilar), default=-1)
    joriy = deny.index(istisno)
    if joriy < oxirgi:
        deny.insert(oxirgi, deny.pop(joriy))

hooks = yangi.setdefault("hooks", {})
if not isinstance(hooks, dict):
    xato("settings.json dagi 'hooks' obyekt emas.")
olindi = 0
for hodisa in list(hooks):
    guruhlar = hooks[hodisa]
    if not isinstance(guruhlar, list):
        continue
    qolgan = []
    for g in guruhlar:
        if isinstance(g, dict) and isinstance(g.get("hooks"), list):
            eski = g["hooks"]
            toza = [h for h in eski if not tizimniki(h)]
            olindi += len(eski) - len(toza)
            if not toza and eski:
                continue  # guruhda faqat tizim hook'lari bor edi
            if len(toza) != len(eski):
                g = dict(g, hooks=toza)
        qolgan.append(g)
    if qolgan or not guruhlar:
        hooks[hodisa] = qolgan
    else:
        del hooks[hodisa]
qoshildi = 0
for hodisa, guruhlar in qism_hooks.items():
    hooks.setdefault(hodisa, []).extend(copy.deepcopy(guruhlar))
    qoshildi += sum(len(g.get("hooks", [])) for g in guruhlar)
kalit_ozgardi = [k for k in TIZIM_KALITLARI if yangi.get(k) != qism[k]]
for k in TIZIM_KALITLARI:
    yangi[k] = copy.deepcopy(qism[k])

if bor and yangi == s:
    print("  o'zgarish yo'q: tizim hook'lari, deny qoidalari va tizim kalitlari allaqachon bor")
    sys.exit(0)

print(f"  permissions.deny: {len(deny_qoshildi)} ta qoida qo'shiladi" if sinov
      else f"  permissions.deny: {len(deny_qoshildi)} ta qoida qo'shildi")
print(f"  hooks: {olindi} ta eski tizim hook'i almashtiriladi, jami {qoshildi} ta tizim hook'i yoziladi" if sinov
      else f"  hooks: {olindi} ta eski tizim hook'i almashtirildi, jami {qoshildi} ta tizim hook'i yozildi")
if kalit_ozgardi:
    print(f"  sozlamalar: {', '.join(kalit_ozgardi)} tizim qiymatiga o'rnatiladi" if sinov
          else f"  sozlamalar: {', '.join(kalit_ozgardi)} tizim qiymatiga o'rnatildi")
boshqa = [k for k in s if k not in ("permissions", "hooks", *TIZIM_KALITLARI)]
if boshqa:
    print(f"  tegilmagan kalitlar: {', '.join(boshqa)}")
if not bor:
    print("  settings.json yo'q edi: faqat tizim qismi bilan yaratiladi" if sinov
          else "  settings.json yo'q edi: faqat tizim qismi bilan yaratildi")

if sinov:
    if bor:
        print(f"  zaxira  settings.json -> {zaxira}/.claude/settings.json")
    sys.exit(0)

if bor:
    eski_umask = os.umask(0o077)  # zaxira faqat egasiga ochiq (zaxira.sh dagidek)
    try:
        os.makedirs(os.path.join(zaxira, ".claude"), mode=0o700, exist_ok=True)
    finally:
        os.umask(eski_umask)
    nusxa = os.path.join(zaxira, ".claude", "settings.json")
    shutil.copy2(haqiqiy, nusxa)
    os.chmod(nusxa, 0o600)
    print(f"  zaxira  settings.json -> {zaxira}/.claude/settings.json")
    rejim = stat.S_IMODE(os.stat(haqiqiy).st_mode)
else:
    os.makedirs(os.path.dirname(haqiqiy), exist_ok=True)
    rejim = 0o644

fd, vaqtincha = tempfile.mkstemp(dir=os.path.dirname(haqiqiy), prefix=".settings.", suffix=".tmp")
try:
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(yangi, f, indent=2, ensure_ascii=False)
        f.write("\n")
    os.chmod(vaqtincha, rejim)
    os.replace(vaqtincha, haqiqiy)
except BaseException:
    if os.path.exists(vaqtincha):
        os.unlink(vaqtincha)
    raise
PY
info ""

if [ "${#ortiqcha[@]}" -gt 0 ]; then
  ogoh "quyidagilar tizimda yo'q edi va zaxiraga o'tdi, endi Claude ularni ko'rmaydi:"
  printf '  %s\n' "${ortiqcha[@]}" >&2
  ogoh "kerak bo'lsa ularni $ZAXIRA/.claude/ dan $TIZIM ning mos papkasiga ko'chiring."
  info ""
fi

if [ "$SINOV" = 1 ]; then
  info "Sinov tugadi. O'rnatish uchun: bash \"$TIZIM/ornatish.sh\""
  exit 0
fi

# --- 4. O'zini tekshirish ---
info "Tekshiruv:"
muammo=0
for e in "${ELEMENTLAR[@]}"; do
  [ -e "$CLAUDE_DIR/$e" ] || {
    ogoh "~/.claude/$e ochilmayapti"
    muammo=1
  }
done
for h in pre-himoya.py post-format.py maxfiy-tekshir.py git-shaxs.py; do
  python3 -c 'import ast, sys; ast.parse(open(sys.argv[1], encoding="utf-8-sig").read())' "$CLAUDE_DIR/hooks/$h" 2>/dev/null || {
    ogoh "hooks/$h da Python sintaksis xatosi bor"
    muammo=1
  }
done
rc=0
printf '%s' '{"tool_name":"Write","tool_input":{"file_path":"/tmp/ornatish-sinov/.env","content":"A=1"},"cwd":"/tmp"}' |
  python3 "$CLAUDE_DIR/hooks/pre-himoya.py" >/dev/null 2>&1 || rc=$?
if [ "$rc" = 2 ]; then
  info "  ok      pre-himoya .env tahririni bloklaydi"
else
  ogoh "pre-himoya .env tahririni bloklamadi (exit $rc, 2 kutilgan edi)"
  muammo=1
fi
[ "$muammo" = 0 ] && info "  ok      symlink'lar ochiladi, hook'lar sintaksisi to'g'ri"
info ""

[ "$zaxira_kerak" = 1 ] || [ -d "$ZAXIRA" ] && info "Zaxira: $ZAXIRA"
info "Keyingi qadamlar:"
info "  1. Ochiq Claude Code sessiyalarini yopib, qayta oching."
info "  2. Tekshiring: /hooks (PreToolUse, PostToolUse, SessionStart), /skills ($SKILL_SONI ta skill), ls -la ~/.claude/agents/ (tekshiruvchi.md)."
info "  3. Loyihada birinchi marta: papkaga ishonchni (trust) va shablon importini tasdiqlang."
info "  4. Sandbox: /sandbox (Dependencies, Config) va sinov skripti sandbox-sinov.sh: README.md, 2.1-bo'lim."
info "  model, autoMode, theme kabi shaxsiy sozlamalar o'tkazilmaydi: ularni /config va /model bilan o'zingiz qo'ying."
exit "$muammo"
