---
name: migratsiya
description: PostgreSQL migratsiyasini xavfsiz bajaradi. Migratsiyani yaratadi va qo'lda ko'rib chiqadi, xavflarni baholaydi. Lokal yoki dev bazada ruxsat bilan pg_dump backup, upgrade, tekshiruv, downgrade va yana upgrade sinovini o'tkazadi. Production uchun buyruqlar va rollback rejasini tayyorlaydi, lekin o'zi bajarmaydi. Qachon: model o'zgarganda yoki migratsiyani production'ga chiqarishdan oldin.
argument-hint: "[izoh, masalan: orders jadvaliga status ustuni]"
disable-model-invocation: true
allowed-tools: Read(~/.claude/umumiy/**) Bash(git status *) Bash(git diff *) Bash(git log *) Bash(git branch *) Bash(git switch *) Bash(git add *) Bash(git commit *) Bash(git rev-parse *) Bash(git ls-files *)
---

# /migratsiya — PostgreSQL migratsiyasi

Izoh: $ARGUMENTS

Qoidalar:
- `~/.claude/umumiy/postgres.md`: backup, restore va migratsiya xavflari;
- `~/.claude/umumiy/ish-tartibi.md`: branch, commit, hisobot.

**Production'da hech narsa bajarilmaydi.** Lokal yoki dev bazada ham har bir buyruq ruxsat bilan bajariladi.

## 1. Vosita va holat

- **Vositani aniqla:**
  - Alembic: `alembic.ini`;
  - Django: `manage.py` va `*/migrations/`;
  - Prisma: `prisma/schema.prisma`;
  - Knex: `knexfile.*`;
  - raqamlangan SQL fayllar: `migrations/NNN_*.sql`.
- **Joriy holatni fayllardan aniqla:** head va oxirgi migratsiya. Bir nechta head bo'lsa, to'xta va `merge` ni taklif qil.
- **Model o'zgarishlarini aniqla:** modellar bo'yicha `git diff` yoki argumentdagi izoh.
- **Branch:** `ish-tartibi.md`, 1-bo'lim.
- **Baza qayerda** (2-qadamdan oldin: Alembic va Prisma autogenerate `.env` dagi bazaga ulanadi): `docker compose ps` va foydalanuvchi tasdig'i. AskUserQuestion: "Bu lokal yoki dev baza, davom et" yoki "To'xta". `.env` ni o'qima: bazaning host'ini foydalanuvchi o'zi aytadi. Tasdiqsiz autogenerate ishga tushirilmaydi.

## 2. Migratsiyani yaratish

| Vosita  | Buyruq                                                                 |
| ------- | ---------------------------------------------------------------------- |
| Alembic | `.venv/bin/alembic revision --autogenerate -m "<izoh>"`                |
| Django  | `.venv/bin/python manage.py makemigrations <app> -n <nom>`. `<nom>` snake_case ASCII (`orders_status_ustuni`): Django uni Python identifikatori sifatida tekshiradi, bo'sh joy va apostrof xato beradi |
| Prisma  | foydalanuvchi bajaradi: `node_modules/.bin/prisma migrate dev --create-only --name <nom>` |
| Knex    | `node_modules/.bin/knex migrate:make <nom>`, migratsiya qo'lda yoziladi |
| SQL     | `migrations/NNN_<nom>.sql` va `NNN_<nom>.down.sql` qo'lda, raqam keyingisi ([vositalar.md](vositalar.md), 3-bo'lim) |

- `<nom>` (Django, Prisma, Knex, SQL): snake_case ASCII, masalan `orders_status_ustuni`. Foydalanuvchi izohidan (`orders jadvaliga status ustuni`) yasaladi: bo'sh joy argumentni bo'ladi, o'zbekcha apostrof (`o'zgarish`) shell qo'shtirnog'ini buzadi. Alembic'ning `-m "<izoh>"` qiymati qo'shtirnoq ichida, unda ham apostrof yozilmaydi.

- Faqat o'rnatilgan vosita (`ish-tartibi.md`, 3-bo'lim). `npx` TTY'siz o'rnatilmagan paketni so'ramay yuklaydi, `uv run` `.venv` ni sinxronlaydi va `uv.lock` ni o'zgartirishi mumkin. Vosita yo'q bo'lsa, to'xta va o'rnatishni taklif qil (`uv sync --frozen`, `npm ci`). Loyiha `CLAUDE.md` si `uv run` ni ko'rsatsa, `uv run --frozen`: lock fayl o'zgarmaydi.
- Prisma `migrate dev` interaktiv: TTY'siz to'xtaydi. Buyruqni foydalanuvchiga ber (`! <buyruq>`), natijani o'qi.
- Alembic va Prisma autogenerate bazaga ulanadi. Lokal baza ishlamasa, foydalanuvchidan `docker compose up -d db` ni bajarishni so'ra.

## 3. Ko'rib chiqish va xavflar

- **Faylni to'liq o'qi** va `postgres.md` ning 4-bo'limi bo'yicha xavf jadvalini tuz. Ustunlar: operatsiya, jadval, xavf, ma'lumot yo'qoladimi, qulf (lock), yechim.
- **Autogenerate xatolarini tuzat:**
  - nom o'zgarishi o'chirish va qo'shish bo'lib qolgan bo'lsa, `alter_column` yoki `rename_table` ga almashtir;
  - enum o'zgarishlari;
  - `server_default`;
  - `CONCURRENTLY` index;
  - `NOT NULL` ni bosqichma-bosqich qo'shish.
- **Downgrade:** `downgrade` (Django'da reverse) ishlashi va ma'lumotni qaytarishi kerak. Qaytarib bo'lmasa, sababini yoz va backup'dan restore rejasini ko'rsat.
- **Ma'lumot migratsiyasi** sxema migratsiyasidan alohida yoziladi.
- **🔴 xavf bo'lsa** (ma'lumot yo'qoladi), AskUserQuestion bilan ruxsat so'ra.

## 4. Lokal yoki dev bazada sinov

- **Baza** 1-qadamda tasdiqlangan. O'shandan beri ulanish sozlamasi yoki compose o'zgargan bo'lsa, tasdiq qayta so'raladi.
- **Har bir qadam ruxsat bilan:**
  1. backup: `postgres.md`, 1-bo'lim. Fayl `backups/` ga yoziladi, hajmi 0 bo'lmasligi kerak. `git check-ignore -q backups/x.dump` noldan farqli kod qaytarsa, avval `.gitignore` ga `/backups/` va `*.dump` ni qo'sh, shunda dump git'ga tushmaydi;
  2. upgrade: `.venv/bin/alembic upgrade head`, `.venv/bin/python manage.py migrate`; Knex, Prisma (foydalanuvchi bajaradi) va SQL: [vositalar.md](vositalar.md);
  3. tekshiruv: `.venv/bin/alembic current` yoki `.venv/bin/python manage.py showmigrations` (Knex `migrate:list`, Prisma `migrate status`, SQL `schema_migrations`), jadval tuzilishi (`\d <jadval>`), loyiha testlari;
  4. qaytarish sinovi: `.venv/bin/alembic downgrade -1`, keyin yana `.venv/bin/alembic upgrade head`. Django'da `.venv/bin/python manage.py migrate <app> <oldingi>`, keyin yana `.venv/bin/python manage.py migrate`. Knex, Prisma va SQL: [vositalar.md](vositalar.md). `prisma migrate reset` ishlatilmaydi: u bazani o'chiradi.
- **Xato bo'lsa,** to'xta. Backup'dan restore qilish buyrug'ini ko'rsat va uni bajarish uchun ruxsat so'ra.

## 5. Production rejasi (bajarilmaydi)

Rejani hisobotda `text` blokida ko'rsat. Ruxsat bo'lsa, uni `docs/migratsiya-YYYY-MM-DD.md` ga yoz. Rejada:

1. **Tayyorgarlik:** qulf uzoq davom etsa, maintenance oynasi va foydalanuvchilarga xabar.
2. **Backup:** `postgres.md`, 1-bo'lim, production servis nomlari bilan, hajmi tekshiriladi.
3. **Kod va migratsiya:** `docs/DEPLOY.md` dagi tartib bilan.
4. **Tekshiruv:** joriy migratsiya, jadval tuzilishi, health endpoint, asosiy oqim.
5. **Rollback:**
   - `downgrade` buyrug'i;
   - qaytarib bo'lmasa: ilovani to'xtatish → backup'dan restore (`postgres.md`, 2-bo'lim) → oldingi kodni qaytarish.

## 6. Commit

- Migratsiya fayli (va shu vazifadagi model o'zgarishi) ruxsat bilan commit qilinadi: `feat(db): <izoh>`.
- `docs/CHANGELOG.md` ga yangi yozuv qo'shiladi.
- `docs/PROJECT_MAP.md` da "Ma'lumotlar bazasi" bo'limidagi head yangilanadi.

## Misol

```text
/migratsiya orders jadvaliga status ustuni
```

## Hisobot

`ish-tartibi.md`, 4-bo'lim. Qo'shimcha:
- xavf jadvali;
- lokal sinov natijalari: upgrade, tekshiruv va downgrade;
- production rejasi.
