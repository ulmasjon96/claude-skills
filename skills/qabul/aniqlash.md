# Qabul: stek, ishga tushirish va xavflar

## 1. Stek belgilari

| Belgi | Stek | Shablon (`~/.claude/shablonlar/`) |
| --- | --- | --- |
| `pyproject.toml` + `uv.lock` | Python, uv | — |
| `requirements*.txt`, `Pipfile`, `poetry.lock` | Python, pip, pipenv yoki poetry | — |
| `aiogram` bog'liqliklarda | Telegram bot | `tg-bot.md` |
| `fastapi` bog'liqliklarda | API, web ilova | `web-app.md` |
| `manage.py`, `django` bog'liqliklarda | Django | `web-app-django.md`, `django-sayt.md` yoki `django-api.md` |
| `package.json` + `vite.config.*` | Frontend (React, Vue) | `web-app.md` (`frontend/`) |
| `package.json` + `express` yoki `fastify` | Node.js | `node.md` |
| `composer.json`, `*.php` | PHP sayt | `sayt.md` |
| `go.mod` | Go servis yoki agent | `go.md` |
| `alembic.ini`, `migrations/`, `*/migrations/0001_*.py`, `prisma/` | Migratsiya vositasi | — |
| `Dockerfile`, `docker-compose*.yml` | Docker | — |
| `.github/workflows/*.yml`, `.gitlab-ci.yml` | CI | — |

- Versiyalar manifestdan olinadi: `requires-python`, `engines.node`, `.python-version`, `.nvmrc`, `go.mod` dagi `go` direktivasi. Kompyuterdagi versiya (`python3 --version`, `node --version`) bilan solishtiriladi.
- Hech biri mos kelmasa, stek "aniqlanmadi" deb yoziladi va foydalanuvchidan so'raladi.

## 2. Ishga tushirish qadamlari: qayerdan olinadi

Quyidagi tartibda qidiriladi. Topilgan buyruq manbasi bilan yoziladi (`README.md:42`):

1. `README*`: "Install", "Run", "Запуск", "O'rnatish" bo'limlari.
2. `Makefile`, `justfile`, `Taskfile.yml` maqsadlari.
3. `package.json` dagi `scripts` (`dev`, `start`, `build`, `test`, `lint`).
4. `pyproject.toml`: `[project.scripts]`, `[tool.pytest.ini_options]`, `[tool.ruff]`.
5. `docker-compose*.yml` servislari, `Dockerfile` dagi `CMD`, `Procfile`.
6. Kirish nuqtasi: `manage.py`, `main.py`, `app/main.py`, `bot/__main__.py`, `src/index.ts`.
7. `.env.example`. U yo'q bo'lsa, koddagi o'zgaruvchilar: `~/.claude/umumiy/fayllararo.md`, 1-bo'lim.

## 3. Ishga tushirish va sinash

**Har buyruq alohida ruxsat bilan bajariladi.** Begona loyihada o'rnatish skriptlari (npm `postinstall`, `setup.py`, Docker build) ixtiyoriy kodni bajaradi. Ruxsat so'rashdan oldin buyruq nima qilishi bir jumlada aytiladi.

| Qadam | Python (uv) | Python (pip) | Node | Docker |
| --- | --- | --- | --- | --- |
| Bog'liqliklar | `uv sync --locked`: lock fayl eskirgan bo'lsa, uv xato beradi (bu ham topilma) | `python3 -m venv .venv`, keyin `.venv/bin/pip install -r requirements.txt` | `npm ci` | `docker compose build` |
| Muhit | `.env.example` dagi nomlar foydalanuvchiga beriladi. U `cp .env.example .env` qilib, qiymatlarni o'zi yozadi | ← | ← | ← |
| Baza | Lokal yoki konteynerdagi bo'sh baza: `docker compose up -d <db servisi>`. Keyin migratsiya: `alembic upgrade head` yoki `manage.py migrate` | ← | `prisma migrate deploy` yoki loyiha buyrug'i | ← |
| Tekshiruvlar | `~/.claude/umumiy/ish-tartibi.md`, 3-bo'lim jadvali | ← | ← | — |
| Ishga tushirish | Server fonda ishga tushadi, `curl` uni kutadi, keyin jarayon to'xtatiladi: pastdagi buyruq | ← | ← | `docker compose up -d`, keyin `docker compose ps`, oxirida `docker compose down` |

**Ishga tushirish (HTTP server).** `timeout 30 <buyruq>` dan keyin `curl` qo'yilsa, u server to'xtagandan keyin ishlaydi va ishlayotgan loyiha ham ❌ chiqadi. Shuning uchun bitta buyruqda:

```bash
timeout 60 <buyruq> > <vaqtinchalik papka>/server.log 2>&1 &
PID=$!
curl -sS -o /dev/null -w '%{http_code}\n' --retry 15 --retry-delay 2 --retry-connrefused --max-time 5 http://127.0.0.1:<port><yo'l>
kill "$PID"
```

- `<yo'l>`: kodda health marshruti bo'lsa (`/health`, `/healthz`, `/api/health`), o'sha. FastAPI'da `/docs`, aks holda `/`.
- `curl` server tayyor bo'lguncha qayta urinadi, birinchi "Could not connect" xabarlari kutilgan. Natija:
  - `000` (server javob bermadi) yoki 5xx: ❌, `server.log` ning oxirgi qatorlari ko'rsatiladi (maxfiy qiymatlar `***`);
  - 2xx yoki 3xx: ✅;
  - 4xx: ✅ izoh bilan. Server ishlayapti, lekin bu yo'lda javob bermadi: API'da `/` 404, Django'da `ALLOWED_HOSTS` sababli 400 yoki auth talab qilingani uchun 401/403 bo'lishi mumkin. Bu Q-08 emas.
- Jarayon `kill` gacha yetmasa, `timeout 60` uni o'zi tugatadi. Log repo ichiga yozilmaydi.

- **Go:** bog'liqliklar `go mod download`, tekshiruvlar `ish-tartibi.md` ning 3-bo'limi bo'yicha. HTTP servis yuqoridagi buyruq bilan (`<buyruq>` = `go run ./cmd/<nom>`), CLI yoki agent `timeout 30 go run ./cmd/<nom>` bilan.
- **Lock fayl bo'lmasa,** bog'liqliklarni o'rnatishdan oldin aytiladi: versiyalar qotirilmagan, natija muallif kompyuteridagidan farq qilishi mumkin.
- **Bot faqat test token bilan** ishga tushiriladi. Production bot tokeni bilan polling ishga tushirilsa, u serverdagi bot bilan yangilanishlar uchun to'qnashadi.
- **Production bazasi, API kalitlari va tashqi xizmatlarga** ulanilmaydi. `.env.example` da production manzili bo'lsa, bu xavflar ro'yxatiga yoziladi.
- **"Baza" va "Ishga tushirish" dan oldin tasdiq.** Foydalanuvchi `.env` ni mijozdan olingan haqiqiy qiymatlar bilan to'ldirgan bo'lishi mumkin: unda migratsiya production bazaga ulanadi. Claude `.env` ni o'qimaydi, `DATABASE_URL` host'ini foydalanuvchi o'zi tekshiradi. Masalan, `grep '^DATABASE_URL=' .env | sed -nE 's#.*@([^:/?]+).*#\1#p'` faqat host'ni chiqaradi. `-n` va `p` siz moslik topilmagan satr o'zgarmay, parol bilan chiqadi (masalan `postgresql://u:<parol>@/db?host=/var/run/postgresql`). Chiqish bo'sh bo'lsa, host aniqlanmadi (unix socket yoki `@` siz satr): bu "lokal" deb hisoblanmaydi, foydalanuvchi satrni o'zi ko'radi. Keyin AskUserQuestion: "`.env` dagi baza lokal (`localhost`, `127.0.0.1`) yoki compose servisimi?" Variantlar: "Ha, lokal", "Yo'q yoki bilmayman". Tasdiq bo'lmasa, bu ikki qadam ⏭️ (sababi bilan).
- **Natija:** har qadam uchun ✅ ishladi, ❌ xato (xatoning birinchi qatorlari, maxfiy qiymatlar `***`), ⏭️ o'tkazildi (sababi bilan).
- **Oxirida** `python3 ~/.claude/hooks/git-toza.py` ishga tushiriladi (sandbox placeholder'larisiz `git status --short`). Ishchi daraxt o'zgargan bo'lsa (`.venv`, `node_modules` va keshdan tashqari), bu aytiladi: demak, ishga tushirish repo ichiga fayl yozmoqda.

## 4. Xavflar

| ID | Tekshiruv | Qanday | Daraja |
| --- | --- | --- | --- |
| Q-01 | Koddagi maxfiy ma'lumot | `python3 ~/.claude/hooks/maxfiy-tekshir.py --hammasi` | 🔴 |
| Q-02 | `.env` git'da, tarixida yoki `.gitignore` da emas | `~/.claude/umumiy/xavfsizlik.md`, X-01 va X-02 | git'da yoki tarixida 🔴 (X-01), faqat `.gitignore` da emas 🟡 (X-02) |
| Q-03 | `.env.example` yo'q yoki koddagi o'zgaruvchilar unda yo'q | `fayllararo.md`, 1-bo'lim | kod env ishlatadi, lekin `.env.example` yo'q 🔴; koddagi o'zgaruvchi unda yo'q 🟡 |
| Q-04 | Zaif paketlar | `~/.claude/skills/yangilash/buyruqlar.md`, 2-bo'lim. Faqat o'rnatilgan vosita bilan, `--fix` siz | 🔴 yoki 🟡 |
| Q-05 | Eskirgan paketlar va runtime versiyasi | `yangilash/buyruqlar.md`, 1-bo'lim. Runtime'ning qo'llab-quvvatlash muddati rasmiy manbadan tekshiriladi | 🟡 |
| Q-06 | Lock fayl yo'q | `git ls-files` | 🟡 |
| Q-07 | Testlar yo'q yoki ishlamaydi | Test fayllari soni va 3-bo'lim natijasi | 🟡 |
| Q-08 | Ishga tushirish yo'riqnomasi yo'q yoki noto'g'ri | 2- va 3-bo'limlar | 🟡 |
| Q-09 | Migratsiyalar | Modellar bor, migratsiya yo'q. Alembic'da bir nechta head. Migratsiya bazaga qo'llanmadi | 🟡 |
| Q-10 | CI yo'q | `.github/workflows/` | 🟢 |
| Q-11 | Docker | `xavfsizlik.md`, X-22 | `.env` image'ga tushsa 🔴, qolgani 🟡 (X-22) |

Xavfsizlikning chuqur tekshiruvi (`DEBUG`, CORS, auth, IDOR) bu yerda qilinmaydi. Buning uchun `/xavfsizlik` taklif qilinadi.
