<!-- Shablon: Telegram bot (Python, aiogram 3). Loyiha CLAUDE.md fayli uni import qiladi. Tizim tavsifi: qollanma/10-ish-tizimi.md -->

# Loyiha turi: Telegram bot (Python, aiogram)

Bu umumiy shablon. Loyiha `CLAUDE.md` faylidagi farqlar shu shablondan ustun turadi. Stekdagi har bir kutubxona loyihaga baribir faqat ruxsat bilan qo'shiladi.

## Stek

- Python 3.12+, aiogram 3.x. Paketlar va virtual muhit uchun `uv`.
- Sozlamalar: `pydantic-settings`, ular `.env` dan o'qiladi.
- Baza kerak bo'lsa: SQLAlchemy 2 (async) + asyncpg (PostgreSQL) yoki aiosqlite, migratsiyalar Alembic bilan.
- Lokal ishlab chiqishda polling, production'da webhook (loyihada hal qilinadi).

## Papka tuzilmasi

```text
.
├── bot/
│   ├── __main__.py      # ishga tushirish: python -m bot
│   ├── config.py        # pydantic-settings
│   ├── texts.py         # foydalanuvchiga chiqadigan matnlar
│   ├── handlers/        # har bir modulda o'z Router'i
│   ├── keyboards/
│   ├── filters/
│   ├── middlewares/     # throttling, DB sessiya, logging
│   ├── states/          # FSM holatlari (StatesGroup)
│   ├── services/        # biznes mantiq
│   └── db/              # modellar, repository, sessiya
├── migrations/          # alembic
├── tests/
├── docs/
├── pyproject.toml       # pytest sozlamalari ([tool.ruff] yozilmaydi)
├── ruff.toml            # ruff sozlamalari: ikkalasi bo'lsa, ruff faqat shuni oladi
├── alembic.ini
└── .env.example
```

## Buyruqlar

- O'rnatish: `uv sync`. Ishga tushirish: `uv run python -m bot`
- Formatlash: `uv run ruff format .`. Lint: `uv run ruff check .` (tuzatish uchun `--fix`)
- Testlar: `uv run pytest`
- Migratsiya: `uv run alembic revision --autogenerate -m "<izoh>"`, keyin faylni ko'rib chiq, so'ng `uv run alembic upgrade head`
- Vositalar o'rnatilmagan bo'lsa, `uv add --dev ruff pytest pytest-asyncio` ni taklif qil.

## Qoidalar

- Handler'lar yupqa bo'lsin: ular faqat xabarni qabul qiladi va javob beradi. Mantiq `services/`da turadi.
- Har bir modulning o'z `Router`i bor va u `__main__.py`da ulanadi.
- Hamma kod asinxron. Bloklovchi chaqiruvlar (`requests`, `time.sleep`, sinxron DB) ishlatilmaydi: o'rniga `httpx`/`aiohttp` va `asyncio.sleep`.
- Callback ma'lumotlari aiogram'ning `CallbackData` factory'si orqali beriladi, satrni qo'lda parse qilma.
- FSM holatlari `StatesGroup` bilan yoziladi. Lokal ishda MemoryStorage, production'da Redis (ruxsat bilan).
- Xatolar uchun umumiy error handler bo'lsin. Foydalanuvchiga tushunarli xabar chiqadi, tafsilot logga yoziladi.
- Logga `logging` moduli bilan yoziladi, `print` ishlatilmaydi.
- Telegram limitlari: xabar 4096 belgigacha, `callback_data` 64 baytgacha. Ommaviy yuborishda throttle qo'y va `TelegramRetryAfter` ni ushla.

## Xavfsizlik

- `BOT_TOKEN` faqat `.env`da turadi va kodda, logda yoki xato xabarida chiqmasin. Token oshkor bo'lsa, `@BotFather` orqali yangilansin.
- Admin buyruqlari `.env`dagi `ADMIN_IDS` ro'yxati bilan filtrlanadi. Foydalanuvchi ID'si xabar matnidan emas, `from_user.id` dan olinadi.
- Kiruvchi har bir ma'lumot tekshiriladi: matn uzunligi, raqam formati, callback ma'lumoti. Callback'ni soxtalashtirish mumkin, shuning uchun huquqni serverda qayta tekshir.
- Webhook HTTPS orqali `secret_token` bilan ishlaydi. Har bir so'rovda `X-Telegram-Bot-Api-Secret-Token` header'i har qanday mantiqdan oldin, doimiy vaqtli solishtirish (`hmac.compare_digest`) bilan tekshiriladi ([xavfsizlik.md](../umumiy/xavfsizlik.md), X-24).
- Mini App `initData` faqat server tomonida tekshiriladi: aiogram `safe_parse_webapp_init_data` yoki rasmiy algoritm, `auth_date` muddati cheklangan, foydalanuvchi ID'si faqat tekshirilgan ma'lumotdan, `initDataUnsafe` dan emas ([xavfsizlik.md](../umumiy/xavfsizlik.md), X-19).
- `parse_mode=HTML` (yoki `DefaultBotProperties` dagi standart rejim) bo'lsa, foydalanuvchi matni, ismi va bazadagi nomlar xabarga `html.escape(..., quote=False)` dan o'tib qo'shiladi, MarkdownV2'da maxsus belgilar escape qilinadi ([xavfsizlik.md](../umumiy/xavfsizlik.md), X-14).
- Flood'ga qarshi throttling middleware bo'lsin.
- SQL so'rovlar ORM yoki `text()` + bound parametrlar bilan yoziladi.
- Foydalanuvchi yuborgan faylning turi va hajmi tekshiriladi, uning nomiga ishonilmaydi.
- Shaxsiy ma'lumot (telefon, ism, ID) minimal saqlanadi va logga yozilmaydi.

## Test va tayyor mezoni

- `pytest` + `pytest-asyncio`. `services/` va handler mantiqi Bot API'ga ulanmasdan, `Bot` va `Message` mock qilinib test qilinadi. Haqiqiy token bilan test yozilmaydi.
- Tayyor degani: ruff toza, testlar o'tadi, `alembic upgrade head` xatosiz ishlaydi va bot `uv run python -m bot` bilan ishga tushadi.
- Hisobotda botni Telegram'da qo'lda tekshirish qadamlari yozilgan.

## Deploy

- Serverda: `uv sync --frozen --no-dev`, baza bo'lsa `uv run --no-sync alembic upgrade head`, keyin `uv run --no-sync python -m bot`. `--no-sync` majburiy: oddiy `uv run` muhitni dev bog'liqliklari bilan qayta sinxronlaydi.
- Bot doimiy jarayon sifatida ishlaydi: systemd service (`Restart=always`) yoki Docker. Qaysi biri ekani loyihada hal qilinadi.
- `.env` serverda `.env.example` asosida yaratiladi.
- Webhook ishlatilsa, HTTPS manzil va `secret_token` kerak (Xavfsizlik bo'limiga qarang). Bitta token bilan bir vaqtda faqat bitta nusxa ishlaydi: polling yoki webhook.
