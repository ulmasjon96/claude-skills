<!-- Shablon: API (Django + DRF + PostgreSQL), frontend'siz. Loyiha CLAUDE.md fayli uni import qiladi. Skelet /yangi-loyiha web-app bilan yaratiladi, keyin /yangi-sayt importni shu faylga almashtiradi. Tizim tavsifi: qollanma/10-ish-tizimi.md -->

# Loyiha turi: API (Django + DRF + PostgreSQL)

Bu umumiy shablon. Loyiha `CLAUDE.md` faylidagi farqlar shu shablondan ustun turadi. Stekdagi har bir kutubxona loyihaga baribir faqat ruxsat bilan qo'shiladi.

## Stek

- Python 3.12+, Django 5.2 LTS yoki 6.x (tanlov loyiha boshida, `pyproject.toml` da chegara bilan: `django>=5.2,<6` yoki joriy 6.x seriyasi; DRF va boshqa paketlar shu versiyani qo'llashi rasmiy hujjatdan tekshiriladi), Django REST Framework, psycopg 3, `uv`. Sozlamalar muhit o'zgaruvchilaridan o'qiladi.
- Faqat API: bu repo'da frontend yo'q. API'ni mobil ilova, boshqa repo'dagi frontend yoki tashqi tizim ishlatadi.
- Baza: PostgreSQL 15+. Lokal ishda `docker-compose.yml` orqali.

## Papka tuzilmasi

```text
.
├── manage.py
├── config/
│   ├── settings/          # base.py, dev.py, prod.py
│   ├── urls.py            # /api/v1/, admin, sxema
│   └── wsgi.py, asgi.py
├── apps/<app>/            # models, serializers, views, urls, services, permissions, admin, tests/, migrations/
├── locale/                # API xabarlari tarjimalari (.po)
├── docs/                  # PROJECT_MAP.md: endpoint'lar kontrakti
├── pyproject.toml
├── docker-compose.yml
└── .env.example
```

## Buyruqlar

- Ishga tushirish: `uv sync`, `uv run python manage.py runserver`.
- Tekshiruv: `uv run ruff format .`, `uv run ruff check .`, `uv run pytest`, `uv run python manage.py check`.
- Migratsiya: `uv run python manage.py makemigrations <app>`, keyin faylni ko'rib chiq, so'ng `uv run python manage.py migrate`. Yetishmayotgan migratsiyani topish: `uv run python manage.py makemigrations --check --dry-run`.
- Tarjima: `uv run python manage.py makemessages -l uz -l ru -l en`, keyin `uv run python manage.py compilemessages` (tizimda `gettext` kerak).
- OpenAPI sxema (drf-spectacular o'rnatilgan bo'lsa): `uv run python manage.py spectacular --validate --fail-on-warn > /dev/null`.
- Vositalar o'rnatilmagan bo'lsa, o'rnatishni taklif qil. O'zing yuklab olma.

## Qoidalar

- **View va serializer:**
  - view yupqa: tekshiruv serializer'da, mantiq `services.py` da;
  - har bir ViewSet va APIView'da `permission_classes` aniq yozilgan. `DEFAULT_PERMISSION_CLASSES` `IsAuthenticated`, ochiq endpoint'lar alohida belgilanadi;
  - queryset foydalanuvchi bo'yicha `get_queryset` da filtrlanadi, obyekt darajasidagi ruxsat `has_object_permission` bilan (IDOR'dan himoya);
  - serializer'da `fields` aniq ro'yxat bilan yoziladi, `__all__` emas. Parol hash'i kabi maydonlar javobga tushmaydi;
  - ro'yxat endpoint'larida pagination (`DEFAULT_PAGINATION_CLASS`, `PAGE_SIZE`), filtrlash `django-filter` bilan (ruxsat bilan);
  - N+1 so'rovlar `select_related` va `prefetch_related` bilan oldi olinadi.
- **API kontrakti:**
  - yo'llar versiyalangan (`/api/v1/...`). Mavjud maydonni o'chirish yoki nomini o'zgartirish faqat yangi versiyada;
  - xatolar bir xil shaklda, DRF `EXCEPTION_HANDLER` orqali. 500 xatosining tafsiloti klientga chiqmaydi;
  - OpenAPI sxema `drf-spectacular` bilan (ruxsat bilan). Endpoint'lar va javob maydonlari `docs/PROJECT_MAP.md` ning "O'zgarmas kontrakt" bo'limida turadi;
  - sanalar ISO 8601 formatida va UTC'da: `USE_TZ = True` va `TIME_ZONE = "UTC"`. DRF vaqtni `TIME_ZONE` ga o'giradi: `Asia/Tashkent` bo'lsa javobda `+05:00` chiqadi. Toshkent vaqtida ko'rsatishni klient qiladi ([`~/.claude/umumiy/ozbekiston.md`](../umumiy/ozbekiston.md)). Pul summalari `DecimalField` da.
- **i18n:** API xabarlari `gettext_lazy` orqali, til `Accept-Language` header'idan (`LocaleMiddleware`). Ma'lumot maydonlarini tarjima qilish kerak bo'lsa, rejada alohida hal qilinadi ([`~/.claude/umumiy/i18n.md`](../umumiy/i18n.md)).
- **Baza:**
  - sxema faqat Django migratsiyasi bilan o'zgaradi, migratsiya fayli qo'lda ko'rib chiqiladi;
  - ma'lumot migratsiyasi `RunPython` bilan, `reverse_code` yozilgan holda;
  - tez-tez filtrlanadigan maydonlarga `db_index` yoki `Meta.indexes`.

## Xavfsizlik

- Production'da `DEBUG=False`. `ALLOWED_HOSTS` da aniq domenlar. `SECURE_SSL_REDIRECT`, `SESSION_COOKIE_SECURE`, `CSRF_COOKIE_SECURE` va `SECURE_HSTS_SECONDS` yoqilgan, nginx orqasida `SECURE_PROXY_SSL_HEADER` o'rnatilgan. Session auth tanlansa, `CSRF_TRUSTED_ORIGINS` da aniq domenlar.
- `DJANGO_SETTINGS_MODULE=config.settings.prod uv run python manage.py check --deploy` ogohlantirishsiz o'tadi. Istisno: `security.W005` (`SECURE_HSTS_INCLUDE_SUBDOMAINS`) va `security.W021` (`SECURE_HSTS_PRELOAD`) faqat foydalanuvchi ruxsati bilan yoqiladi: ular mijozning HTTPS'siz subdomenlarini buzadi va brauzerlardan qaytarib olish qiyin. Ruxsat bo'lmasa, ikkalasi sababi izohi bilan to'liq ID'lari bilan yoziladi: `SILENCED_SYSTEM_CHECKS = ["security.W005", "security.W021"]`. Qisqa `W005` ogohlantirishni o'chirmaydi. `SECURE_HSTS_SECONDS` kichik qiymatdan (masalan, 3600) boshlanadi va HTTPS barqaror ishlagach oshiriladi.
- Auth klient turiga qarab tanlanadi:
  - mobil ilova yoki boshqa domendagi frontend: qisqa muddatli access va refresh JWT (masalan, `djangorestframework-simplejwt`, ruxsat bilan);
  - bitta domendagi brauzer: session va CSRF.
  `SECRET_KEY` va JWT kaliti faqat `.env` da.
- CORS faqat `.env` dagi originlarga ruxsat beradi (`django-cors-headers`, ruxsat bilan), credentials bilan `*` ishlatilmaydi.
- Login va ochiq endpoint'larda DRF `throttle_classes` (`AnonRateThrottle`, `UserRateThrottle`). Hisoblagich Django keshida turadi: standart `LocMemCache` har worker'da alohida va restartda nolga tushadi, N worker'da chegara N marta oshadi, shuning uchun bir nechta worker'da umumiy kesh (Redis, ruxsat bilan). Login, OTP va parol tiklashda brute force himoyasi: hisob va IP bo'yicha alohida hisoblagich, qulf va bir xil javob ([xavfsizlik.md](../umumiy/xavfsizlik.md), X-08). IP bo'yicha throttle va nginx `limit_req` bunga yetmaydi, ular qo'shimcha qatlam.
- Production'da sxema va Swagger/Redoc sahifalari yopiq yoki faqat admin'ga ochiq. Browsable API o'chirilgan: `DEFAULT_RENDERER_CLASSES` da faqat `JSONRenderer`.
- SQL ORM orqali yoziladi. `raw()` va `cursor.execute()` faqat parametrlar bilan ishlatiladi.
- Fayl yuklashda tur va hajm cheklanadi, `MEDIA_ROOT` kod papkasidan tashqarida turadi.
- Production'da Django admin standart `/admin/` yo'lida turmaydi. Loglarga token, parol va shaxsiy ma'lumot yozilmaydi.

## Test va tayyor mezoni

- `pytest` + `pytest-django`, alohida test bazasi bilan, so'rovlar DRF `APIClient` orqali. Har bir endpoint uchun: muvaffaqiyatli javob, validatsiya xatosi, auth'siz so'rov (JWT yoki Token auth'da 401; session auth birinchi bo'lsa DRF 403 qaytaradi), boshqa foydalanuvchining obyekti (403 yoki 404).
- Tayyor degani:
  - ruff toza, pytest o'tadi;
  - `makemigrations --check --dry-run` va `check --deploy` toza;
  - OpenAPI sxema ogohlantirishsiz yig'iladi (drf-spectacular bo'lsa);
  - `docs/PROJECT_MAP.md` dagi kontrakt kod bilan mos;
  - hisobotda `curl` bilan qo'lda tekshirish qadamlari yozilgan.

## Deploy

- Production buyruqlari va WSGI server `DJANGO_SETTINGS_MODULE=config.settings.prod` bilan ishlaydi, chunki `manage.py` odatda dev sozlamasini standart qiladi. Qiymat servis muhitida turadi (compose `environment`, systemd `Environment=`), qo'lda bajariladigan buyruqda `export` bilan.
- `uv sync --frozen --no-dev`, `uv run --no-sync python manage.py migrate`, `uv run --no-sync python manage.py compilemessages` (serverda `gettext` kerak), `uv run --no-sync python manage.py collectstatic --noinput` (admin statik fayllari uchun), keyin WSGI server (masalan, gunicorn, ruxsat bilan) `127.0.0.1:<port>` da. `runserver` production'da ishlatilmaydi. `--no-sync` majburiy: oddiy `uv run` muhitni dev bog'liqliklari bilan qayta sinxronlaydi.
- Reverse proxy (masalan, nginx) HTTPS'ni yoqadi, `/static/` va `/media/` ni beradi, qolganini backend'ga yo'naltiradi.
- `.env` serverda `.env.example` asosida yaratiladi. Docker fayllari va nginx config'i: `/deploy`.
