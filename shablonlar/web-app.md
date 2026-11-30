<!-- Shablon: web ilova (FastAPI + React + PostgreSQL). Loyiha CLAUDE.md fayli uni import qiladi. Tizim tavsifi: qollanma/10-ish-tizimi.md -->

# Loyiha turi: web ilova (FastAPI + React + PostgreSQL)

Bu umumiy shablon. Loyiha `CLAUDE.md` faylidagi farqlar shu shablondan ustun turadi. Stekdagi har bir kutubxona loyihaga baribir faqat ruxsat bilan qo'shiladi.

## Stek

- Backend: Python 3.12+, FastAPI, Pydantic v2, SQLAlchemy 2 (async) + asyncpg, Alembic, `uv`.
- Frontend: React + TypeScript + Vite + Tailwind CSS. i18n uchun react-i18next (uz/ru/en). Testlar uchun Vitest + Testing Library.
- Baza: PostgreSQL 15+. Lokal ishda `docker-compose.yml` orqali.

## Papka tuzilmasi

```text
.
├── backend/
│   ├── app/
│   │   ├── main.py        # FastAPI ilova, router'larni ulash
│   │   ├── core/          # config (pydantic-settings), security, logging
│   │   ├── api/v1/        # router'lar
│   │   ├── schemas/       # Pydantic: kirish va chiqish sxemalari
│   │   ├── models/        # SQLAlchemy modellari
│   │   ├── services/      # biznes mantiq
│   │   └── db/            # sessiya, repository
│   ├── migrations/        # alembic
│   ├── tests/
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
  - ishga tushirish: `uv sync`, `uv run uvicorn app.main:app --reload`;
  - tekshiruv: `uv run ruff format .`, `uv run ruff check .`, `uv run pytest`;
  - migratsiya: `uv run alembic revision --autogenerate -m "<izoh>"`, keyin faylni ko'rib chiq, so'ng `uv run alembic upgrade head`.
- Frontend (`frontend/` ichida):
  - ishga tushirish: `npm install`, `npm run dev`;
  - tekshiruv: `npx --no prettier --write src`, `npx --no eslint src`, `npx --no tsc --noEmit`, `npx --no vitest run`.
- Vositalar o'rnatilmagan bo'lsa, o'rnatishni taklif qil. O'zing yuklab olma. `npx --no` vositani yuklamaydi: u `node_modules/.bin/` da bo'lmasa, buyruq xato beradi va o'rnatish (`npm i -D <vosita>`) ruxsat bilan taklif qilinadi. `--no` siz `npx` TTY bo'lmasa paketni so'ramasdan yuklaydi.

## Qoidalar

- **Backend:**
  - router yupqa: tekshiruv Pydantic sxemada, mantiq `services/`da, baza bilan ishlash `db/` orqali;
  - har bir endpoint'da `response_model` bor. ORM modeli to'g'ridan-to'g'ri qaytarilmaydi, shunda parol hash'i kabi maydonlar sizib chiqmaydi;
  - DB sessiyasi `Depends` orqali beriladi, bloklovchi chaqiruvlar yo'q;
  - xatolar aniq status bilan `HTTPException` orqali qaytariladi. 500 xatosining tafsiloti klientga chiqmaydi;
  - API versiyalangan (`/api/v1/...`), ro'yxat endpoint'larida `limit` chegarali pagination bor.
- **Frontend:**
  - TypeScript `strict` rejimida, `any` ishlatilmaydi;
  - API chaqiruvlari `src/api/`da turadi, komponent ichida emas. Tiplar backend sxemalariga mos keladi;
  - `dangerouslySetInnerHTML` ishlatilmaydi;
  - `VITE_` bilan boshlanadigan o'zgaruvchilar brauzerga ochiq, ularga maxfiy ma'lumot yozilmaydi;
  - mobile-first: Tailwind'da prefikssiz klass mobil uchun, `md:` va `lg:` kattaroq ekranlar uchun;
  - ma'lumot yuklaydigan har bir komponentda loading, error va empty holatlari bor, ildizda error boundary bor;
  - foydalanuvchiga chiqadigan har bir matn i18n kaliti orqali, uz/ru/en ([`~/.claude/umumiy/i18n.md`](../umumiy/i18n.md));
  - SEO: har bir sahifada `<title>` va `meta description`, `<html lang>`, `robots.txt` va `sitemap.xml`. Batafsil mezon: [`~/.claude/umumiy/frontend.md`](../umumiy/frontend.md).
- **Baza:**
  - sxema faqat Alembic migratsiyasi bilan o'zgaradi;
  - autogenerate natijasi qo'lda tekshiriladi va har bir migratsiyada ishlaydigan `downgrade` bo'ladi;
  - tez-tez filtrlanadigan ustunlarga indeks qo'yiladi, bog'lanishlar foreign key bilan yoziladi.

## Xavfsizlik

- Parollar `argon2` yoki `bcrypt` bilan hash qilinadi.
- Auth: qisqa muddatli access va refresh JWT yoki `HttpOnly`, `Secure`, `SameSite` session cookie. `JWT_SECRET` `.env`da turadi.
- Cookie session tanlansa, CSRF himoyasi qo'shiladi: FastAPI'da u o'rnatilgan holda yo'q. `SameSite=Lax` yoki `Strict` va holatni o'zgartiradigan so'rovlarda CSRF token (double-submit) yoki `Origin` tekshiruvi ([xavfsizlik.md](../umumiy/xavfsizlik.md), X-11).
- Har bir endpoint'da avtorizatsiya bor: foydalanuvchi faqat o'z ma'lumotini ko'radi. Foydalanuvchi ID'si so'rov parametridan emas, token'dan olinadi (IDOR'dan himoya).
- CORS faqat `.env`da ko'rsatilgan originlarga ruxsat beradi, credentials bilan `*` ishlatilmaydi.
- SQL so'rovlar ORM yoki `text()` + bound parametrlar bilan yoziladi.
- Login va ochiq endpoint'larda rate limit bor (masalan, `slowapi`, ruxsat bilan). Uning standart `memory://` hisoblagichi har worker'da alohida: bir nechta worker'da Redis. Login, OTP va parol tiklashda brute force himoyasi: hisob va IP bo'yicha alohida hisoblagich, qulf va bir xil javob ([xavfsizlik.md](../umumiy/xavfsizlik.md), X-08). nginx `limit_req` faqat qo'shimcha qatlam.
- Fayl yuklashda tur va hajm cheklanadi, fayl yangi nom bilan statik ildizdan tashqarida saqlanadi.
- Production'da `docs_url`, `redoc_url` va `openapi_url` `None` yoki himoyalangan, debug o'chirilgan. Faqat `/docs` ni yopish yetmaydi: `/openapi.json` to'liq API sxemasini (admin endpoint'lari bilan) ochiq beradi.
- Loglarga token, parol va shaxsiy ma'lumot yozilmaydi.

## Test va tayyor mezoni

- Backend: `pytest` + `httpx.AsyncClient` (ASGI transport), alohida test bazasi bilan. Dev yoki prod bazasi ishlatilmaydi. Har bir endpoint uchun: muvaffaqiyatli javob, validatsiya xatosi (422), auth'siz so'rov (401 yoki 403: auth dependency qaytaradigan kod testda aniq yoziladi), boshqa foydalanuvchining obyekti (403 yoki 404).
- Frontend: Vitest + Testing Library.
- Tayyor degani:
  - ruff, eslint va `tsc --noEmit` toza;
  - pytest va vitest o'tadi;
  - `alembic upgrade head` va `alembic downgrade -1` ishlaydi;
  - sahifalar 360px va 1440px kengliklarda tekshirilgan;
  - hisobotda qo'lda tekshirish qadamlari yozilgan.

## Deploy

- Backend (`backend/` ichida): `uv sync --frozen --no-dev`, `uv run --no-sync alembic upgrade head`, keyin `uv run --no-sync uvicorn app.main:app --host 127.0.0.1 --port 8000`. `--reload` ishlatilmaydi. `--no-sync` majburiy: oddiy `uv run` muhitni dev bog'liqliklari bilan qayta sinxronlaydi.
- Frontend (`frontend/` ichida): `npm ci`, `npm run build`. Natija (`dist/`) statik fayl sifatida beriladi.
- Reverse proxy (masalan, nginx) HTTPS'ni yoqadi, `dist/` ni beradi va `/api/` ni backend'ga yo'naltiradi.
- `VITE_` o'zgaruvchilari build paytida kodga yoziladi, shuning uchun ular `npm run build` dan oldin beriladi.
- `.env` serverda `.env.example` asosida yaratiladi. `docker-compose.yml` lokal ish uchun. Production'da Docker yoki systemd ishlatilishi loyihada hal qilinadi.
