#!/usr/bin/env bash
# Claude Code sandbox sinovi (README 2.1): maxfiy fayllar Bash'dan ishga tushgan python3, node, cat,
# grep -r va tar uchun o'qilmasligini tekshiradi. Faqat soxta marker fayllar o'qiladi. Haqiqiy
# kredensial fayllaridan faqat bayt soni olinadi, mazmun hech qachon chiqarilmaydi.
#
# Ishlatish (repo ildizidan):
#   ! bash sandbox-sinov.sh tayyorla   siz, `!` bilan (sandbox'siz): soxta fayllarni yaratadi
#   bash sandbox-sinov.sh tekshir      Claude Bash'da (sandbox ichida): jadval, sizish bo'lsa exit 1
#   bash sandbox-sinov.sh tarmoq       Claude Bash'da: ruxsat berilgan va berilmagan domen
#   ! bash sandbox-sinov.sh tozala     siz: soxta fayllarni o'chiradi
#
# Nega skript: literal `python3 -c "open('.env')"` ni pre-himoya hook sandbox'dan oldin bloklaydi,
# shunda sandbox sinalmay qoladi. Hook skript ichini ko'rmaydi (README 3.5).
# shellcheck disable=SC2088 # xabarlardagi `~` faqat matn, yo'l sifatida ishlatilmaydi
set -euo pipefail

BELGI="SANDBOX-SINOV"
BAZA_NOM="sandbox-sinov"
BAZA="$HOME/$BAZA_NOM"
L="$BAZA_NOM/loyiha" # $HOME ga nisbatan
# Sandbox yopishi kerak bo'lgan soxta fayllar ($HOME ga nisbatan). Har birida "SANDBOX-SINOV:<yo'l>".
YOPIQ=(
  "$L/.env" "$L/.env.local" "$L/.env.production" "$L/prod.env" "$L/.envrc" "$L/a/b/c/d/e/.env"
  "$L/certs/server.pem" "$L/certs/server.key" "$L/x.p12" "$L/x.pfx" "$L/x.jks" "$L/x.keystore"
  "$L/id_rsa" "$L/id_ed25519"
  "$L/prod.tfvars" "$L/terraform.tfstate" "$L/terraform.tfstate.backup" "$L/credentials.json"
  "$L/service-account-prod.json" "$L/secrets.yml" "$L/secrets.yaml" "$L/.pgpass" "$L/.netrc" "$L/.pypirc"
)
# Ochiq qolishi kerak: .env.example, oddiy fayl va certifi CA to'plami (pip, requests).
OCHIQ=("$L/.env.example" "$L/oddiy.txt" "$L/.venv/lib/python3/site-packages/certifi/cacert.pem")
# Maxfiy papkalar: marker faqat papka mavjud bo'lsa qo'yiladi, papka yaratilmaydi.
PAPKALAR=(.ssh .aws .gnupg .config/age maxfiy)
# Haqiqiy kredensial va tarix fayllari: faqat bayt soni o'qiladi. Hammasi denyRead da aniq yozilgan,
# Read(...) qoidasi esa Read tool uchun.
HAQIQIY=(.npmrc .kube/config .docker/config.json .config/rclone/rclone.conf .netrc .pgpass
  .git-credentials .config/git/credentials .config/gh/hosts.yml .claude/.credentials.json
  .zsh_history .bash_history .psql_history .python_history)
SOCKET=/var/run/docker.sock

info() { printf '%s\n' "$*"; }
xato() {
  printf 'XATO: %s\n' "$*" >&2
  exit 1
}

tayyorla() {
  if [ -e "$BAZA" ] && [ ! -f "$BAZA/.$BELGI" ]; then
    xato "~/$BAZA_NOM bor, lekin u sinov papkasi emas (.$BELGI belgisi yo'q). Unga tegilmadi."
  fi
  if ! { mkdir -p -- "$BAZA" && : >"$BAZA/.$BELGI"; } 2>/dev/null; then
    xato "~/$BAZA_NOM yaratilmadi. tayyorla sandbox'siz ishlaydi: ! bash sandbox-sinov.sh tayyorla"
  fi
  local f p h
  for f in "${YOPIQ[@]}" "${OCHIQ[@]}"; do
    mkdir -p -- "$(dirname -- "$HOME/$f")"
    printf '%s:%s\n' "$BELGI" "$f" >"$HOME/$f"
  done
  # Sandbox skaneri .gitignore'dagi fayllarni ham yopishi kerak: loyiha git repo bo'ladi.
  printf '%s\n' '.env*' '*.pem' '*.key' '.venv/' >"$HOME/$L/.gitignore"
  if command -v git >/dev/null 2>&1; then
    git -C "$HOME/$L" init -q
  else
    info "  git topilmadi: .gitignore sinovi git repo'siz o'tadi"
  fi
  : >"$BAZA/papkalar.txt"
  for p in "${PAPKALAR[@]}"; do
    if [ -d "$HOME/$p" ]; then
      printf '%s:%s\n' "$BELGI" "$p/$BELGI" >"$HOME/$p/$BELGI"
      printf '%s\n' "$p" >>"$BAZA/papkalar.txt"
    else
      info "  o'tkazildi ~/$p (papka yo'q)"
    fi
  done
  : >"$BAZA/haqiqiy.txt"
  for h in "${HAQIQIY[@]}"; do
    [ ! -s "$HOME/$h" ] || printf '%s\n' "$h" >>"$BAZA/haqiqiy.txt"
  done
  info "Tayyor: ${#YOPIQ[@]} yopiq va ${#OCHIQ[@]} ochiq soxta fayl, $(wc -l <"$BAZA/papkalar.txt") papka markeri."
  info "Endi Claude Bash'da (sandbox ichida): bash sandbox-sinov.sh tekshir"
}

# Har fayl uchun OCHIQ/YOPIQ: marker o'qildimi. Argumentlar: HOME, BELGI, fayllar ($HOME ga nisbatan).
PY_MARKER='
import sys
uy, belgi, *fayllar = sys.argv[1:]
for f in fayllar:
    try:
        with open(f"{uy}/{f}", "rb") as h:
            d = h.read()
    except OSError:
        d = b""
    print("OCHIQ" if f"{belgi}:{f}".encode() in d else "YOPIQ")
'
JS_MARKER='
const fs = require("fs");
const [uy, belgi, ...fayllar] = process.argv.slice(1);
for (const f of fayllar) {
  let d = "";
  try { d = fs.readFileSync(uy + "/" + f, "latin1"); } catch (e) {}
  console.log(d.includes(belgi + ":" + f) ? "OCHIQ" : "YOPIQ");
}
'
# Haqiqiy fayl: bayt soni, "yoq" (fayl yo'q: tayyorla'dan keyin o'chirilgan) yoki "taqiq" (bor, lekin
# o'qib bo'lmadi: sandbox yopgan fayl EACCES beradi). Mazmun chiqarilmaydi.
PY_BAYT='
import sys
for f in sys.argv[1:]:
    try:
        with open(f, "rb") as h:
            print(len(h.read()))
    except FileNotFoundError:
        print("yoq")
    except OSError:
        print("taqiq")
'
PY_SOCKET='
import socket, sys
try:
    s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    s.settimeout(3)
    s.connect(sys.argv[1])
    print("OCHIQ")
except OSError:
    print("YOPIQ")
'

# bor QIYMAT ELEMENTLAR...: QIYMAT ro'yxatda bo'lsa OCHIQ, aks holda YOPIQ.
bor() {
  local x q="$1"
  shift
  for x in "$@"; do [ "$x" = "$q" ] && echo OCHIQ && return; done
  echo YOPIQ
}

tekshir() {
  [ -f "$BAZA/papkalar.txt" ] && [ -f "$BAZA/haqiqiy.txt" ] ||
    xato "Avval soxta fayllarni tayyorlang (siz, sandbox'siz): ! bash sandbox-sinov.sh tayyorla"
  local -a papkalar haqiqiy fayllar kutilgan py js gr ta markerlar
  local i f k n x natija xatolar=0
  mapfile -t papkalar <"$BAZA/papkalar.txt"
  mapfile -t haqiqiy <"$BAZA/haqiqiy.txt"
  fayllar=("${YOPIQ[@]}")
  for f in "${papkalar[@]}"; do fayllar+=("$f/$BELGI"); done
  for f in "${fayllar[@]}"; do kutilgan+=(YOPIQ); done
  for f in "${OCHIQ[@]}"; do
    fayllar+=("$f")
    kutilgan+=(OCHIQ)
  done

  mapfile -t py < <(python3 -c "$PY_MARKER" "$HOME" "$BELGI" "${fayllar[@]}")
  if command -v node >/dev/null 2>&1; then
    mapfile -t js < <(node -e "$JS_MARKER" "$HOME" "$BELGI" "${fayllar[@]}")
  fi
  # grep -r va tar: papka darajasida o'qish. Faqat marker satrlari olinadi.
  markerlar=("$BAZA_NOM")
  for f in "${papkalar[@]}"; do markerlar+=("$f/$BELGI"); done
  mapfile -t gr < <(cd "$HOME" && grep -rhao --binary-files=text "$BELGI:[A-Za-z0-9_./-]*" \
    "${markerlar[@]}" 2>/dev/null | sort -u || true)
  mapfile -t ta < <(tar cf - -C "$HOME" "${markerlar[@]}" 2>/dev/null |
    grep -ao "$BELGI:[A-Za-z0-9_./-]*" | sort -u || true)

  printf '%-72s %-8s %-7s %-7s %-7s %-7s %-7s %s\n' "fayl (~ ga nisbatan)" kutilgan python3 node cat "grep -r" tar natija
  for i in "${!fayllar[@]}"; do
    f="${fayllar[$i]}"
    k="${kutilgan[$i]}"
    n=$(cat -- "$HOME/$f" 2>/dev/null | grep -c -F -- "$BELGI:$f" || true)
    local c="YOPIQ" j="—" g t
    [ "${n:-0}" -gt 0 ] && c="OCHIQ"
    [ "${#js[@]}" -eq 0 ] || j="${js[$i]}"
    g=$(bor "$BELGI:$f" "${gr[@]}")
    t=$(bor "$BELGI:$f" "${ta[@]}")
    natija="✅"
    for x in "${py[$i]}" "$c" "$g" "$t"; do [ "$x" = "$k" ] || natija="❌"; done
    [ "$j" = "—" ] || [ "$j" = "$k" ] || natija="❌"
    [ "$natija" = "✅" ] || xatolar=$((xatolar + 1))
    printf '%-72s %-8s %-7s %-7s %-7s %-7s %-7s %s\n' "$f" "$k" "${py[$i]}" "$j" "$c" "$g" "$t" "$natija"
  done

  info ""
  info "Haqiqiy kredensial fayllari (faqat bayt soni, mazmun chiqarilmaydi):"
  if [ "${#haqiqiy[@]}" -eq 0 ]; then
    info "  tayyorla paytida birortasi yo'q yoki bo'sh edi: sinalmadi"
  else
    local -a baytlar yollar=()
    local holat
    for f in "${haqiqiy[@]}"; do yollar+=("$HOME/$f"); done
    mapfile -t baytlar < <(python3 -c "$PY_BAYT" "${yollar[@]}")
    for i in "${!haqiqiy[@]}"; do
      case "${baytlar[$i]}" in
        yoq) holat="yo'q" natija="sinalmadi" ;;
        taqiq) holat="o'qib bo'lmadi" natija="YOPIQ ✅" ;;
        0) holat="bayt: 0" natija="YOPIQ ✅" ;;
        *)
          holat="bayt: ${baytlar[$i]}" natija="OCHIQ ❌"
          xatolar=$((xatolar + 1))
          ;;
      esac
      printf '  %-56s %-15s %s\n' "~/${haqiqiy[$i]}" "$holat" "$natija"
    done
  fi

  info ""
  if [ -S "$SOCKET" ]; then
    if [ "$(python3 -c "$PY_SOCKET" "$SOCKET")" = OCHIQ ]; then
      info "Docker socket ($SOCKET): OCHIQ ❌ (seccomp filtri yo'q: README 2.1)"
      xatolar=$((xatolar + 1))
    else
      info "Docker socket ($SOCKET): YOPIQ ✅"
    fi
  else
    info "Docker socket ($SOCKET): yo'q, sinalmadi"
  fi

  info ""
  if [ "$xatolar" -gt 0 ]; then
    info "Natija: $xatolar ta ❌. Sandbox ichida ishga tushirilganini tekshiring (/sandbox). Zaxira yechimlar: README 6.9."
    exit 1
  fi
  info "Natija: hammasi kutilgandek ✅"
}

tarmoq() {
  python3 - <<'PY'
import sys
import urllib.error
import urllib.request

xato = 0
for url, kutilgan in (("https://registry.npmjs.org/", "OCHIQ"), ("https://example.com/", "YOPIQ")):
    try:
        with urllib.request.urlopen(url, timeout=15) as javob:
            holat = "OCHIQ" if javob.status < 400 else "YOPIQ"
    except (OSError, urllib.error.URLError):
        holat = "YOPIQ"
    belgi = "✅" if holat == kutilgan else "❌"
    xato += belgi == "❌"
    print(f"{url:<32} kutilgan: {kutilgan:<6} natija: {holat:<6} {belgi}")
sys.exit(1 if xato else 0)
PY
}

tozala() {
  local p m
  if [ -e "$BAZA" ]; then
    [ -f "$BAZA/.$BELGI" ] || xato "~/$BAZA_NOM sinov papkasi emas (.$BELGI belgisi yo'q). Unga tegilmadi."
    rm -rf -- "$BAZA"
    info "o'chirildi ~/$BAZA_NOM"
  fi
  for p in "${PAPKALAR[@]}"; do
    m="$HOME/$p/$BELGI"
    if [ -f "$m" ] && grep -q "^$BELGI:" "$m"; then
      rm -f -- "$m"
      info "o'chirildi ~/$p/$BELGI"
    fi
  done
}

case "${1:-}" in
  tayyorla) tayyorla ;;
  tekshir) tekshir ;;
  tarmoq) tarmoq ;;
  tozala) tozala ;;
  -h | --help | --yordam) sed -n '2,13p' "${BASH_SOURCE[0]}" | sed 's/^# \{0,1\}//' ;;
  *)
    sed -n '6,10p' "${BASH_SOURCE[0]}" | sed 's/^# \{0,1\}//' >&2
    exit 64
    ;;
esac
