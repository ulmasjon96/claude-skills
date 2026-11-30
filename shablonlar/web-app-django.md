<!-- Shablon: web ilova (Django + DRF + React + PostgreSQL). Loyiha CLAUDE.md fayli uni import qiladi. Skelet /yangi-loyiha web-app bilan yaratiladi, keyin /yangi-sayt importni shu faylga almashtiradi. Tizim tavsifi: qollanma/10-ish-tizimi.md -->

# Loyiha turi: web ilova (Django + DRF + React + PostgreSQL)

Bu umumiy shablon. Loyiha `CLAUDE.md` faylidagi farqlar shu shablondan ustun turadi. Stekdagi har bir kutubxona loyihaga baribir faqat ruxsat bilan qo'shiladi.

## Stek

- Backend: Python 3.12+, Django 5.2 LTS yoki 6.x (tanlov loyiha boshida, `pyproject.toml` da chegara bilan: `django>=5.2,<6` yoki joriy 6.x seriyasi; DRF va boshqa paketlar shu versiyani qo'llashi rasmiy hujjatdan tekshiriladi), Django REST Framework, psycopg 3, `uv`. Sozlamalar muhit o'zgaruvchilaridan o'qiladi.
- Frontend: React + TypeScript + Vite + Tailwind CSS. i18n uchun react-i18next (uz/ru/en). Testlar uchun Vitest + Testing Library.
- Baza: PostgreSQL 15+. Lokal ishda `docker-compose.yml` orqali.

## Papka tuzilmasi

```text
.
├── backend/
│   ├── manage.py
│   ├── config/
│   │   ├── settings/      # base.py, dev.py, prod.py
│   │   ├── urls.py        # /api/v1/ va admin
│   │   └── wsgi.py, asgi.py
│   ├── apps/<app>/        # models, serializers, views, urls, services, admin, tests/, migrations/
│   ├── locale/            # backend tarjimalari (.po)
│   └── pyproject.toml
├── frontend/
│   ├── src/{api,components,pages,hooks,lib,locales}
│   └── package.json
├── docs/
├── docker-compose.yml
└── .env.example
```

## Buyruqlar

- Backend (`backend/` ichida):
  - ishga tushirish: `uv sync`, `uv run python manage.py runserver`;
  - tekshiruv: `uv run ruff format .`, `uv run ruff check .`, `uv run pytest`, `uv run python manage.py check`;
  - migratsiya: `uv run python manage.py makemigrations <app>`, keyin faylni ko'rib chiq, so'ng `uv run python manage.py migrate`. Yetishmayotgan migratsiyani topish: `uv run python manage.py makemigrations --check --dry-run`;
  - tarjima: `uv run python manage.py makemessages -l uz -l ru -l en`, keyin `uv run python manage.py compilemessages` (tizimda `gettext` kerak).
- Frontend (`frontend/` ichida):
  - ishga tushirish: `npm install`, `npm run dev`;
  - tekshiruv: `npx --no prettier --write src`, `npx --no eslint src`, `npx --no tsc --noEmit`, `npx --no vitest run`.
- Vositalar o'rnatilmagan bo'lsa, o'rnatishni taklif qil. O'zing yuklab olma. `npx --no` vositani yuklamaydi: u `node_modules/.bin/` da bo'lmasa, buyruq xato beradi va o'rnatish (`npm i -D <vosita>`) ruxsat bilan taklif qilinadi. `--no` siz `npx` TTY bo'lmasa paketni so'ramasdan yuklaydi.

## Qoidalar

- **Backend:**
  - view yupqa: tekshiruv serializer'da, mantiq `services.py` da;
  - har bir ViewSet va APIView'da `permission_classes` aniq yozilgan. `DEFAULT_PERMISSION_CLASSES` `IsAuthenticated`, ochiq endpoint'lar alohida belgilanadi;
  - serializer'da `fields` aniq ro'yxat bilan yoziladi, `__all__` emas: parol hash'i javobga tushmaydi. Egasi va rol maydonlari (`owner`, `user`, `is_staff`, `is_superuser`) `read_only_fields` da, egasi view'da `perform_create` bilan beriladi (mass assignment);
  - ro'yxat endpoint'larida pagination (`DEFAULT_PAGINATION_CLASS`, `PAGE_SIZE`);
  - N+1 so'rovlar `select_related` va `prefetch_related` bilan oldi olinadi;
  - API versiyalangan (`/api/v1/...`). Xatolar aniq status kodi bilan qaytadi, 500 xatosining tafsiloti klientga chiqmaydi;
  - sozlamalar `config/settings/` da, maxfiy qiymatlar faqat muhit o'zgaruvchilaridan. `SECRET_KEY` kodda yo'q.
- **Frontend:**
  - TypeScript `strict` rejimida, `any` ishlatilmaydi;
  - API chaqiruvlari `src/api/` da, tiplar serializer'larga mos;
  - `dangerouslySetInnerHTML` ishlatilmaydi. `VITE_` o'zgaruvchilari brauzerga ochiq, ularga maxfiy ma'lumot yozilmaydi;
  - mobile-first, loading/error/empty holatlari, error boundary, matnlar i18n kaliti orqali, SEO: [`~/.claude/umumiy/frontend.md`](../umumiy/frontend.md), [`~/.claude/umumiy/i18n.md`](../umumiy/i18n.md).
- **Baza:**
  - sxema faqat Django migratsiyasi bilan o'zgaradi, migratsiya fayli qo'lda ko'rib chiqiladi;
  - ma'lumot migratsiyasi `RunPython` bilan, `reverse_code` yozilgan holda;
  - tez-tez filtrlanadigan maydonlarga `db_index` yoki `Meta.indexes`.

## Xavfsizlik

- Production'da `DEBUG=False`. `ALLOWED_HOSTS` va `CSRF_TRUSTED_ORIGINS` da aniq domenlar.
- `SECURE_SSL_REDIRECT`, `SESSION_COOKIE_SECURE`, `CSRF_COOKIE_SECURE` va `SECURE_HSTS_SECONDS` yoqilgan. Nginx orqasida `SECURE_PROXY_SSL_HEADER` o'rnatilgan.
- `DJANGO_SETTINGS_MODULE=config.settings.prod uv run python manage.py check --deploy` ogohlantirishsiz o'tadi. Istisno: `security.W005` (`SECURE_HSTS_INCLUDE_SUBDOMAINS`) va `security.W021` (`SECURE_HSTS_PRELOAD`) faqat foydalanuvchi ruxsati bilan yoqiladi: ular mijozning HTTPS'siz subdomenlarini buzadi va brauzerlardan qaytarib olish qiyin. Ruxsat bo'lmasa, ikkalasi sababi izohi bilan to'liq ID'lari bilan yoziladi: `SILENCED_SYSTEM_CHECKS = ["security.W005", "security.W021"]`. Qisqa `W005` ogohlantirishni o'chirmaydi. `SECURE_HSTS_SECONDS` kichik qiymatdan (masalan, 3600) boshlanadi va HTTPS barqaror ishlagach oshiriladi.
- Parollar Django auth bilan hash qilinadi.
- Auth: bitta domenda session va CSRF, alohida frontend domenida esa qisqa muddatli JWT (kutubxona ruxsat bilan). Foydalanuvchi faqat o'z ma'lumotini ko'radi: obyekt egasi `request.user` bilan solishtiriladi (IDOR'dan himoya).
- CORS faqat `.env` dagi originlarga ruxsat beradi.
- SQL ORM orqali yoziladi. `raw()` va `cursor.execute()` faqat parametrlar bilan ishlatiladi.
- Login va ochiq endpoint'larda DRF `throttle_classes`. Bir nechta worker'da hisoblagich uchun umumiy kesh (Redis, ruxsat bilan): standart `LocMemCache` har worker'da alohida. Login, OTP va parol tiklashda brute force himoyasi: hisob va IP bo'yicha alohida hisoblagich, qulf va bir xil javob ([xavfsizlik.md](../umumiy/xavfsizlik.md), X-08). IP bo'yicha throttle va nginx `limit_req` bunga yetmaydi, ular qo'shimcha qatlam.
- Fayl yuklashda tur va hajm cheklanadi, `MEDIA_ROOT` kod papkasidan tashqarida turadi.
- Production'da Browsable API o'chirilgan: `DEFAULT_RENDERER_CLASSES` da faqat `JSONRenderer`.
- Production'da Django admin standart `/admin/` yo'lida turmaydi. Loglarga token, parol va shaxsiy ma'lumot yozilmaydi.

## Test va tayyor mezoni

- Backend: `pytest` + `pytest-django`, alohida test bazasi bilan, so'rovlar DRF `APIClient` orqali. Har bir endpoint uchun: muvaffaqiyatli javob, validatsiya xatosi, auth'siz so'rov (JWT yoki Token auth'da 401; session auth birinchi bo'lsa DRF 403 qaytaradi), boshqa foydalanuvchining obyekti (403 yoki 404).
- Frontend: Vitest + Testing Library.
- Tayyor degani:
  - ruff, eslint va `tsc --noEmit` toza;
  - pytest va vitest o'tadi;
  - `makemigrations --check --dry-run` va `check --deploy` toza;
  - sahifalar 360px va 1440px kengliklarda tekshirilgan;
  - hisobotda qo'lda tekshirish qadamlari yozilgan.

## Deploy

- Production buyruqlari va WSGI server `DJANGO_SETTINGS_MODULE=config.settings.prod` bilan ishlaydi, chunki `manage.py` odatda dev sozlamasini standart qiladi. Qiymat servis muhitida turadi (compose `environment`, systemd `Environment=`), qo'lda bajariladigan buyruqda `export` bilan.
- Backend (`backend/` ichida): `uv sync --frozen --no-dev`, `uv run --no-sync python manage.py migrate`, `uv run --no-sync python manage.py compilemessages` (serverda `gettext` kerak), `uv run --no-sync python manage.py collectstatic --noinput`, keyin WSGI server (masalan, gunicorn, ruxsat bilan) `127.0.0.1:<port>` da. `runserver` production'da ishlatilmaydi. `--no-sync` majburiy: oddiy `uv run` muhitni dev bog'liqliklari bilan qayta sinxronlaydi.
- Frontend (`frontend/` ichida): `npm ci`, `npm run build`. Natija (`dist/`) statik fayl sifatida beriladi.
- Reverse proxy (masalan, nginx) HTTPS'ni yoqadi, `dist/`, `/static/` va `/media/` ni beradi, `/api/` va admin yo'lini backend'ga yo'naltiradi.
- `.env` serverda `.env.example` asosida yaratiladi. Docker fayllari va nginx config'i: `/deploy`.
