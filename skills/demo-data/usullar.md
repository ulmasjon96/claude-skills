# Seed usullari: Django, FastAPI, SQL

## 1. Umumiy qoidalar

- **Dublikat bo'lmaydi.** Har yozuvning tabiiy kaliti bo'ladi: email, telefon, `sku`, `slug` yoki `demo_kod`. Qayta ishga tushirilsa, mavjud yozuv yangilanadi yoki o'tkazib yuboriladi.
- **Natija bir xil.** Tasodifiy qiymatlar `random.Random(<seed>)` dan olinadi. Global `random` ishlatilmaydi. Sanalar joriy vaqtdan emas, `--sana YYYY-MM-DD` dan hisoblanadi (standart: bugun; "oxirgi 90 kun" shu sanadan orqaga). Bir xil seed, hajm va `--sana` har gal bir xil ma'lumot beradi.
- **Demo belgisi.** Demo yozuvlar `is_demo=True`, `@example.com` email yoki `DEMO-` prefiksli tabiiy kalit (`sku`, `demo_kod`) bilan ajraladi. `--tozala` faqat shularni o'chiradi, FK bo'yicha teskari tartibda: avval bog'liq yozuvlar (buyurtma qatorlari, buyurtmalar), keyin katalog (mahsulotlar, kategoriyalar), oxirida foydalanuvchilar. Aks holda `on_delete=PROTECT` (yoki bazadagi `RESTRICT`) o'chirishni to'xtatadi. Demo bo'lmagan yozuvga bog'langan demo yozuv o'chirilmaydi, u hisobotda aytiladi.
- **Bitta tranzaksiya.** Yarim yozilgan holat qolmaydi.
- **Parol.** Demo foydalanuvchilar paroli `.env` dagi `DEMO_PAROL` dan olinadi va framework orqali **bir marta** hash qilinadi (Django: `make_password(DEMO_PAROL)`), shu hash barcha demo foydalanuvchilarga beriladi. Har foydalanuvchi uchun alohida hash (PBKDF2, bcrypt) 1 000 foydalanuvchida daqiqalar oladi. `.env.example` ga faqat nomi yoziladi. Qiymat yo'q bo'lsa, seed to'xtaydi.
- **Hajm:** [manbalar.md](manbalar.md), 5-bo'lim. Katta hajmda yozuvlar paket bilan qo'shiladi. PostgreSQL protokoli bitta so'rovda 65 535 tagacha parametrga ruxsat beradi, asyncpg esa 32 767 dan ko'pini rad etadi. Shuning uchun xavfsiz chegara 32 767: paketdagi qatorlar soni `32767 // ustunlar_soni` dan oshmaydi. Amalda 1 000 qatorli paketlar, Django'da `bulk_create(..., batch_size=1000)`.

## 2. Himoya: faqat lokal yoki dev baza

Seed ishga tushishdan oldin uchala shartni tekshiradi. Birortasi bajarilmasa, xato beradi va hech narsa yozmaydi:

1. Muhit lokal: Django'da `settings.DEBUG`, FastAPI'da `settings.app_env in {"development", "local", "dev"}`. Skelet `APP_ENV=development` beradi (`.env.example`). Loyiha config'ida maydon nomi yoki qiymati boshqacha bo'lsa, o'shandan olinadi.
2. Baza xosti lokal: `localhost`, `127.0.0.1`, compose'dagi servis nomi (`db`, `postgres`) yoki bo'sh (unix socket).
3. Baza nomi lokal: `DEMO_BAZA` ga teng yoki `_dev`, `_local`, `_test` bilan tugaydi. Xost sharti yetmaydi: production compose ham `db` xostini ishlatadi va dev bilan prod bazasi bir xil nomda (`app`) bo'lishi mumkin. `DEMO_BAZA` faqat lokal `.env` da yoziladi, production `.env` ida bo'lmaydi. `.env.example` ga nomi izoh bilan qo'shiladi: `DEMO_BAZA=` `# faqat lokal .env: seed yoziladigan baza nomi`.

Bu himoya **har bir usulda** ishlaydi: Django command, FastAPI skript, PHP skript, fixture (faqat command ichidan) va toza SQL (faylning o'zida). Yagona istisno: toza SQL'da xost sharti tekshirilmaydi (psql ulanish xostini bermaydi), u muhit va baza nomi shartlarini tekshiradi (5-bo'lim). Himoyasiz yo'l (`loaddata` ni to'g'ridan-to'g'ri, `psql -f` ni tekshiruvsiz) qoldirilmaydi. Xatoda faqat xost va baza nomi chiqadi, parol va to'liq URL chiqmaydi. Bu himoyani o'chiradigan bayroq qo'shilmaydi.

## 3. Django: management command

`<app>/management/commands/seed_demo.py`:

```python
import re
from datetime import date

from django.conf import settings
from django.core.management import call_command
from django.core.management.base import BaseCommand, CommandError
from django.db import connection, transaction

LOKAL_XOSTLAR = {"", "localhost", "127.0.0.1", "db", "postgres"}
LOKAL_BAZA_RE = re.compile(r"_(dev|local|test)$")


class Command(BaseCommand):
    help = "Demo ma'lumot (faqat lokal baza)"

    def add_arguments(self, parser):
        parser.add_argument("--hajm", choices=["kichik", "orta", "katta"], default="kichik")
        parser.add_argument("--seed", type=int, default=42)
        parser.add_argument("--sana", type=date.fromisoformat, default=None)  # None: bugun
        parser.add_argument("--tozala", action="store_true")

    def handle(self, *args, **o):
        xost = connection.settings_dict.get("HOST") or ""
        baza = connection.settings_dict.get("NAME") or ""
        lokal_nom = baza == getattr(settings, "DEMO_BAZA", None) or LOKAL_BAZA_RE.search(baza)
        if not settings.DEBUG or xost not in LOKAL_XOSTLAR or not lokal_nom:
            raise CommandError(
                f"Faqat lokal baza uchun (DEBUG={settings.DEBUG}, host={xost!r}, baza={baza!r}). "
                "Baza lokal bo'lsa, lokal .env ga DEMO_BAZA=<baza nomi> yozing")
        with transaction.atomic():
            call_command("loaddata", "demo_kategoriyalar")  # fixture faqat himoyadan keyin, shu yerda
            ...  # update_or_create(<tabiiy kalit>=..., defaults={...}); ko'p yozuvda bulk_create(..., ignore_conflicts=True)
```

- Ishga tushirish: `uv run python manage.py seed_demo --hajm orta` (takrorlanadigan natija uchun `--sana 2026-01-15`). Tizimdagi `python` emas: Ubuntu'da u yo'q bo'lishi yoki loyiha `.venv` idagi Django'ni ko'rmasligi mumkin. `DEMO_BAZA` sozlamaga `.env` dan o'qiladi (masalan, `DEMO_BAZA = env("DEMO_BAZA", default=None)`).
- **Fixture** faqat kichik va o'zgarmas ma'lumot uchun ishlatiladi, masalan kategoriyalar. U `loaddata` bilan to'g'ridan-to'g'ri emas, faqat `seed_demo` ichida himoyadan keyin `call_command("loaddata", ...)` bilan yuklanadi.
- Fixture'da qat'iy `pk` yozilmaydi: qat'iy `pk` boshqa bazadagi shu `pk` li haqiqiy qatorni qayta yozadi. Uning o'rniga natural key ishlatiladi: modelda `natural_key()` va menejerda `get_by_natural_key()`, fixture `dumpdata --natural-primary --natural-foreign` bilan yaratiladi. Qayta yuklash yozuvni tabiiy kalit bo'yicha yangilaydi va dublikat yaratmaydi. Parol hash'i fixture'ga yozilmaydi.

## 4. FastAPI: seed skript (SQLAlchemy 2, async)

`scripts/seed_demo.py` (`web-app` turida `backend/scripts/seed_demo.py`). Ishga tushirish loyiha muhitida: `uv run python -m scripts.seed_demo --hajm orta`, `web-app` da `cd backend && uv run python -m scripts.seed_demo --hajm orta`. Argumentlar Django command'idagidek: `--hajm`, `--seed`, `--sana`, `--tozala`.

```python
import re

from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.engine import make_url

LOKAL_XOSTLAR = {None, "localhost", "127.0.0.1", "db", "postgres"}
LOKAL_BAZA_RE = re.compile(r"_(dev|local|test)$")


def tekshir(settings):
    url = make_url(settings.database_url)
    xost, baza = url.host, url.database or ""
    lokal_nom = baza == settings.demo_baza or LOKAL_BAZA_RE.search(baza)  # demo_baza: str | None = None
    if settings.app_env not in {"development", "local", "dev"} or xost not in LOKAL_XOSTLAR or not lokal_nom:
        raise SystemExit(f"Faqat lokal baza uchun (env={settings.app_env}, host={xost!r}, baza={baza!r}). "
                         "Baza lokal bo'lsa, lokal .env ga DEMO_BAZA=<baza nomi> yozing")


async def mahsulotlar(session, qatorlar, paket=1000):  # paket * ustunlar <= 32767
    for i in range(0, len(qatorlar), paket):
        stmt = (insert(Product).values(qatorlar[i:i + paket])
                .on_conflict_do_nothing(index_elements=[Product.sku]))
        await session.execute(stmt)
```

- Bog'liq yozuvlar uchun ota yozuvning ID'si tabiiy kalit orqali qayta o'qiladi, chunki `on_conflict_do_nothing` mavjud qatorning ID'sini qaytarmaydi.
- `on_conflict_do_update(..., set_={...})` faqat demo qiymatlarni yangilash kerak bo'lsa ishlatiladi.
- Konflikt ustuni bazada `UNIQUE` bo'lishi kerak. U yo'q bo'lsa, avval migratsiya kerak: bu rejada aytiladi va `/migratsiya` taklif qilinadi.

## 5. Toza SQL

Faqat PostgreSQL uchun (`ON CONFLICT`, psql'ning `\if`). `db/seed_demo.sql`, faqat lokal: `psql "$DATABASE_URL" -v app_env="$APP_ENV" -v demo_baza="$DEMO_BAZA" -f db/seed_demo.sql`. Ulanish satri muhitdan olinadi, buyruqqa yozilmaydi. Bu buyruqni foydalanuvchi o'z terminalida, `.env` qiymatlarini eksport qilib (`set -a; . ./.env; set +a`) bajaradi. Claude uni o'zi ishga tushirmaydi: u `.env` ni o'qimaydi va `source` bloklanadi. Shuning uchun Claude shell'ida o'zgaruvchilar bo'sh bo'ladi va psql standart lokal bazaga ulanadi. Claude buyruqni foydalanuvchiga beradi va natijani so'raydi. `DATABASE_URL` SQLAlchemy formatida bo'lsa (`postgresql+asyncpg://`), psql uni qabul qilmaydi: drayver qismi olib tashlanadi (`psql "${DATABASE_URL/+asyncpg/}"`) yoki loyihadagi alohida o'zgaruvchilar (`PGHOST`, `PGDATABASE`, `PGUSER`) ishlatiladi.

Himoya faylning o'zida, shuning uchun `psql -f` ni qanday chaqirilsa ham ishlaydi. `app_env` lokal qiymatlardan biri bo'lmasa yoki baza nomi `demo_baza` ga teng bo'lmasa va `_dev`/`_local`/`_test` bilan tugamasa, fayl hech narsa yozmasdan xato bilan to'xtaydi. `-v app_env` yoki `-v demo_baza` berilmasa, sintaksis xatosi beradi va fayl yana to'xtaydi:

```sql
\set ON_ERROR_STOP on
SELECT :'app_env' IN ('development', 'local', 'dev')
   AND (current_database() = :'demo_baza' OR current_database() ~ '_(dev|local|test)$') AS lokal_baza \gset
\if :lokal_baza
\else
  DO $$ BEGIN RAISE EXCEPTION 'Faqat lokal baza uchun: %', current_database(); END $$;
\endif

BEGIN;
INSERT INTO products (sku, name, price_som, is_demo)
VALUES ('DEMO-0001', 'Namuna mahsulot 1', 125000, true),
       ('DEMO-0002', 'Namuna mahsulot 2', 89000, true)
ON CONFLICT (sku) DO NOTHING;
COMMIT;
```

- `\if` psql meta-buyrug'i, shuning uchun fayl `psql` bilan bajariladi (boshqa klient bilan emas). Xost tekshiruvi SQL'da yo'q (psql ulanish xostini bermaydi): bu usulda muhit (`-v app_env`) va baza nomi sharti himoya qiladi.
- SQL fayl generator skript bilan bir marta yaratiladi va commit qilinadi. Qiymatlar faylning o'zida turadi, shuning uchun parametr kerak emas. Foydalanuvchi kiritgan matn bu faylga qo'shilmaydi.
- `sayt` turida (PHP) baza PostgreSQL bo'lsa, shu usul ishlatiladi. MySQL bo'lsa, toza SQL o'rniga PHP seed skripti (PDO, `INSERT ... ON DUPLICATE KEY UPDATE`, bitta tranzaksiya) yoziladi. Himoya skriptda, uchala shart: `APP_ENV` (`getenv('APP_ENV')` yoki loyiha config'i) lokal qiymatlardan biri, xost va `SELECT DATABASE()` natijasi 2-bo'limdagi shartlarga tekshiriladi. Ulanish parametrlari loyiha `.env` idagi nomlardan (`DATABASE_URL` yoki `DB_HOST`, `DB_DATABASE`) olinadi.

## 6. Tekshiruv

1. Seed lokal bazada ruxsat bilan **ikki marta** ishga tushiriladi. Ikkinchi ishga tushishdan keyin jadvallardagi qatorlar soni o'zgarmasligi kerak.
2. Test infratuzilmasi bo'lsa, ikki test yoziladi:
   - **Idempotentlik:** seed ikki marta chaqiriladi va qatorlar soni teng bo'ladi. Testda himoya o'zicha o'tmaydi: Django test runner va pytest-django `DEBUG=False` qo'yadi, test bazasi `test_<nom>` deb ataladi, FastAPI testida `APP_ENV` boshqa bo'lishi mumkin. Shuning uchun sozlamalar faqat shu test ichida test bazasiga moslanadi: Django'da `with override_settings(DEBUG=True, DEMO_BAZA=connection.settings_dict["NAME"]):`, FastAPI'da `monkeypatch` bilan `app_env="development"` va `demo_baza` = test bazasi nomi. Himoya kodiga test uchun istisno qo'shilmaydi.
   - **Himoya:** har shart alohida, production qiymati bilan buziladi, qolgan ikkitasi lokal qoladi. "Standart sozlama"ga tayanilmaydi: FastAPI'da `.env` dan `APP_ENV=development`, xost `localhost` va test bazasi `app_test` bo'lsa, uchala shart bajariladi va test noto'g'ri yiqiladi. Holatlar: muhit (`DEBUG=False` yoki `app_env="production"`), xost (`prod.example.com`), baza nomi (`DEMO_BAZA=None` va `_dev`/`_local`/`_test` siz nom, masalan `app`). FastAPI'da `tekshir(settings)` har holat uchun `monkeypatch` qilingan sozlama bilan chaqiriladi, Django'da `override_settings` va tekshiruv o'qiydigan `connection.settings_dict` qiymati `mock.patch.dict` bilan. Har holatda `CommandError` yoki `SystemExit`, bazadagi qatorlar soni o'zgarmaydi.
3. Ilova ochilib, ro'yxat, qidiruv va pagination demo ma'lumot bilan ko'rib chiqiladi.
