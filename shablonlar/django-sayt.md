<!-- Shablon: Django sayt (server-rendered templates + PostgreSQL). Loyiha CLAUDE.md fayli uni import qiladi. Skelet /yangi-loyiha web-app bilan yaratiladi, keyin /yangi-sayt importni shu faylga almashtiradi. Tizim tavsifi: qollanma/10-ish-tizimi.md -->

# Loyiha turi: Django sayt (server-rendered templates + PostgreSQL)

Bu umumiy shablon. Loyiha `CLAUDE.md` faylidagi farqlar shu shablondan ustun turadi. Stekdagi har bir kutubxona loyihaga baribir faqat ruxsat bilan qo'shiladi.

## Stek

- Python 3.12+, Django 5.2 LTS yoki 6.x (tanlov loyiha boshida, `pyproject.toml` da chegara bilan: `django>=5.2,<6` yoki joriy 6.x seriyasi; DRF va boshqa paketlar shu versiyani qo'llashi rasmiy hujjatdan tekshiriladi), psycopg 3, `uv`. Sozlamalar muhit o'zgaruvchilaridan o'qiladi.
- Sahifalar serverda Django templates bilan yig'iladi. Statik CSS va vanilla JS (ES modules), React yo'q. Tailwind, htmx yoki Alpine.js faqat ruxsat bilan.
- i18n: Django i18n (uz/ru/en), tarjimalar `locale/` da.
- Baza: PostgreSQL 15+. Lokal ishda `docker-compose.yml` orqali.

## Papka tuzilmasi

```text
.
├── manage.py
├── config/
│   ├── settings/          # base.py, dev.py, prod.py
│   ├── urls.py            # i18n_patterns, admin, sitemap
│   └── wsgi.py, asgi.py
├── apps/<app>/            # models, forms, views, urls, services, admin, tests/, migrations/
│   └── templates/<app>/   # ilova sahifalari
├── templates/             # base.html, partials/, 404.html, 500.html
├── static/{css,js,img}
├── locale/                # uz, ru, en tarjimalari (.po)
├── docs/
├── pyproject.toml
├── docker-compose.yml
└── .env.example
```

## Buyruqlar

- Ishga tushirish: `uv sync`, `uv run python manage.py runserver`.
- Tekshiruv: `uv run ruff format .`, `uv run ruff check .`, `uv run pytest`, `uv run python manage.py check`.
- Migratsiya: `uv run python manage.py makemigrations <app>`, keyin faylni ko'rib chiq, so'ng `uv run python manage.py migrate`. Yetishmayotgan migratsiyani topish: `uv run python manage.py makemigrations --check --dry-run`.
- Tarjima: `uv run python manage.py makemessages -l uz -l ru -l en`, keyin `uv run python manage.py compilemessages` (tizimda `gettext` kerak).
- Statik CSS va JS: `npx --no prettier --write static`. `.prettierignore` da `**/templates/**` turadi, chunki prettier Django teglarini (`{% %}`) buzadi.
- Vositalar o'rnatilmagan bo'lsa, o'rnatishni taklif qil. O'zing yuklab olma. `npx --no` vositani yuklamaydi: u `node_modules/.bin/` da bo'lmasa, buyruq xato beradi va o'rnatish (`npm i -D <vosita>`) ruxsat bilan taklif qilinadi. `--no` siz `npx` TTY bo'lmasa paketni so'ramasdan yuklaydi. Ildizda `package.json` bo'lmasa, prettier uchun avval `npm init -y` va `npm i -D prettier` taklif qilinadi.

## Qoidalar

- **View va formalar:**
  - view yupqa: kiritilgan ma'lumot `Form` yoki `ModelForm` da tekshiriladi, mantiq `services.py` da;
  - CBV yoki FBV: loyihada qaysi biri ishlatilgan bo'lsa, shunisi;
  - POST muvaffaqiyatli bo'lsa, redirect qilinadi (PRG), natija `messages` bilan ko'rsatiladi;
  - obyekt `get_object_or_404` bilan va egasi bo'yicha filtr bilan olinadi: `Model.objects.filter(owner=request.user)` (IDOR'dan himoya);
  - yopiq sahifalarda `LoginRequiredMixin` yoki `login_required`, rollar uchun `PermissionRequiredMixin` yoki guruhlar;
  - ro'yxat sahifalarida `Paginator` (`paginate_by`). N+1 so'rovlar `select_related` va `prefetch_related` bilan oldi olinadi.
- **Templates:**
  - har bir sahifa `base.html` dan meros oladi (`{% extends %}`), takrorlanadigan qism `{% include %}` bilan;
  - har bir POST formada `{% csrf_token %}`;
  - autoescape o'chirilmaydi. `|safe` va `mark_safe` faqat ishonchli, tozalangan matnga;
  - mantiq template'da emas, view yoki template tag'da;
  - foydalanuvchiga chiqadigan har bir matn `{% translate %}` yoki `{% blocktranslate %}` ichida, Python'da `gettext_lazy` ([`~/.claude/umumiy/i18n.md`](../umumiy/i18n.md)).
- **Sahifa sifati:** mobile-first CSS, formalarda `label` va maydon xatolari, bo'sh ro'yxat holati, 404 va 500 sahifalari ([`~/.claude/umumiy/frontend.md`](../umumiy/frontend.md)). JS `type="module"` bilan ulanadi, inline `<script>` o'rniga `static/js/`.
- **SEO:**
  - har sahifada `{% block title %}` va `meta description`, `<html lang="{{ LANGUAGE_CODE }}">`. `LANGUAGE_CODE` kontekstga o'zi tushmaydi: bazaviy shablonda `{% load i18n %}{% get_current_language as LANGUAGE_CODE %}` yoki `TEMPLATES` da `django.template.context_processors.i18n`;
  - tillar `i18n_patterns` bilan URL prefiksida (`/ru/`, `/en/`), `hreflang` havolalari bilan;
  - `django.contrib.sitemaps` bilan `sitemap.xml`, `robots.txt`.
- **Baza:**
  - sxema faqat Django migratsiyasi bilan o'zgaradi, migratsiya fayli qo'lda ko'rib chiqiladi;
  - ma'lumot migratsiyasi `RunPython` bilan, `reverse_code` yozilgan holda;
  - tez-tez filtrlanadigan maydonlarga `db_index` yoki `Meta.indexes`.

## Xavfsizlik

- Production'da `DEBUG=False`. `ALLOWED_HOSTS` va `CSRF_TRUSTED_ORIGINS` da aniq domenlar.
- `SECURE_SSL_REDIRECT`, `SESSION_COOKIE_SECURE`, `CSRF_COOKIE_SECURE` va `SECURE_HSTS_SECONDS` yoqilgan. Nginx orqasida `SECURE_PROXY_SSL_HEADER` o'rnatilgan.
- `DJANGO_SETTINGS_MODULE=config.settings.prod uv run python manage.py check --deploy` ogohlantirishsiz o'tadi. Istisno: `security.W005` (`SECURE_HSTS_INCLUDE_SUBDOMAINS`) va `security.W021` (`SECURE_HSTS_PRELOAD`) faqat foydalanuvchi ruxsati bilan yoqiladi: ular mijozning HTTPS'siz subdomenlarini buzadi va brauzerlardan qaytarib olish qiyin. Ruxsat bo'lmasa, ikkalasi sababi izohi bilan to'liq ID'lari bilan yoziladi: `SILENCED_SYSTEM_CHECKS = ["security.W005", "security.W021"]`. Qisqa `W005` ogohlantirishni o'chirmaydi. `SECURE_HSTS_SECONDS` kichik qiymatdan (masalan, 3600) boshlanadi va HTTPS barqaror ishlagach oshiriladi.
- Parollar Django auth bilan hash qilinadi. Cookie sessiyali forma va view'larda `csrf_exempt` ishlatilmaydi. Istisno: tashqi xizmat webhook'i (to'lov), unda imzo yoki secret har qanday mantiqdan oldin tekshiriladi ([`~/.claude/umumiy/xavfsizlik.md`](../umumiy/xavfsizlik.md), X-24).
- Login, ro'yxatdan o'tish va ochiq formalarda rate limit (`django-ratelimit`, ruxsat bilan) va honeypot maydon. Hisoblagich Django keshida: standart `LocMemCache` har worker'da alohida, bir nechta worker'da umumiy kesh (Redis). Login va parol tiklashda brute force himoyasi: hisob va IP bo'yicha alohida hisoblagich, qulf va bir xil javob ([xavfsizlik.md](../umumiy/xavfsizlik.md), X-08). nginx `limit_req` faqat qo'shimcha qatlam.
- `Content-Security-Policy` header'i: Django 6.x'da o'rnatilgan CSP bilan (`django.middleware.csp.ContentSecurityPolicyMiddleware`, `SECURE_CSP`, sinov uchun `SECURE_CSP_REPORT_ONLY`; inline skriptga nonce: `django.template.context_processors.csp` va `nonce="{{ csp_nonce }}"`; nomlar rasmiy hujjatdan tekshiriladi). Django 5.2 LTS'da o'rnatilgan CSP yo'q: nginx'da yoki `django-csp` bilan (ruxsat bilan). `X-Content-Type-Options` va `Referrer-Policy` Django `SecurityMiddleware` orqali.
- SQL ORM orqali yoziladi. `raw()` va `cursor.execute()` faqat parametrlar bilan ishlatiladi.
- Fayl yuklashda tur va hajm cheklanadi, `MEDIA_ROOT` kod papkasidan tashqarida turadi.
- Production'da Django admin standart `/admin/` yo'lida turmaydi. Loglarga token, parol va shaxsiy ma'lumot yozilmaydi.

## Test va tayyor mezoni

- `pytest` + `pytest-django`, alohida test bazasi bilan. Sahifalar Django `Client` orqali tekshiriladi: status kodi, kontekst, forma xatolari, ruxsatsiz kirish (302 yoki 403), boshqa foydalanuvchining obyekti (404).
- Tayyor degani:
  - ruff toza, pytest o'tadi;
  - `makemigrations --check --dry-run` va `check --deploy` toza;
  - yangi matnlar uchala tilda tarjima qilingan (`makemessages`, keyin `compilemessages`);
  - sahifalar 360px va 1440px kengliklarda tekshirilgan;
  - hisobotda qo'lda tekshirish qadamlari yozilgan.

## Deploy

- Production buyruqlari va WSGI server `DJANGO_SETTINGS_MODULE=config.settings.prod` bilan ishlaydi, chunki `manage.py` odatda dev sozlamasini standart qiladi. Qiymat servis muhitida turadi (compose `environment`, systemd `Environment=`), qo'lda bajariladigan buyruqda `export` bilan.
- `uv sync --frozen --no-dev`, `uv run --no-sync python manage.py migrate`, `uv run --no-sync python manage.py compilemessages`, `uv run --no-sync python manage.py collectstatic --noinput`, keyin WSGI server (masalan, gunicorn, ruxsat bilan) `127.0.0.1:<port>` da. `runserver` production'da ishlatilmaydi. `--no-sync` majburiy: oddiy `uv run` muhitni dev bog'liqliklari bilan qayta sinxronlaydi.
- Reverse proxy (masalan, nginx) HTTPS'ni yoqadi, `/static/` (`STATIC_ROOT`) va `/media/` ni o'zi beradi, qolganini Django'ga yo'naltiradi.
- `.env` serverda `.env.example` asosida yaratiladi. Docker fayllari va nginx config'i: `/deploy`.
