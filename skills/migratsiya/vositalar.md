# Knex, Prisma va raqamlangan SQL: qo'llash, tekshirish, qaytarish

SKILL.md, 4-qadam uchun. Har buyruq faqat 1-qadamda tasdiqlangan lokal yoki dev bazada, ruxsat bilan. Bayroqlar o'rnatilgan versiyaning `--help` idan tekshiriladi.

## 1. Knex

| Qadam | Buyruq |
| --- | --- |
| qo'llash | `node_modules/.bin/knex migrate:latest` |
| tekshiruv | `node_modules/.bin/knex migrate:list` (bajarilgan va kutilayotganlar) |
| qaytarish sinovi | `node_modules/.bin/knex migrate:rollback`, keyin yana `migrate:latest` |

`exports.down` bo'sh bo'lsa, qaytarish ishlamaydi: SKILL.md, 3-qadamdagi "Downgrade" bandi bo'yicha yoziladi yoki backup'dan restore rejasi ko'rsatiladi.

## 2. Prisma

| Qadam | Buyruq |
| --- | --- |
| qo'llash | foydalanuvchi bajaradi: `node_modules/.bin/prisma migrate dev` (interaktiv) |
| tekshiruv | `node_modules/.bin/prisma migrate status` |
| qaytarish | Prisma'da down migratsiya yo'q: qo'llashdan oldin qaytarish SQL'i `prisma migrate diff ... --script` bilan faylga yoziladi, kerak bo'lsa `prisma db execute --file <fayl>` va `prisma migrate resolve --rolled-back <migratsiya>` bilan qo'llanadi. Tartib Prisma hujjatidagi "down migrations" bo'limidan, bayroqlar `prisma migrate diff --help` dan olinadi. Aks holda 4-qadamdagi backup'dan restore |

`prisma migrate reset` ishlatilmaydi: u bazani o'chirib, qaytadan yaratadi.

## 3. Raqamlangan SQL (`migrations/NNN_*.sql`)

- Yangi fayl: `NNN_<izoh>.sql` va qaytarish `NNN_<izoh>.down.sql`, raqam oxirgisidan keyingi.
- Qo'llangan fayllar `schema_migrations(version, applied_at)` jadvalida (`shablonlar/sayt.md`, Stek). Jadval yo'q bo'lsa, birinchi migratsiyada yaratiladi.
- Loyihada runner bo'lsa (`scripts/migrate.php`, `make migrate`), u ishlatiladi. Bo'lmasa PostgreSQL'da fayl va yozuv bitta tranzaksiyada:

  ```bash
  psql -v ON_ERROR_STOP=1 --single-transaction -f migrations/NNN_izoh.sql \
    -c "INSERT INTO schema_migrations (version) VALUES ('NNN')"
  ```

- Tekshiruv: `SELECT version, applied_at FROM schema_migrations ORDER BY version;` va jadval tuzilishi (`\d <jadval>`).
- Qaytarish sinovi: `NNN_izoh.down.sql` va `DELETE FROM schema_migrations WHERE version = 'NNN'` bitta tranzaksiyada, keyin fayl qayta qo'llanadi.
- MySQL'da DDL tranzaksiyani o'zi yopadi: yozuv fayl xatosiz tugagach qo'shiladi, xato bo'lsa jadval holati qo'lda tekshiriladi.
- Ulanish parametrlari foydalanuvchidan yoki muhitdan olinadi, `.env` o'qilmaydi.
