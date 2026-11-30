# PostgreSQL: backup, restore va migratsiya xavflari

**Bu fayldagi buyruqlar haqida:**
- Ular namuna sifatida berilgan. Servis, baza va foydalanuvchi nomlari loyihaning `docker-compose*.yml` va `.env.example` fayllaridan olinadi.
- Parol buyruqqa yozilmaydi: konteyner ichidagi muhit o'zgaruvchilari yoki `~/.pgpass` ishlatiladi.
- Production serverida buyruqlarni foydalanuvchi o'zi bajaradi.

## 1. Backup

Docker compose bilan (`db` o'rniga loyihadagi servis nomi qo'yiladi):

```bash
(umask 077 && mkdir -p backups &&
  docker compose exec -T db sh -c 'pg_dump -U "$POSTGRES_USER" -d "$POSTGRES_DB" -Fc' > "backups/db-$(date +%Y%m%d-%H%M%S).dump")
```

Lokal PostgreSQL bilan (parol `~/.pgpass` dan olinadi):

```bash
(umask 077 && mkdir -p backups &&
  pg_dump -h localhost -U <foydalanuvchi> -d <baza> -Fc -f "backups/db-$(date +%Y%m%d-%H%M%S).dump")
```

- `-Fc` siqilgan format. U `pg_restore` bilan tiklanadi va jadvallarni tanlab tiklash mumkin.
- Backup fayllari git'ga tushmaydi: `.gitignore` da `/backups/` va `*.dump` bo'ladi. Dump shifrlanmagan, shuning uchun buyruqlar subshell ichida `umask 077` bilan: fayl darhol 600, yangi papka 700 bo'ladi, terminalingizdagi umask o'zgarmaydi. Oldin olingan fayllar uchun `chmod 600 backups/*.dump`.
- Fayl hajmini tekshiring: 0 bayt bo'lsa, backup muvaffaqiyatsiz bo'lgan.

## 2. Restore

```bash
docker compose exec -T db sh -c 'pg_restore -U "$POSTGRES_USER" -d "$POSTGRES_DB" --clean --if-exists --no-owner --exit-on-error --single-transaction' < backups/<fayl>.dump \
  && echo "restore tugadi" || echo "RESTORE YIQILDI: tranzaksiya qaytarildi, baza o'zgarmadi"
```

- `--clean` mavjud obyektlarni o'chiradi. Production'da faqat foydalanuvchi ruxsati bilan va ilova to'xtatilgan holda ishlatiladi.
- `--no-owner` bilan obyektlar `pg_restore` ni bajargan rolga (`POSTGRES_USER`, superuser) o'tadi. Multi-tenant loyihada jadval egasi migratsiya roli ([multi-tenant.md](multi-tenant.md), "Rollar"), shuning uchun `--no-owner --role=<migratsiya_roli>` qo'shiladi: obyektlar shu rolga tegishli bo'ladi. Usiz keyingi migratsiya "must be owner" bilan yiqiladi.
- `--exit-on-error --single-transaction` majburiy: ularsiz `pg_restore` xatodan keyin davom etadi va `--clean` o'chirib bo'lgan baza yarim tiklangan qoladi. Bitta tranzaksiyada xato bo'lsa, hammasi qaytariladi. Chiqish kodi tekshiriladi: 0 bo'lmasa, ilova qayta yoqilmaydi. `--single-transaction` parallel tiklash (`-j`) bilan birga ishlamaydi.
- **Restore sinovi faqat lokal kompyuterda yoki dev bazada.** Production bazasi turgan konteynerda sinov bazasi yaratilmaydi. Production backup'ining sinovi: [backup.md](backup.md), 7-bo'lim. Lokal yoki dev bazada qo'lda tekshirish:

  ```bash
  docker compose exec -T db sh -c 'createdb -U "$POSTGRES_USER" restore_test'
  docker compose exec -T db sh -c 'pg_restore -U "$POSTGRES_USER" -d restore_test --no-owner' < backups/<fayl>.dump
  docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" -d restore_test -c "\dt+"'
  docker compose exec -T db sh -c 'dropdb -U "$POSTGRES_USER" restore_test'
  ```

## 3. Serverda avtomatik backup

Production backup shifrlangan, server tashqarisida va muntazam tiklash sinovi bilan bo'ladi: siyosat [backup.md](backup.md), sozlash `/backup` skill'i. Oldingi shifrlanmagan cron qatori (serverda ochiq dump, tashqi nusxa yo'q) ishlatilmaydi.

- Shu fayldagi 1–2-bo'limlar qo'lda va lokal ishlar uchun: migratsiyadan oldingi dump (`/migratsiya`) va lokal yoki dev bazada tiklash.
- Loyihada eski ochiq cron qatori bo'lsa, `/backup` uni topadi va shifrlangan variantga almashtirishni taklif qiladi.

## 4. Migratsiya xavflari

| O'zgarish                         | Xavf                                                        | Xavfsiz yo'l                                                                                        |
| --------------------------------- | ----------------------------------------------------------- | --------------------------------------------------------------------------------------------------- |
| Ustun yoki jadval nomini o'zgartirish | Alembic autogenerate uni o'chirib, yangisini qo'shadi: ma'lumot yo'qoladi | `op.alter_column(..., new_column_name=...)` yoki `op.rename_table(...)` qo'lda yoziladi             |
| Ustun yoki jadvalni o'chirish     | Ma'lumot yo'qoladi, eski kod yiqiladi                       | Avval kod ustunni ishlatmaydigan qilib deploy qilinadi, keyin alohida migratsiyada o'chiriladi      |
| `NOT NULL` qo'shish               | Mavjud `NULL` qatorlar bilan yiqiladi                       | Avval standart qiymat yoki ma'lumotni to'ldirish, keyin `NOT NULL`                                  |
| Ustun turini o'zgartirish         | Konvertatsiya xatosi, jadval qulflanadi                     | `USING` ifodasi bilan, katta jadvalda bosqichma-bosqich                                             |
| Katta jadvalga index              | Yozish bloklanadi                                           | `CREATE INDEX CONCURRENTLY`. Alembic'da `postgresql_concurrently=True`, tranzaksiyadan tashqarida   |
| Enum'ga qiymat qo'shish           | Alembic autogenerate buni ko'rmaydi                         | `ALTER TYPE ... ADD VALUE` qo'lda yoziladi                                                          |
| Unique cheklov                    | Mavjud takror qatorlar bilan yiqiladi                       | Avval takrorlarni topadigan so'rov ishga tushiriladi                                                |
| Bir nechta head                   | `upgrade head` yiqiladi                                     | `alembic merge` bilan birlashtiriladi                                                               |
| Ma'lumot migratsiyasi             | Sekin ishlaydi, qaytarib bo'lmasligi mumkin                 | Sxema migratsiyasidan alohida yoziladi, `downgrade` bilan                                           |
| RLS siyosati (multi-tenant)       | Autogenerate uni yaratmaydi; `FORCE` unutilsa jadval egasi cheklanmaydi | `op.execute` yoki `RunSQL` bilan qo'lda, `downgrade` bilan (`multi-tenant.md`, 5-bo'lim)   |

**Har bir migratsiya uchun talablar:**
- ishlaydigan `downgrade`;
- tekshiruv: `upgrade` → `downgrade -1` → `upgrade`;
- production'dan oldin backup.
