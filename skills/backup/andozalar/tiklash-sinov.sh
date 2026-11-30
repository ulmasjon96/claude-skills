#!/usr/bin/env bash
# /backup andozasi: loyihada deploy/backup/tiklash-sinov.sh
# FAQAT LOKAL KOMPYUTERDA. Shifrlangan backup'ni vaqtinchalik PostgreSQL konteyneriga tiklaydi,
# manifest bilan solishtiradi va konteynerni o'chiradi. Qoidalar: ~/.claude/umumiy/backup.md, 7-bo'lim.
#
# Maxfiy kalit faqat sizda: yo'li AGE_IDENTITY o'zgaruvchisida. Skript kalitni chiqarmaydi.
# Ishlatish (o'z terminalingizda):
#   AGE_IDENTITY=<maxfiy kalit fayli> PG_IMAGE=postgres:<production versiyasi> \
#     bash deploy/backup/tiklash-sinov.sh <rclone_remote>/kunlik/<sana> | <lokal papka>
# Tashqi joydan olish uchun lokal rclone config'da serverdagi bilan bir xil nomli remote kerak,
# faqat o'qish huquqli kalit bilan (server kaliti faqat yozadi): docs/DEPLOY.md, "Tiklash sinovi".
# Chiqish kodi: 0 sinov o'tdi, 1 sinov yiqildi, 2 noto'g'ri muhit yoki parametr.
set -euo pipefail
umask 077

[ "${APP_ENV:-}" != production ] || { echo "XATO: production muhitida ishlamaydi" >&2; exit 2; }
# APP_ENV va BACKUP_PROD_HOST .env da turadi, serverdagi interaktiv shell'da ular bo'lmasligi mumkin.
# Ishonchli belgi: backup.service ning EnvironmentFile'i, u faqat production serverda bo'ladi.
PROD_BELGI="${PROD_BELGI:-/etc/<loyiha>/backup.env}"
if [ -e "$PROD_BELGI" ]; then
  echo "XATO: $PROD_BELGI bor: bu production server. Sinov faqat lokal kompyuterda." >&2
  exit 2
fi
if [ -n "${BACKUP_PROD_HOST:-}" ] && [ "$(hostname)" = "$BACKUP_PROD_HOST" ]; then
  echo "XATO: bu production server ($BACKUP_PROD_HOST). Sinov faqat lokal kompyuterda." >&2
  exit 2
fi
[ $# -eq 1 ] || { echo "Ishlatish: AGE_IDENTITY=<kalit> bash $0 <backup manzili>" >&2; exit 2; }
: "${AGE_IDENTITY:?AGE_IDENTITY berilmagan}" "${PG_IMAGE:?PG_IMAGE berilmagan: production bilan bir xil versiya}"
[ -r "$AGE_IDENTITY" ] || { echo "XATO: AGE_IDENTITY fayli o'qilmaydi" >&2; exit 2; }
for t in age docker sha256sum; do command -v "$t" >/dev/null || { echo "XATO: $t o'rnatilmagan" >&2; exit 2; }; done

MANBA=$1
TMP=$(mktemp -d)
NOM="tiklash-sinov-$$"
# shellcheck disable=SC2329 # trap orqali chaqiriladi
tozala() {
  docker stop "$NOM" >/dev/null 2>&1 || true
  rm -r -- "$TMP"
}
trap tozala EXIT

# 1. Nusxani olish (tashqi joydan yoki lokal papkadan)
if [ -d "$MANBA" ]; then
  cp -r -- "$MANBA/." "$TMP/"
else
  command -v rclone >/dev/null || { echo "XATO: rclone o'rnatilmagan" >&2; exit 2; }
  rclone copy "$MANBA" "$TMP/"
fi
cd "$TMP"

natija=0
yoz() { printf '%-28s %s\n' "$1" "$2"; }

# 2. SHA-256
if sha256sum -c --quiet SHA256SUMS; then yoz "SHA-256" "✅"; else yoz "SHA-256" "❌"; exit 1; fi

# 3. Vaqtinchalik PostgreSQL
PAROL=$(head -c 32 /dev/urandom | od -An -tx1 | tr -d ' \n')
docker run -d --rm --name "$NOM" -e POSTGRES_PASSWORD="$PAROL" "$PG_IMAGE" >/dev/null
# Image init paytida vaqtinchalik serverni faqat unix socket'da ko'taradi va keyin to'xtatadi:
# socket orqali pg_isready shu oraliqda ham "tayyor" deydi. TCP (-h 127.0.0.1) faqat haqiqiy serverda.
for _ in $(seq 60); do
  docker exec "$NOM" pg_isready -h 127.0.0.1 -U postgres -q 2>/dev/null && break
  sleep 1
done
docker exec "$NOM" pg_isready -h 127.0.0.1 -U postgres -q || { yoz "PostgreSQL" "❌ ishga tushmadi"; exit 1; }

# 4. Tiklash: ochilgan dump diskka yozilmaydi
if age -d -i "$AGE_IDENTITY" db.dump.age | docker exec -i "$NOM" pg_restore -U postgres -d postgres --no-owner --no-acl --exit-on-error; then
  yoz "pg_restore" "✅"
else
  yoz "pg_restore" "❌"
  exit 1
fi

# 5. Jadvallar va qatorlar: aniq son, manifestdagi taxminiy son bilan
docker exec -i "$NOM" psql -U postgres -d postgres -At -F, >tiklangan.csv <<'SQL'
SELECT format('SELECT %L, %L, count(*) FROM %I.%I', schemaname, relname, schemaname, relname)
FROM pg_stat_user_tables ORDER BY schemaname, relname
\gexec
SQL
if [ "$(cut -d, -f1,2 jadvallar.csv | sort)" = "$(cut -d, -f1,2 tiklangan.csv | sort)" ]; then
  yoz "Jadvallar ro'yxati" "✅ $(wc -l <tiklangan.csv) ta"
else
  yoz "Jadvallar ro'yxati" "❌ manifestdan farq qiladi"
  natija=1
fi
join -t, <(awk -F, '{print $1"."$2","$3}' jadvallar.csv | sort) <(awk -F, '{print $1"."$2","$3}' tiklangan.csv | sort) |
  awk -F, '{ d = $2 - $3; if (d < 0) d = -d; if ($2 > 100 && d > $2 * 0.1) print "  ⚠️  " $1 ": manifest ~" $2 ", tiklangan " $3 }'

# 6. Media
if [ -f media.tar.age ]; then
  kutilgan=$(sed -n 's/^media_fayllar=//p' manifest.txt)
  # backup.sh dagidek: katalog bo'lmagan har yozuv (symlink ham), aks holda soni mos kelmaydi
  soni=$(age -d -i "$AGE_IDENTITY" media.tar.age | tar -tf - | grep -cv '/$' || true)
  if [ "$soni" = "$kutilgan" ]; then yoz "Media fayllar" "✅ $soni ta"; else yoz "Media fayllar" "❌ $soni / $kutilgan"; natija=1; fi
fi

echo
grep -E '^(loyiha|sana|versiya)=' manifest.txt
if [ "$natija" = 0 ]; then echo "SINOV O'TDI: $(date +%F)"; else echo "SINOV YIQILDI: $(date +%F)"; fi
exit "$natija"
