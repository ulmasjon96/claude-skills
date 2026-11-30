#!/usr/bin/env bash
# /backup andozasi: loyihada deploy/backup/backup.sh
# PostgreSQL va media fayllarning shifrlangan backup'i, server tashqarisiga nusxa va saqlash muddati.
# Qoidalar: ~/.claude/umumiy/backup.md. Serverda foydalanuvchi o'zi o'rnatadi (docs/DEPLOY.md, "Backup").
#
# Maxfiy kalit serverda TURMAYDI: bu skript faqat ochiq kalit(lar) bilan shifrlaydi (age -R).
# Sozlamalar muhit o'zgaruvchilarida: systemd EnvironmentFile yoki BACKUP_ENV_FILE.
#   LOYIHA                  loyiha nomi (fayl nomlari va xabarlar uchun)
#   LOYIHA_PAPKA            docker-compose fayli turgan papka, masalan /opt/<loyiha>
#   COMPOSE_FILE            standart: docker-compose.prod.yml
#   DB_SERVIS               compose'dagi PostgreSQL servisi, standart: db
#   BACKUP_DIR              lokal backup papkasi, masalan /var/backups/<loyiha>
#   BACKUP_AGE_RECIPIENTS   ochiq kalitlar fayli (age1... qatorlari)
#   MEDIA_DIR               media papkasi (bo'lmasa media saqlanmaydi)
#   RCLONE_REMOTE           tashqi joy, masalan b2:<bucket>/<loyiha>. Bo'lmasa backup xato (B-03)
#   BACKUP_FAQAT_LOKAL      1 bo'lsa, RCLONE_REMOTE siz ham muvaffaqiyat (ataylab faqat lokal)
#   RCLONE_CONFIG           rclone config fayli, masalan /etc/<loyiha>/rclone.conf (600, root)
#   RCLONE_PRUNE            1 bo'lsa, tashqi eski nusxalarni skript o'chiradi. Standart: o'chirmaydi,
#                           muddatni bucket lifecycle boshqaradi (append-only joyda o'chirish ishlamaydi)
#   BACKUP_LOCAL_DAYS       standart 7; KUNLIK_DAYS 14; HAFTALIK_DAYS 56; OYLIK_DAYS 186 (RCLONE_PRUNE=1)
#   BACKUP_PING_URL         muvaffaqiyatda so'rov yuboriladigan heartbeat URL (ixtiyoriy)
#   ALERT_BOT_TOKEN, ALERT_CHAT_ID   xato bo'lsa Telegram xabari (ixtiyoriy)
# Chiqish kodi: 0 muvaffaqiyat, 1 xato.
# -E: ERR trap funksiyalarga (dc) ham o'tadi, aks holda ular ichidagi xato logsiz va xabarsiz to'xtatadi.
set -Eeuo pipefail
umask 077

if [ -n "${BACKUP_ENV_FILE:-}" ]; then
  set -a
  # shellcheck disable=SC1090
  . "$BACKUP_ENV_FILE"
  set +a
fi

: "${LOYIHA:?LOYIHA berilmagan}" "${LOYIHA_PAPKA:?LOYIHA_PAPKA berilmagan}"
: "${BACKUP_DIR:?BACKUP_DIR berilmagan}" "${BACKUP_AGE_RECIPIENTS:?BACKUP_AGE_RECIPIENTS berilmagan}"
COMPOSE_FILE="${COMPOSE_FILE:-docker-compose.prod.yml}"
DB_SERVIS="${DB_SERVIS:-db}"
BACKUP_LOCAL_DAYS="${BACKUP_LOCAL_DAYS:-7}"
KUNLIK_DAYS="${KUNLIK_DAYS:-14}"
HAFTALIK_DAYS="${HAFTALIK_DAYS:-56}"
OYLIK_DAYS="${OYLIK_DAYS:-186}"
MIN_HAJM=1024 # bayt: bundan kichik dump - xato

log() { printf '%s %s\n' "$(date -Is)" "$*"; }

# URL (token bilan) buyruq argumentida ko'rinmasligi uchun curl -K - orqali stdin'dan beriladi.
url_sorov() {
  local url=$1
  shift
  printf 'url = "%s"\n' "$url" | curl -fsS -m 15 --retry 3 -K - "$@" >/dev/null
}

xabar() {
  [ -n "${ALERT_BOT_TOKEN:-}" ] && [ -n "${ALERT_CHAT_ID:-}" ] || return 0
  url_sorov "https://api.telegram.org/bot${ALERT_BOT_TOKEN}/sendMessage" \
    --data-urlencode "chat_id=${ALERT_CHAT_ID}" --data-urlencode "text=$1" || true
}

xato() {
  # stderr'ga: trap funksiya ichida ishlasa, uning stdout'i faylga yo'naltirilgan bo'lishi mumkin
  # (dc ... >jadvallar.csv), shunda log o'sha fayl bilan birga o'chib ketardi.
  log "XATO: $*" >&2
  xabar "❌ ${LOYIHA}: backup muvaffaqiyatsiz: $*"
  exit 1
}
# set -E sabab trap quvur elementining subshell'ida ham ishlaydi (dc ... | age): u yerda faqat 1 bilan
# chiqiladi, log va Telegram xabari pipefail orqali asosiy shell'dan bir marta ketadi.
trap '[ "$BASHPID" = "$$" ] || exit 1; xato "kutilmagan xato, qator $LINENO"' ERR

command -v age >/dev/null || xato "age o'rnatilmagan"
[ -s "$BACKUP_AGE_RECIPIENTS" ] || xato "ochiq kalitlar fayli bo'sh yoki yo'q: $BACKUP_AGE_RECIPIENTS"
if [ -n "${RCLONE_REMOTE:-}" ]; then
  command -v rclone >/dev/null || xato "rclone o'rnatilmagan"
  case "$RCLONE_REMOTE" in
    /* | :*) ;; # lokal yo'l yoki ulanish satri: config'dagi nom emas
    *:*)
      rclone listremotes | grep -qxF "${RCLONE_REMOTE%%:*}:" \
        || xato "rclone config'ida '${RCLONE_REMOTE%%:*}' remote'i yo'q (RCLONE_CONFIG=${RCLONE_CONFIG:-standart}): sudo rclone config --config /etc/${LOYIHA}/rclone.conf"
      ;;
  esac
elif [ "${BACKUP_FAQAT_LOKAL:-0}" != 1 ]; then
  xato "RCLONE_REMOTE berilmagan: server tashqarisida nusxa yo'q (backup.md, B-03). Faqat lokal nusxa ataylab bo'lsa, BACKUP_FAQAT_LOKAL=1"
fi
mkdir -p "$BACKUP_DIR"

exec 9>"$BACKUP_DIR/.lock"
flock -n 9 || { log "boshqa backup ishlayapti, chiqildi"; exit 1; }

SANA=$(date +%Y%m%d-%H%M%S)
TMP=$(mktemp -d "$BACKUP_DIR/.tmp.XXXXXX")
tozala() { if [ -n "$TMP" ] && [ -d "$TMP" ]; then rm -r -- "$TMP"; fi; }
trap tozala EXIT
BOSH=$(date +%s)
log "boshlandi: $LOYIHA $SANA"

cd "$LOYIHA_PAPKA"
dc() { docker compose -f "$COMPOSE_FILE" "$@"; }

# 1. Baza: pg_dump -> age. Parol konteyner ichidagi muhitdan, buyruqda emas.
# shellcheck disable=SC2016 # $POSTGRES_* konteyner ichida ochiladi
dc exec -T "$DB_SERVIS" sh -c 'pg_dump -U "$POSTGRES_USER" -d "$POSTGRES_DB" -Fc' \
  | age -R "$BACKUP_AGE_RECIPIENTS" >"$TMP/db.dump.age"
[ "$(stat -c %s "$TMP/db.dump.age")" -gt "$MIN_HAJM" ] || xato "baza dump'i juda kichik"
# shellcheck disable=SC2016 # $POSTGRES_* konteyner ichida ochiladi
dc exec -T "$DB_SERVIS" sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" -At -F, -c "SELECT schemaname, relname, n_live_tup FROM pg_stat_user_tables ORDER BY 1, 2"' \
  >"$TMP/jadvallar.csv"

# 2. Media (bo'lsa)
MEDIA_SONI=0
if [ -n "${MEDIA_DIR:-}" ]; then
  [ -d "$MEDIA_DIR" ] || xato "MEDIA_DIR topilmadi: $MEDIA_DIR"
  # GNU tar: 1 = fayl o'qish paytida o'zgardi (nusxa baribir yaraladi), 2+ = xato. Kod faylga yoziladi:
  # pipefail'da 1 ham butun backup'ni, tayyor baza dump'i bilan birga, bekor qilardi.
  { k=0; tar -C "$MEDIA_DIR" --index-file="$TMP/media.royxat" -cvf - . || k=$?; echo "$k" >"$TMP/tar.kod"; } \
    | age -R "$BACKUP_AGE_RECIPIENTS" >"$TMP/media.tar.age"
  TAR_KOD=$(cat "$TMP/tar.kod")
  [ "$TAR_KOD" -le 1 ] || xato "media arxivi yaratilmadi (tar chiqish kodi $TAR_KOD)"
  [ "$TAR_KOD" = 0 ] || log "OGOHLANTIRISH: media o'qish paytida o'zgardi (tar 1): o'zgargan fayllar o'qilgan holatida saqlandi"
  # Fayllar soni arxivning o'z ro'yxatidan: oldindan sanalsa, o'zgarib turgan papkada farq qiladi.
  MEDIA_SONI=$(grep -cv '/$' "$TMP/media.royxat" || true)
  rm -- "$TMP/tar.kod" "$TMP/media.royxat"
fi

# 3. Manifest (maxfiy emas)
{
  echo "loyiha=$LOYIHA"
  echo "sana=$SANA"
  # Skript root bilan, repo esa deploy foydalanuvchisiniki: safe.directory siz git "dubious ownership" deydi.
  echo "versiya=$(git -c safe.directory="$LOYIHA_PAPKA" -C "$LOYIHA_PAPKA" rev-parse --short HEAD 2>/dev/null || echo noma\'lum)"
  echo "media_fayllar=$MEDIA_SONI"
} >"$TMP/manifest.txt"
(cd "$TMP" && sha256sum ./*.age >SHA256SUMS)

# 4. Tayyor papka: atomik ko'chirish
OUT="$BACKUP_DIR/$SANA"
mv -- "$TMP" "$OUT"
TMP=""
log "lokal: $OUT ($(du -sh "$OUT" | cut -f1))"

# 5. Tashqi nusxa va tekshiruv
if [ -n "${RCLONE_REMOTE:-}" ]; then
  rclone copy "$OUT" "$RCLONE_REMOTE/kunlik/$SANA"
  rclone check "$OUT" "$RCLONE_REMOTE/kunlik/$SANA" --one-way
  [ "$(date +%u)" = 7 ] && rclone copy "$OUT" "$RCLONE_REMOTE/haftalik/$SANA"
  [ "$(date +%d)" = 01 ] && rclone copy "$OUT" "$RCLONE_REMOTE/oylik/$SANA"
  log "tashqi nusxa: $RCLONE_REMOTE/kunlik/$SANA"
  # Eski tashqi nusxalar: standart holatda bucket lifecycle o'chiradi. Skript faqat RCLONE_PRUNE=1
  # bilan o'chiradi, xatosi (append-only, object lock) backup'ni yiqitmaydi.
  if [ "${RCLONE_PRUNE:-0}" = 1 ]; then
    for qism in "kunlik:$KUNLIK_DAYS" "haftalik:$HAFTALIK_DAYS" "oylik:$OYLIK_DAYS"; do
      rclone delete --min-age "${qism#*:}d" "$RCLONE_REMOTE/${qism%%:*}" \
        || log "OGOHLANTIRISH: tashqi eski nusxalar o'chirilmadi (${qism%%:*}): append-only joyda muddatni lifecycle boshqaradi"
    done
    rclone rmdirs --leave-root "$RCLONE_REMOTE" || true
  fi
else
  log "faqat lokal nusxa (BACKUP_FAQAT_LOKAL=1): server bilan birga yo'qoladi (backup.md, B-03)"
fi

# 6. Lokal saqlash muddati
find "$BACKUP_DIR" -mindepth 1 -maxdepth 1 -type d -name '20*' -mtime +"$BACKUP_LOCAL_DAYS" -exec rm -r -- {} +

# 7. Muvaffaqiyat
date -Is >"$BACKUP_DIR/oxirgi-muvaffaqiyat"
[ -n "${BACKUP_PING_URL:-}" ] && url_sorov "$BACKUP_PING_URL" || true
log "tugadi: $(($(date +%s) - BOSH)) soniya"
