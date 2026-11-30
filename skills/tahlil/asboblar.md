# Asboblar bilan tekshirish

`/tahlil` ning 3-qadami. Umumiy tartib: `~/.claude/umumiy/ish-tartibi.md`, 3-bo'lim (tekshirish rejimi). Bu fayl unga qo'shimcha.

## 1. Qoidalar

- Faqat loyihada o'rnatilgan vosita ishlatiladi: `.venv/bin/`, `node_modules/.bin/`, `vendor/bin/` va tizimdagi `go`, `php` (`php -l`), `npm` (faqat `npm audit`), `composer` (faqat `composer audit`), `govulncheck`. Tizim vositalari faqat paket yuklamaydigan tekshirish buyruqlari bilan (`ish-tartibi.md`, 3-bo'lim). `npx`, `uvx`, `uv run`, `pip install`, `npm install` va `composer install` taqiqlangan.
- Hech narsa o'zgartirilmaydi: `--fix`, `--write`, `--install-types`, `--check` siz `ruff format`, `go mod tidy` va `go get` taqiqlangan.
- Oldin va keyin `python3 ~/.claude/hooks/git-toza.py` ishga tushiriladi (sandbox placeholder'larisiz `git status --short`). Ignore qilingan kesh papkalaridan (`.mypy_cache`, `.ruff_cache`) boshqa o'zgarish bo'lsa, bu asboblar jadvalida va rejada aytiladi.
- `web-app` turida va monorepo'da har qism o'z papkasida tekshiriladi (`ish-tartibi.md`, 3-bo'lim).
- Chiqishdagi maxfiy qiymatlar (ulanish satri, token) `***` bilan yashiriladi.
- Xatolar fayllar bo'yicha ajratiladi va tegishli qism topshirig'iga beriladi. Import va tur xatolari `~/.claude/umumiy/fayllararo.md`, 9-bo'limda ❌ ulanish ham bo'ladi.

## 2. Qaysi vosita: loyiha config'i bo'yicha

| Vazifa | Config | Vosita |
| --- | --- | --- |
| Python lint | `[tool.ruff]`, `ruff.toml`, `.ruff.toml` | ruff |
| Python lint | `.flake8`, `setup.cfg` yoki `tox.ini` dagi `[flake8]` | flake8 |
| Python turlar | `[tool.mypy]`, `mypy.ini`, `.mypy.ini`, `setup.cfg` dagi `[mypy]` | mypy |
| Python turlar | `pyrightconfig.json`, `[tool.pyright]` | pyright |

- Ikkala config bo'lsa, ikkala vosita ham ishga tushiriladi.
- Config yo'q, lekin vosita o'rnatilgan bo'lsa: ruff va mypy birinchi. Natijaga `(config yo'q)` qo'shiladi.
- `.venv/bin/pyright` (PyPI o'rami) birinchi ishga tushishda Node'ni internetdan yuklaydi. U faqat `~/.cache/pyright-python/` bo'lsa ishga tushiriladi, aks holda natija `⏭️ yuklab olishi mumkin`.

## 3. Buyruqlar

| Asbob | Buyruq | Qachon |
| --- | --- | --- |
| tsc | `node_modules/.bin/tsc --noEmit -p <tsconfig>` | `tsconfig.json` bo'lsa. Unda `references` va `"files": []` bo'lsa (Vite andozasi), har bir havola qilingan `tsconfig.*.json` alohida `-p` bilan |
| eslint | `node_modules/.bin/eslint .` | eslint config bo'lsa |
| ruff | `.venv/bin/ruff check .` | 2-bo'lim |
| flake8 | `.venv/bin/flake8` | 2-bo'lim |
| mypy | `.venv/bin/mypy .`. Config'da `files` bo'lsa, argumentsiz | 2-bo'lim |
| pyright | `node_modules/.bin/pyright` yoki `.venv/bin/pyright` | 2-bo'lim |
| Django | `.venv/bin/python manage.py check` | `manage.py` bo'lsa |
| go vet | `GOPROXY=off GOFLAGS=-mod=readonly go vet ./...` | `go.mod` bo'lsa |
| go build | `GOPROXY=off GOFLAGS=-mod=readonly go build -o "$(mktemp -d)/" ./...` | `go.mod` bo'lsa. Binarlar repo'dan tashqaridagi vaqtinchalik papkaga yoziladi |
| pytest | `.venv/bin/pytest -q -p no:cacheprovider` | faqat ruxsat bilan, 4-bo'lim |
| alembic | `.venv/bin/alembic check` | faqat ruxsat bilan, 4-bo'lim |

Qolganlari (`ruff format --check`, `prettier --check`, `php -l`, `npm audit`, `pip-audit`, `govulncheck`): `ish-tartibi.md`, 3-bo'lim.

## 4. Ruxsat bilan: pytest va `alembic check`

Ular bazaga (ulanish satri `.env` dan olinadi) yoki tashqi xizmatlarga (SMS, to'lov, Telegram) ulanishi mumkin. `alembic check` bazada `alembic_version` jadvali bo'lmasa, uni yaratadi. Ular `/tahlil` ning "faqat o'qiydi" qoidasidan yagona istisno: plan mode'da ham, lekin faqat quyidagi shartlar bilan.

1. **Avval o'qib, ko'rsat** (qiymatlarsiz, faqat nomlar):
   - pytest: `conftest.py`, `pytest.ini` yoki `[tool.pytest.ini_options]` dagi baza sozlamasi: qaysi env o'zgaruvchi nomi (`DATABASE_URL`, `TEST_DATABASE_URL`), test bazasi alohidami (`test_` prefiksi, `sqlite://`, testcontainers), tashqi chaqiruvlar mock qilinganmi (`respx`, `responses`, `httpx_mock`, `monkeypatch`);
   - alembic: `alembic/env.py` va `alembic.ini` da `sqlalchemy.url` qaysi env o'zgaruvchidan olinadi;
   - boshqa stek (`npm test`, vitest, jest, phpunit, `go test`, `/topshir` uchun): `~/.claude/umumiy/testlar.md`, 6-bo'limdagi fayllar. Quyidagi 2–6-bandlar ularga ham qo'llanadi.
2. **Test bazasi ajratilmagan bo'lsa** (testlar asosiy `DATABASE_URL` ni to'g'ridan-to'g'ri ishlatadi, `TEST_DATABASE_URL`, `test_` prefiksi, `sqlite://` yoki testcontainers yo'q), pytest taklif qilinmaydi: natija `⚠️ test bazasi ajratilmagan` va 🟡 topilma (turi `test`). Sababi: `.env` dev yoki production bazaga qarasa, fixture'dagi `drop_all` yoki `TRUNCATE` ma'lumotni o'chiradi.
3. **AskUserQuestion** bilan har biri uchun alohida so'ra, savolda env o'zgaruvchi nomi bilan: "`<ENV nomi>` lokal test bazasiga qaraydimi?" (alembic uchun: "lokal yoki dev bazaga, u yerda `alembic_version` yaratilishi mumkin"). Variantlar: "Ha, lokal test bazasi, ishga tushir" yoki "Yo'q yoki bilmayman, o'tkazib yubor". `.env` o'qilmaydi, javobni foydalanuvchi beradi. Plan mode'da ham faqat "Ha" javobidan keyin ishga tushiriladi.
4. **Ruxsat bo'lsa:** 3-bo'limdagi buyruq, 10 daqiqa timeout bilan. Keyin `python3 ~/.claude/hooks/git-toza.py`. Yiqilgan testlar `test` turidagi 🟡 topilma bo'ladi. Sababi production kodida bo'lsa, turi `xato`. `alembic check` topgan farq: `fayllararo.md`, 3-bo'lim.
5. **Ruxsat bo'lmasa:** natija `🚫 ruxsat berilmadi`. Migratsiyalar faqat statik solishtiriladi, testlar bor-yo'qligi va qaysi mantiqni qamrab olishi bo'yicha baholanadi.
6. Ruxsat faqat shu ishga tushirish uchun amal qiladi. Keyingi `/tahlil` da qayta so'raladi.

## 5. Natija belgilari

| Belgi | Ma'nosi |
| --- | --- |
| `✅ 0 xato` | ishladi, xato yo'q |
| `❌ N xato` | ishladi, N ta xato yoki yiqilgan test |
| `⏭️ o'rnatilmagan` | vosita yo'q |
| `⏭️ config yo'q` | loyiha bu vositani ishlatmaydi, masalan ruff bor, flake8 config'i yo'q |
| `⏭️ yuklab olishi mumkin` | pyright PyPI o'rami, keshi yo'q |
| `⚠️ ishlamadi: <sabab>` | vosita xato bilan to'xtadi: config xatosi, import xatosi, timeout |
| `🚫 ruxsat berilmadi` | pytest yoki `alembic check` uchun ruxsat yo'q |
| `⚠️ test bazasi ajratilmagan` | pytest asosiy bazaga ulanadi, shuning uchun taklif qilinmadi (4-bo'lim) |

Natijalar `AUDIT.md` dagi "Qamrov hisoboti" ning "Asboblar" jadvaliga yoziladi ([audit-formati.md](audit-formati.md)).
