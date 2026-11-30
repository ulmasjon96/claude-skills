# Mini App

Mini App bu bot va Telegram ichida ochiladigan web sahifa. Skelet `web-app` turida bo'ladi: `backend/` (FastAPI) va `frontend/` (React + TS + Vite + Tailwind). Bot `backend/bot/` paketida turadi: backend bilan bitta `pyproject.toml`, `uv.lock` va Python muhiti. Bot va backend bitta bazani ishlatadi, modellar va migratsiyalar `backend/` da bo'ladi.

**Bitta Alembic muhiti.** Mini App'da `bot/db/` va ildizdagi `migrations/` yaratilmaydi: [qurish.md](qurish.md) ning 1-bo'limidagi baza ulanishi va Alembic hamda 2-bo'limidagi model va migratsiya qadamlari `backend/` da (`backend/app/models/`, `backend/migrations/`) bajariladi. qurish.md dagi `bot/...` yo'llari Mini App'da `backend/bot/...` bo'ladi.

**Ishga tushirish.** Bot modellarni `from app.models import ...` bilan oladi va `backend/` ichidan ishga tushadi: `cd backend && uv run python -m bot`. Ildizdan `python -m bot` `app` paketini topmaydi, `backend/` yonidagi alohida `bot/` papkasi esa backend muhitini olmaydi.

**Deploy.** Bot alohida image'siz, backend image'idan ishga tushadi. `docker-compose.prod.yml` andozasidagi `bot` servisida `build: ./bot` o'rniga: `image: <loyiha>-backend:${IMAGE_TAG:?IMAGE_TAG .env da bo'lishi kerak}` (backend bilan bir xil teg), `command: ["python", "-m", "bot"]`, `environment:` da bot nomlari (`BOT_TOKEN`, `DATABASE_URL` ...). `Dockerfile.python` `COPY . .` bilan `backend/bot/` ni ham oladi.

## 1. Auth: `initData`

- **Frontend** `window.Telegram.WebApp.initData` ni (xom satr) har bir so'rovda header'da yuboradi: `Authorization: tma <initData>`.
- **Backend** imzoni aiogram'ning tayyor funksiyasi bilan tekshiradi. Kriptografiyani qo'lda yozmang:

  ```python
  from datetime import datetime, timezone
  from typing import Annotated

  from aiogram.utils.web_app import safe_parse_webapp_init_data
  from fastapi import Header, HTTPException, status

  from app.core.config import settings  # BOT_TOKEN (SecretStr, qurish.md dagidek) va INIT_DATA_MAX_AGE faqat sozlamadan

  def telegram_user_id(authorization: Annotated[str | None, Header()] = None) -> int:
      rad = HTTPException(status.HTTP_401_UNAUTHORIZED, "initData noto'g'ri")
      if not authorization or not authorization.startswith("tma "):
          raise rad
      try:  # imzo noto'g'ri bo'lsa ValueError. SecretStr'ni to'g'ridan-to'g'ri bersa AttributeError va 500 bo'ladi
          data = safe_parse_webapp_init_data(token=settings.bot_token.get_secret_value(),
                                             init_data=authorization.removeprefix("tma "))
      except ValueError:
          raise rad from None
      eskirgan = (datetime.now(timezone.utc) - data.auth_date).total_seconds() > settings.init_data_max_age
      if data.user is None or eskirgan:
          raise rad
      return data.user.id  # tekshirilgan foydalanuvchi ID'si
  ```

- **Ulash:** endpoint'da `user_id: Annotated[int, Depends(telegram_user_id)]`. Token va muddat dependency argumenti bo'lmaydi: FastAPI ularni so'rov parametridan olardi va hujumchi o'z boti tokeni bilan shu token imzolagan `initData` ni yuborib, istalgan `user.id` bilan kirardi. Imzo xatosi, eskirgan ma'lumot va `user` yo'qligi 500 emas, 401 beradi.
- **`.env.example`:** `BOT_TOKEN=` va `INIT_DATA_MAX_AGE=86400` (soniya).
- **Talablar va testlar:** `~/.claude/umumiy/xavfsizlik.md`, X-19. Bu yerda faqat amalga oshirish namunasi.

## 2. Frontend

- **Mini App qoidalari:** `~/.claude/umumiy/telegram-webapp.md`: skript va versiyalar, mavzu ranglari, `MainButton` va `BackButton`, mobil o'lchamlar va safe area, xavfli amallar uchun tasdiq va PIN.
- **Sifat:** mobile-first, loading, error va empty holatlari: `~/.claude/umumiy/frontend.md`.
- **Til:** standart qiymat `initDataUnsafe.user.language_code` dan olinadi (faqat interfeys uchun). Foydalanuvchi tanlagan til saqlanadi.

## 3. Bot tomoni

- Mini App menu button yoki inline tugma orqali `WebAppInfo(url=...)` bilan ochiladi.
- URL faqat HTTPS bo'lishi kerak:
  - lokal ishda tunnel kerak (ngrok yoki cloudflared, ruxsat bilan);
  - production'da domen kerak (`/deploy`).
- BotFather sozlamalarini (Mini App URL, `/setdomain`) foydalanuvchi o'zi qiladi. Hisobotda buni qadam sifatida yoz.
