#!/usr/bin/env bash
# ~/.claude/settings.json ning sanali nusxasini oladi.
#   Nusxa: ~/claude-tizim-zaxira/sozlamalar/settings-YYYY-MM-DD-HHMMSS.json (papka 700, fayl 600).
#   Ichida shaxsiy sozlamalar bor (model, autoMode, theme...): nusxa repo'dan tashqarida turadi.
#   Oxirgi nusxadan farq bo'lmasa, yangi fayl yaratilmaydi.
# Fleshga yoki maxfiy joyga ko'chirish va tiklash: README.md, 6.8.
#
# Ishlatish:
#   bash zaxira.sh       nusxa olish
#   bash zaxira.sh -h    shu yordam
set -euo pipefail

case "${1:-}" in
  -h | --help | --yordam)
    sed -n '2,10p' "${BASH_SOURCE[0]}" | sed 's/^# \{0,1\}//'
    exit 0
    ;;
  "") ;;
  *)
    echo "Noma'lum parametr: $1 (yordam: bash zaxira.sh -h)" >&2
    exit 64
    ;;
esac

info() { printf '%s\n' "$*"; }
ogoh() { printf 'OGOHLANTIRISH: %s\n' "$*" >&2; }
xato() {
  printf 'XATO: %s\n' "$*" >&2
  exit 1
}

[ -n "${HOME:-}" ] || xato "HOME o'zgaruvchisi bo'sh."
MANBA="$HOME/.claude/settings.json"
PAPKA="$HOME/claude-tizim-zaxira/sozlamalar"

[ -f "$MANBA" ] || xato "$MANBA topilmadi. Nusxa olinmadi."

if command -v python3 >/dev/null 2>&1; then
  python3 -c 'import json, sys; json.load(open(sys.argv[1], encoding="utf-8-sig"))' "$MANBA" 2>/dev/null ||
    ogoh "$MANBA to'g'ri JSON emas. Nusxa baribir olinadi, lekin tiklashdan oldin uni tuzating."
fi

umask 077
mkdir -p -- "$PAPKA"
chmod 700 -- "$PAPKA"

# Nomlar sana bilan boshlanadi, shuning uchun alifbo tartibidagi oxirgisi eng yangi nusxa.
oxirgi=""
for f in "$PAPKA"/settings-*.json; do
  [ -f "$f" ] && oxirgi="$f"
done
if [ -n "$oxirgi" ] && cmp -s -- "$MANBA" "$oxirgi"; then
  info "O'zgarish yo'q: oxirgi nusxa bilan bir xil ($oxirgi)."
  exit 0
fi

nusxa="$PAPKA/settings-$(date +%Y-%m-%d-%H%M%S).json"
[ ! -e "$nusxa" ] || xato "$nusxa allaqachon bor. Bir soniyadan keyin qayta urinib ko'ring."
cp -- "$MANBA" "$nusxa"
chmod 600 -- "$nusxa"

info "Nusxa olindi: $nusxa"
info "Fleshga yoki maxfiy joyga ko'chirish va tiklash: README.md, 6.8."
