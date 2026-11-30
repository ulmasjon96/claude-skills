# Skeletni Django'ga o'tkazish

`/yangi-loyiha` da Django turi yo'q. Shuning uchun skelet `web-app` turida yaratiladi, keyin bu qadamlar bilan tanlangan Django variantiga o'tkaziladi. Hammasi bitta commit'da va faqat ruxsat bilan bajariladi.

**Branch: birinchi ish.** `/yangi-loyiha` dan keyin repo `main` da turadi, `main` ga commit esa taqiqlangan. Shuning uchun fayllarga tegishdan oldin `~/.claude/umumiy/ish-tartibi.md`, 1-bo'lim bo'yicha `chore/django-<variant>` branch'i ochiladi.

## Variantlar

| Variant | Shablon | Loyiha turi matni | `frontend/` | Formatter config'lari |
| --- | --- | --- | --- | --- |
| `django`: React bilan | `web-app-django.md` | `web ilova (Django + DRF + React + PostgreSQL)` | qoladi | o'zgarmaydi |
| `django-sayt`: server-rendered | `django-sayt.md` | `Django sayt (server-rendered templates + PostgreSQL)` | olib tashlanadi | `.prettierrc` qoladi, `.prettierignore` qo'shiladi |
| `django-api`: faqat API | `django-api.md` | `API (Django + DRF + PostgreSQL)` | olib tashlanadi | `.prettierrc` olib tashlanadi |

- `frontend/` ichida faqat skelet qo'ygan `eslint.config.mjs` bo'lsagina olib tashlanadi. Boshqa fayl bo'lsa, to'xta va so'ra.
- `ruff.toml` uchala variantda qoladi.

## 1. `CLAUDE.md`

- Import qatori `@~/.claude/shablonlar/web-app.md` ni jadvaldagi shablonga almashtir, masalan `@~/.claude/shablonlar/django-sayt.md`. U alohida qatorda turadi va backtick ichiga olinmaydi.
- "Loyihaga xos" bo'limidagi loyiha turi: jadvaldagi matn.

## 2. `.env.example`

Backend bo'limini Django o'zgaruvchilariga almashtir. Lokal PostgreSQL qatorlari qoladi:

```text
# Backend (Django)
# Sozlamalar moduli: lokalda dev, serverda config.settings.prod
DJANGO_SETTINGS_MODULE=config.settings.dev
DJANGO_SECRET_KEY=
DJANGO_DEBUG=False
# Vergul bilan: example.uz,www.example.uz
DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1
CSRF_TRUSTED_ORIGINS=http://localhost:5173
CORS_ALLOWED_ORIGINS=http://localhost:5173
# Misol: postgres://app:<parol>@localhost:5432/app
DATABASE_URL=
```

Variant bo'yicha farqlar:

- **`django`:** frontend qismi (`VITE_API_URL`) qoladi.
- **`django-sayt`:** frontend qismi va `CORS_ALLOWED_ORIGINS` olib tashlanadi. `CSRF_TRUSTED_ORIGINS` bo'sh qoladi, production'da unga `https://<domen>` yoziladi.
- **`django-api`:** frontend qismi olib tashlanadi. `CORS_ALLOWED_ORIGINS` ga API'ni ishlatadigan frontend originlari yoziladi. `CSRF_TRUSTED_ORIGINS` faqat session auth tanlansa qoladi.

`JWT_SECRET` va token muddatlari faqat JWT tanlansa qoladi. Auth usuli talablardan olinadi.

## 3. `.gitignore`

Django qatorlarini qo'sh:

```text
# Django
/staticfiles/
*.mo
```

- Qatorlar ildizga bog'langan (`/` bilan): bog'lanmagan `staticfiles/` yoki `media/` istalgan chuqurlikdagi papkani, masalan monorepo'dagi `webapp/src/media/` manba papkasini ham yashiradi.
- `django` variantida `manage.py` `backend/` da: `/staticfiles/` o'rniga `/backend/staticfiles/`. Monorepo'da `/staticfiles/` qism papkasiga nisbatan yoziladi (`/backend/staticfiles/`, `monorepo-skelet.md`, 2-bo'lim).
- `media/` qo'shilmaydi: `web-app` andozasida `/media/` va `/backend/media/` bor.

## 4. `frontend/` va formatter

Faqat `django-sayt` va `django-api` da:

- `frontend/` olib tashlanadi (yuqoridagi shart bilan).
- **`django-sayt`:** `.prettierignore` yaratiladi. Prettier HTML parser'i Django teglarini (`{% %}`) buzadi, shuning uchun templates formatlanmaydi:

  ```text
  # Django templates: prettier {% %} teglarini buzadi
  **/templates/**
  ```

- **`django-api`:** `.prettierrc` olib tashlanadi, chunki loyihada JS, CSS va HTML yo'q.

## 5. `README.md`

O'rnatish, ishga tushirish, tekshiruv va deploy buyruqlarini jadvaldagi shablonning "Buyruqlar" va "Deploy" bo'limlaridan qayta yoz.

## 6. `docs/`

- **`ARXITEKTURA.md`:** shablon havolasi va stek joyida yangilanadi.
- **`QARORLAR.md`** ga yangi yozuv:

  ```markdown
  ## YYYY-MM-DD — Backend: Django (<variant>)

  - **Qaror:** <jadvaldagi loyiha turi matni>, shablon `<shablon>`.
  - **Sabab:** <foydalanuvchi aytgan sabab yoki "foydalanuvchi tanlovi">.
  - **Muqobillar:** FastAPI (`web-app.md`) va boshqa Django variantlari.
  - **Oqibat:** migratsiyalar Django orqali, testlar pytest-django bilan. <django-sayt: sahifalar Django templates'da, React yo'q | django-api: frontend bu repo'da yo'q>.
  ```

- **`CHANGELOG.md`** ga yangi yozuv: `### O'zgardi` ostida "Loyiha turi Django (`<shablon nomi>`) ga o'tkazildi".

## 7. Commit va qayta ochish

- Commit `chore/django-<variant>` branch'ida: `chore: loyiha turi Django (<variant>) ga o'tkazildi`. Olib tashlangan fayllar ham shu commit'ga kiradi. Branch'ni foydalanuvchi ko'rib chiqadi va `main` ga o'zi merge qiladi (`~/.claude/umumiy/git.md`, 6-bo'lim).
- Foydalanuvchiga Claude Code'ni qayta ochishni ayt. Yangi shablon importi tasdiqlanishi kerak, keyin `/context` da tanlangan shablon ko'rinishi kerak.
- Shundan keyin `/yangi-sayt <variant>` qayta ishga tushiriladi.
