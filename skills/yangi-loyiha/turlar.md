# Loyiha turlari, andozalar va formatter'lar

`/yangi-loyiha` shu jadvallarga tayanadi. Yangi tur qo'shilsa, shu faylning 1, 4 va 5-bo'limlari yangilanadi (README, 3.2).

## 1. Turlar

Tayyor loyihada tur manifest fayllardan taxmin qilinadi va tavsiya etilgan variant sifatida birinchi qo'yiladi.

| Tur | Stek | Shablon |
| --- | --- | --- |
| `sayt` | HTML/CSS/JS, PHP | `sayt.md` |
| `tg-bot` | Python, aiogram | `tg-bot.md` |
| `web-app` | FastAPI, React, PostgreSQL | `web-app.md` |
| `node` | Node.js | `node.md` |
| `go` | Go servis yoki agent (`go.mod`) | `go.md` |
| `monorepo` | bir nechta qism bitta repo'da: backend, bot, webapp, agent | har qismga o'z shabloni (`monorepo-skelet.md`, 1-bo'lim) |

- `sayt` turi uchun PHP ishlatiladimi, alohida so'raladi.
- Django shablonlari (`web-app-django.md`, `django-sayt.md`, `django-api.md`) bu ro'yxatda yo'q: skelet `web-app` turida yaratiladi, keyin `/yangi-sayt` uni o'tkazadi.

## 2. Loyihaning o'z formatter config'lari

Loyihada vositaning o'z config'i bo'lsa, shu vosita uchun bizning andoza **hech qachon** qo'shilmaydi: loyiha o'z sozlamasini allaqachon tanlagan.

| Vosita | O'z config'i |
| --- | --- |
| prettier | `.prettierrc*`, `prettier.config.*`, `package.json` dagi `"prettier"` |
| eslint | `eslint.config.*`, `.eslintrc*`, `package.json` dagi `"eslintConfig"` |
| ruff | `ruff.toml`, `.ruff.toml`, `pyproject.toml` dagi `[tool.ruff]` |
| php-cs-fixer | `.php-cs-fixer.php`, `.php-cs-fixer.dist.php` |

## 3. Andozalar va o'rinbosarlar

| Fayl | Andoza |
| --- | --- |
| `CLAUDE.md` | `fayllar/CLAUDE.andoza.md` |
| `README.md` | `fayllar/README.andoza.md` |
| `.gitignore` | `fayllar/gitignore/<tur>.gitignore` |
| `.env.example` | `fayllar/env-example/<tur>.env.example` |
| `docs/<nom>.md` | `fayllar/docs/<nom>.md` |

| O'rinbosar | Qiymati |
| --- | --- |
| `{{NOM}}` | loyiha nomi |
| `{{TAVSIF}}` | tavsif |
| `{{TUR}}` | 1-bo'limdagi tur |
| `{{TUR_NOMI}}` | shablon sarlavhasidagi nom, masalan "Telegram bot (Python, aiogram)" |
| `{{SANA}}` | bugungi sana, `YYYY-MM-DD` |
| `{{ORNATISH}}`, `{{ISHGA_TUSHIRISH}}`, `{{TEKSHIRUV}}` | `~/.claude/shablonlar/<tur>.md` ning "Buyruqlar" bo'limidan olingan qisqa buyruqlar |
| `{{DEPLOY}}` | `~/.claude/shablonlar/<tur>.md` ning "Deploy" bo'limidan olingan qisqa qadamlar. PHP ishlatilmaydigan `sayt` da PHP'ga oid qatorlar kirmaydi |

## 4. Formatter config'lari

Ular `fayllar/formatter/` dan o'zgarishsiz nusxalanadi, ularda o'rinbosar yo'q. Config bor bo'lsa, `post-format` hook loyihani formatlashga "tanlagan" deb hisoblaydi.

| Tur | Loyihadagi fayl | Andoza |
| --- | --- | --- |
| `sayt` | `.prettierrc` | `formatter/prettierrc.json` |
| `sayt` | `eslint.config.mjs` | `formatter/eslint-sayt.config.mjs` |
| `sayt` (PHP bo'lsa) | `.php-cs-fixer.php` | `formatter/php-cs-fixer.php` |
| `tg-bot` | `ruff.toml` | `formatter/tg-bot.ruff.toml` |
| `web-app` | `ruff.toml` | `formatter/web-app.ruff.toml` |
| `web-app` | `.prettierrc` | `formatter/prettierrc.json` |
| `web-app` | `frontend/eslint.config.mjs` | `formatter/eslint-web-app.config.mjs` |
| `node` | `.prettierrc` | `formatter/prettierrc.json` |
| `node` | `eslint.config.mjs` | `formatter/eslint-node.config.mjs` |

`go` turida config nusxalanmaydi: `gofmt` standart, `.golangci.yml` ni `/go-servis` rasmiy hujjat bo'yicha yozadi.

## 5. Dev vositalarni o'rnatish

Buyruqlar foydalanuvchiga ko'rsatiladi, skill ularni o'zi bajarmaydi.

| Tur | Buyruqlar |
| --- | --- |
| `sayt` | `npm init -y`, `npm i -D prettier eslint @eslint/js globals`. PHP bo'lsa: `composer require --dev friendsofphp/php-cs-fixer` |
| `tg-bot` | `uv init --bare`, `uv add --dev ruff pytest pytest-asyncio` |
| `web-app` | backend: `cd backend && uv init --bare && uv add --dev ruff pytest pytest-asyncio httpx`. Frontend (`frontend/` ichida): `npm i -D prettier eslint @eslint/js globals typescript-eslint` |
| `node` | `npm init -y`, `npm pkg set type=module` (shablon ES modules talab qiladi, `npm init` esa `type` yozmaydi yoki `commonjs` yozadi), `npm i -D prettier eslint @eslint/js globals typescript-eslint typescript` |
| `go` | `go mod init <modul yo'li>`. golangci-lint rasmiy usul bilan (https://golangci-lint.run/), ixtiyoriy `govulncheck` |

Mavjud `package.json` yoki `pyproject.toml` bo'lsa, `npm init` va `uv init` qatorlari kerak emas.

**Faqat `web-app` uchun (hisobotda aytiladi):** frontend'ni Vite bilan yaratsangiz, u o'zining `eslint.config.js` faylini qo'shishi mumkin. Bunday holda ikki config'dan bittasini qoldiring.
