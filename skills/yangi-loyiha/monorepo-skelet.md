# Monorepo skeleti

`/yangi-loyiha monorepo` shu fayl bo'yicha ishlaydi. Qoidalar: `~/.claude/umumiy/monorepo.md`.

## 1. Savollar

**Qismlar** bitta AskUserQuestion chaqiruvida ikki savol bilan so'raladi (bir savolda 2–4 variant): 1) "Backend": FastAPI, Django API yoki "Backend yo'q"; 2) "Qolgan qismlar" (multiSelect): bot, webapp, agent. Jadval:

| Qism | Standart papka | Shablon | Andoza turi | Shablon izohi (`{{SHABLON_IZOH}}`) |
| --- | --- | --- | --- | --- |
| backend (FastAPI) | `backend/` | `web-app.md` | `web-app` | Shablonning backend bo'limlari shu qismga tegishli, frontend bo'limlari emas |
| backend (Django API) | `backend/` | `django-api.md` | `web-app` | Shablon to'liq shu qismga tegishli |
| bot (aiogram) | `bot/` | `tg-bot.md` | `tg-bot` | Shablon to'liq shu qismga tegishli. Baza sxemasi egasi boshqa qism bo'lsa, migratsiyalar bu yerda yozilmaydi |
| webapp (React, Mini App) | `webapp/` | `web-app.md` | `web-app` | Shablonning frontend bo'limlari shu qismga tegishli; shablondagi `frontend/` bu loyihada `webapp/` |
| agent (Go) | `agent/` | `go.md` | `go` | Shablon to'liq shu qismga tegishli |

- **Andoza turi** 2-bo'limdagi `<tur>`: root `.gitignore` va `.env.example` shu turning andozalaridan yig'iladi. Django API uchun alohida andoza yo'q, `web-app` andozasi olinadi va Django'ga moslanadi (`~/.claude/skills/yangi-sayt/django.md`, `django-api` varianti):
  - `.env.example` da backend bo'limi o'rniga 2-bo'limidagi Django o'zgaruvchilari;
  - `.gitignore` ga 3-bo'limidagi Django qatorlari.
- **Papka nomlari:** standartlar ko'rsatiladi, foydalanuvchi tasdiqlaydi yoki o'zgartiradi.
- **Baza sxemasining egasi:** qaysi qism (odatda backend).
- **Umumiy kod (`shared/`)** skeletda yaratilmaydi: u birinchi kerak bo'lganda, ruxsat bilan qo'shiladi.

## 2. Yaratiladigan fayllar

**Root'da:**

| Fayl | Qanday |
| --- | --- |
| `CLAUDE.md` | `fayllar/CLAUDE.monorepo.andoza.md` |
| `README.md` | `fayllar/README.andoza.md`. `{{ORNATISH}}`, `{{ISHGA_TUSHIRISH}}`, `{{TEKSHIRUV}}`, `{{DEPLOY}}` har qism uchun alohida kichik sarlavha bilan |
| `.gitignore` | Tanlangan qismlar turlarining `fayllar/gitignore/<tur>.gitignore` fayllari ketma-ket, keyin: 1) ildiz qatorlari (`/dist/`, `/build/`, `/media/`, `/logs/`, `/backups/`, `/coverage/`) root'da o'z holicha qoladi (`~/.claude/umumiy/git.md`, 8-bo'lim namunalari); 2) har qism uchun ular qism papkasiga nisbatan ham yoziladi: `/coverage/` → `/webapp/coverage/`, `/media/` → `/backend/media/`; 3) `web-app` andozasidagi `/frontend/...` va `/backend/...` qatorlari olinmaydi, chunki ular web-app loyihasining o'z papkalari, monorepo'da 2-band ularning o'rnini bosadi; 4) takror qatorlar oxirida olib tashlanadi, birinchisi qoladi: `grep -v -e '^#' -e '^$' .gitignore \| sort \| uniq -d` bo'sh chiqishi kerak. Tekshiruv: `git check-ignore -q --no-index` bilan git.md 8-bo'lim namunalari va har qism uchun `<papka>/dist/x` |
| `.env.example` | Tanlangan qismlarning `fayllar/env-example/<tur>.env.example` fayllari, har biri `# --- <qism> ---` sarlavhasi ostida. Takror o'zgaruvchi qiymat formati bir xil bo'lsagina bir marta yoziladi. Format har xil bo'lsa (Django `postgres://...`, aiogram bot `postgresql+asyncpg://...`), qism prefiksi bilan alohida: `BOT_DATABASE_URL`, va qism config'i shu nomni o'qiydi |
| `docs/` dagi 4 fayl | `turlar.md`, 3-bo'lim. `{{TUR_NOMI}}` = "monorepo: <qismlar>". `~/.claude/shablonlar/{{TUR}}.md` yo'li bor qatorlar (`ARXITEKTURA.md`, `QARORLAR.md`) "har qismning shabloni: `<papka>/CLAUDE.md` dagi import" deb yoziladi: qismlar ro'yxati yo'lga qo'yilsa, mavjud bo'lmagan fayl hosil bo'ladi |
| `docs/PROJECT_MAP.md` | `~/.claude/umumiy/project-map.md`, "Monorepo" bo'limidagi indeks: profil va "Qismlar" jadvali. Buyruqlar shablonlardan olinadi va `~/.claude/umumiy/monorepo.md`, 3-bo'limdagi ko'rinishga keltiriladi: `uv run ruff check .` → `.venv/bin/ruff check .`, `npx --no eslint src` → `node_modules/.bin/eslint src`, Go'da `GOPROXY=off go ...`. `uv run`, `uvx` va `npx` jadvalga yozilmaydi. Qolgan bo'limlar "aniqlanmadi" |

**Har qism papkasida:**

| Fayl | Qanday |
| --- | --- |
| `<papka>/CLAUDE.md` | `fayllar/CLAUDE.qism.andoza.md` |
| Formatter config | Pastdagi jadval bo'yicha (andozalar: `turlar.md`, 4-bo'lim). Qismga jadvaldagidan boshqa config qo'yilmaydi |

| Qism | Qism papkasidagi config | Andoza |
| --- | --- | --- |
| backend (FastAPI yoki Django API) | `ruff.toml` | `formatter/web-app.ruff.toml` |
| bot | `ruff.toml` | `formatter/tg-bot.ruff.toml` |
| webapp | `.prettierrc`, `eslint.config.mjs` | `formatter/prettierrc.json`, `formatter/eslint-web-app.config.mjs` |
| agent | yo'q (`gofmt` standart) | — |

- Kod papkalari va bog'liqliklar yaratilmaydi: qism papkasida faqat `CLAUDE.md` va formatter config turadi.
- Git pre-commit hook root'da bitta (`SKILL.md`, 6-qadam).

## 3. Qo'shimcha o'rinbosarlar

| O'rinbosar | Qiymati |
| --- | --- |
| `{{QISMLAR}}` | masalan: "`backend/` (FastAPI), `bot/` (aiogram), `webapp/` (React), `agent/` (Go)" |
| `{{SXEMA_EGASI}}` | qism nomi va migratsiyalar papkasi |
| `{{QISM}}`, `{{PAPKA}}` | qism nomi va papkasi |
| `{{TUR}}` (qism andozasida) | qism shabloni: `web-app`, `django-api`, `tg-bot`, `go` |
| `{{SHABLON_IZOH}}` | 1-bo'lim jadvalidagi izoh |
| `{{LINT}}`, `{{TEST}}`, `{{BUILD}}` | shablonning "Buyruqlar" bo'limidan, qism papkasi ichida bajariladigan ko'rinishda. Yo'q bo'lsa `—` |

## 4. Keyingi qadamlar (hisobotda)

1. Claude Code'ni root'da qayta oching. Qism `CLAUDE.md` faylidagi shablon importi shu papkadagi fayl birinchi ochilganda tasdiqlanadi.
2. Har qism uchun dev vositalar: `turlar.md`, 5-bo'lim, qism papkasi ichida.
3. Qurish: backend va webapp uchun `/yangi-sayt`, bot uchun `/yangi-bot`, agent uchun `/go-servis`. Ular qism papkasidagi `CLAUDE.md` bo'yicha ishlaydi (`~/.claude/umumiy/monorepo.md`, 2-bo'lim).
4. CI: `/ci` (monorepo andozasi, faqat o'zgargan qismlar).
