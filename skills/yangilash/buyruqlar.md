# Paket menejerlari: buyruqlar

Manbalar:
- uv: https://docs.astral.sh/uv/concepts/projects/sync/, https://docs.astral.sh/uv/reference/cli/
- npm: https://docs.npmjs.com/cli/v10/commands/npm-outdated, `npm-update`, `npm-install`
- pip-audit: https://github.com/pypa/pip-audit
- Composer: https://getcomposer.org/doc/03-cli.md
- Go: https://go.dev/doc/modules/managing-dependencies, https://go.dev/ref/mod, govulncheck: https://go.dev/doc/tutorial/govulncheck

"Tekshirilmagan" deb belgilangan buyruq ishlatishdan oldin rasmiy sahifadan tekshiriladi.

## 1. Eskirgan paketlar

| Menejer | Buyruq | Izoh |
| --- | --- | --- |
| uv | `uv tree --outdated --frozen --depth 1` | To'g'ridan-to'g'ri bog'liqliklar va oxirgi versiyasi. `--frozen` siz `uv tree` avval loyihani lock qiladi va `uv.lock` ni o'zgartirishi mumkin |
| pip (`requirements.txt`) | `.venv/bin/pip list --outdated` | |
| npm | `npm outdated` | `Wanted`: `package.json` diapazonidagi eng yuqori versiya, `Latest`: registry'dagi `latest` tegi |
| Composer | `composer outdated --direct` | Tekshirilmagan |
| Go | `go list -m -u -f '{{if and (not .Indirect) .Update}}{{.Path}} {{.Version}} -> {{.Update.Version}}{{end}}' all` | To'g'ridan-to'g'ri modullar va yangi versiyasi. Modul proxy'ga so'rov yuboradi, `go.mod` o'zgarmaydi. Tekshirilmagan |

## 2. Zaifliklar

| Menejer | Buyruq | Izoh |
| --- | --- | --- |
| Python | uv: `uv export --frozen --format requirements.txt --no-emit-project --no-hashes -o <scratchpad>/req.txt`, keyin `.venv/bin/pip-audit -r <scratchpad>/req.txt --no-deps --disable-pip`. `requirements.txt`: `.venv/bin/pip-audit -r requirements.txt` | Chiqish kodi 0: zaiflik yo'q, 1: zaiflik bor. `pip-audit --locked` faqat `pyproject.toml` va `pylock.*.toml` ni o'qiydi, `uv.lock` ni emas. `-r` amalda `pip install -r` ga teng: `--no-deps --disable-pip` aniq versiyali ro'yxatni pip'siz tekshiradi. Vosita faqat `.venv/bin/` dan. `--fix` ishlatilmaydi: paketlar bittadan yangilanadi |
| npm | `npm audit --omit=dev` | `npm audit fix --force` ishlatilmaydi |
| Composer | `composer audit` | |
| Go | `govulncheck ./...` | Faqat kod chaqiradigan zaif funksiyalarni ko'rsatadi. Chiqish kodlari rasmiy hujjatdan tekshiriladi |

## 3. Bitta paketni yangilash

**uv:**
- Diapazon ichida: `uv lock --upgrade-package <paket>`, keyin `uv sync`. Boshqa paketlarning qotirilgan versiyalari o'zgarmaydi.
- Aniq versiya: `uv lock --upgrade-package <paket>==<versiya>`. Bu ham `pyproject.toml` dagi chegara ichida ishlaydi.
- Diapazondan tashqari (major): avval `pyproject.toml` dagi chegara o'zgartiriladi, so'ng lock yangilanadi. Masalan, `uv add "<paket>>=<versiya>"`, bu tekshirilmagan.
- Hujjatga ko'ra, yangi versiya chiqqani lock'ni eskirgan qilmaydi. Yangilash doim aniq buyruq bilan bo'ladi.

**pip:**
- `requirements.txt` dagi versiya o'zgartiriladi, keyin `.venv/bin/pip install -r requirements.txt`.
- `pip freeze` natijasi butun faylning ustidan yozilmaydi.

**npm:**
- Diapazon ichida: `npm update <paket>`. Hujjatga ko'ra, u `package.json` dagi diapazonni o'zgartirmaydi; o'zgartirish uchun `--save`.
- Aniq versiya: `npm install <paket>@<versiya>`. `package-lock.json` ham yangilanadi. Loyiha aniq versiyalarni ishlatsa, `--save-exact`.

**Composer:** `composer update <vendor/paket>`. Kerak bo'lsa `--with-dependencies`. Tekshirilmagan.

**Go:**
- Bitta modul: `go get <modul>@<versiya>`, keyin `go mod tidy`. `go.mod` va `go.sum` birga commit qilinadi.
- `go get -u ./...` ishlatilmaydi: u barcha bog'liqliklarni bir vaqtda ko'taradi.
- Major versiya (v2+) import yo'lini o'zgartiradi (`<modul>/v2`): bu kod o'zgarishi, alohida commit va ruxsat bilan.

## 4. Lock izchilligi

| Menejer | Buyruq |
| --- | --- |
| uv | `uv lock --check`: lock `pyproject.toml` bilan mosmi |
| npm | `npm ls`: daraxtda muammo yo'qmi |
| Composer | `composer validate` |
| Go | `go mod verify`: keshdagi modullar `go.sum` ga mos. `go mod tidy` dan keyin `git diff --exit-code go.mod go.sum` bo'sh bo'lishi kerak |

Serverda lock bo'yicha o'rnatiladi: `uv sync --frozen` yoki `--locked`, `npm ci`. Ishlatiladigan buyruq `docs/DEPLOY.md` da yoziladi.

## 5. Qoidalar

- Bir commit'da bitta paket. Tranzitiv paketlar ham yangilangan bo'lsa, ular commit xabarining tanasida aytiladi.
- `npm audit fix --force`, `pip-audit --fix` va lock'ni o'chirib qayta yaratish ishlatilmaydi.
- Yangi paket qo'shilmaydi. Yangilash uchun yangi paket kerak bo'lsa, `CLAUDE.md` qoidasi bo'yicha ruxsat so'raladi.
