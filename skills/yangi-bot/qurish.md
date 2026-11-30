# Bot qurish tartibi

Stek, papka tuzilmasi va xavfsizlik qoidalari `~/.claude/shablonlar/tg-bot.md` shablonida. Bu faylda qurish tartibi va namunalar.

## 1. Asos

Kutubxonalar (rejada tasdiqlangandan keyin):

```bash
uv add aiogram "sqlalchemy[asyncio]" asyncpg alembic pydantic-settings
uv add --dev ruff pytest pytest-asyncio
```

| Fayl                            | Nima turadi                                                                                                   |
| ------------------------------- | ------------------------------------------------------------------------------------------------------------- |
| `bot/__main__.py`               | `Bot`, `Dispatcher`, router'larni va middleware'larni ulash, `on_shutdown` da baza engine'ini yopish, `logging` sozlamasi, polling yoki webhook (config bo'yicha) |
| `bot/config.py`                 | pydantic-settings: `BOT_TOKEN` (`SecretStr`), `ADMIN_IDS`, `DATABASE_URL`, `LOG_LEVEL`, `WEBHOOK_URL`, `WEBHOOK_SECRET`. `ADMIN_IDS: Annotated[list[int], NoDecode]` va vergul bo'yicha `field_validator("ADMIN_IDS", mode="before")`: pydantic-settings `list[int]` ni env'dan JSON deb o'qiydi va `123,456` da `SettingsError` beradi. `tests/test_config.py` da vergulli va bo'sh qiymat |
| `bot/db/base.py`, `session.py`  | `DeclarativeBase`, `create_async_engine`, `async_sessionmaker`                                                |
| `bot/middlewares/db.py`         | Har bir update uchun sessiya: `data["session"]`                                                               |
| `bot/middlewares/throttling.py` | Foydalanuvchi bo'yicha oddiy throttling                                                                       |
| `bot/filters/admin.py`          | `from_user.id` ning `ADMIN_IDS` ichida bo'lishi                                                               |
| `bot/handlers/errors.py`        | Umumiy error handler: foydalanuvchiga tushunarli matn, logga tafsilot                                         |
| `bot/texts.py` yoki `locales/`  | i18n: `~/.claude/umumiy/i18n.md`                                                                              |
| `migrations/`                   | `uv run alembic init -t async migrations`. `env.py` da `target_metadata = Base.metadata`, URL `config` dan olinadi |
| `tests/conftest.py`             | `Bot`, `Message` va `CallbackQuery` mock'lari, test bazasi                                                    |

Lokal baza uchun `docker-compose.yml`. Port 5433, chunki kompyuterdagi PostgreSQL 5432 ni band qilgan bo'lishi mumkin:

```yaml
services:
  db:
    image: postgres:16-alpine
    environment:
      POSTGRES_USER: ${POSTGRES_USER:-bot}
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD:?POSTGRES_PASSWORD .env da bo'lishi kerak}
      POSTGRES_DB: ${POSTGRES_DB:-bot}
    ports:
      - "127.0.0.1:${POSTGRES_PORT:-5433}:5432"
    volumes:
      - pgdata:/var/lib/postgresql/data
volumes:
  pgdata:
```

- `.env.example` ga `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB` va `POSTGRES_PORT` qo'shiladi. `DATABASE_URL` namunasi: `postgresql+asyncpg://bot:<parol>@localhost:5433/bot`. Skelet `.env.example` idagi `DATABASE_URL` izohida port 5432: u 5433 ga almashtiriladi, aks holda izohdan nusxa olingan URL kompyuterdagi boshqa PostgreSQL'ga ulanadi.
- Bazani foydalanuvchi `docker compose up -d db` bilan o'zi ishga tushiradi. `.env` ni ham u o'zi to'ldiradi.

## 2. Bitta funksiya

1. **Model:** `bot/db/models/<nom>.py`. `Mapped[...]` va `mapped_column` ishlatiladi, kerakli index va foreign key qo'yiladi.
2. **Migratsiya:**
   - `uv run alembic revision --autogenerate -m "<izoh>"`;
   - faylni o'qib, `~/.claude/umumiy/postgres.md` ning 4-bo'limi bo'yicha tekshir;
   - lokal bazada: `uv run alembic upgrade head` → `uv run alembic downgrade -1` → `uv run alembic upgrade head`.
3. **Service:** `bot/services/<nom>.py`. Biznes mantiq shu yerda. Sessiya argument sifatida beriladi, service Telegram obyektlarini bilmaydi.
4. **Handler:** `bot/handlers/<nom>.py`. Har bir modulda o'z `Router` i bor va u `__main__.py` da ulanadi. Handler xabarni qabul qiladi, service'ni chaqiradi va javob beradi.
5. **Keyboard:** `bot/keyboards/<nom>.py`. `callback_data` aiogram'ning `CallbackData` factory'si bilan yoziladi, 64 baytdan oshmaydi va unga matn yozilmaydi:

   ```python
   class OrderCb(CallbackData, prefix="ord"):
       action: str
       order_id: int
   ```

6. **FSM:** `bot/states/<nom>.py`, `StatesGroup` bilan. Har bir qadamda kiritilgan ma'lumot tekshiriladi va "Bekor qilish" tugmasi bo'ladi.
7. **Matnlar:** uz/ru/en kalitlari bilan yoziladi (`~/.claude/umumiy/i18n.md`).
8. **Testlar:** `tests/test_<nom>.py`. Service mantiqi va handler javobi tekshiriladi, `Message` va `CallbackQuery` mock qilinadi. Haqiqiy token ishlatilmaydi.
9. **Tekshiruv:**

   ```bash
   uv run ruff format . && uv run ruff check .
   uv run pytest
   uv run python -m compileall -q bot   # sintaksis, token kerak emas
   ```

   Keyin `~/.claude/umumiy/fayllararo.md`, 8-bo'lim: har yangi `Router` `__main__.py` da ulangan va har tugmaning `callback_data` siga handler bor. Testlar handler'ni to'g'ridan-to'g'ri chaqiradi, shuning uchun bu xatolarni ko'rmaydi.

## 3. Admin funksiyalari

- Admin funksiyalari alohida `admin` router'ida turadi, admin filtri router darajasida qo'yiladi. aiogram 3 da filtr har bir hodisa turiga (observer) alohida beriladi, shuning uchun router'dagi har bir tur filtrlanadi:

  ```python
  router.message.filter(AdminFilter())
  router.callback_query.filter(AdminFilter())
  ```

  Faqat `router.message.filter` bo'lsa, admin router'idagi callback tugmalari (tasdiqlash, o'chirish, rassilka pauzasi) har qanday foydalanuvchida ishlaydi.
- Admin amalini bajaradigan service huquqni qayta tekshiradi: foydalanuvchi ID'si `ADMIN_IDS` da bo'lmasa, amal bajarilmaydi.
- Test: admin bo'lmagan ID admin buyrug'ini yuborganda ham, admin callback'ini bosganda ham hech narsa bo'lmaydi (service chaqirilmaydi, javob yo'q).
- Ommaviy xabar yuborishda:
  - `TelegramRetryAfter` ushlanadi;
  - yuborishlar orasida `asyncio.sleep` bo'ladi;
  - botni bloklagan foydalanuvchilar (`TelegramForbiddenError`) bazada belgilanadi.
- Admin amallari logga yoziladi: kim, qachon, nima qildi. Shaxsiy ma'lumot logga yozilmaydi.
