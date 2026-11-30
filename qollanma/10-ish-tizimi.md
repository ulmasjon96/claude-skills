# Claude Code: shaxsiy ish tizimi

> **Manba:** Claude Code rasmiy hujjatlari: [memory](https://code.claude.com/docs/en/memory), [permissions](https://code.claude.com/docs/en/permissions), [skills](https://code.claude.com/docs/en/skills), [hooks](https://code.claude.com/docs/en/hooks) va [settings](https://code.claude.com/docs/en/settings), subagent fayllari formati uchun esa https://code.claude.com/docs/en/sub-agents sahifasi (2026-yil 5-oktabr holatiga ko'ra).
> Bu faylda ish tizimidan **foydalanish** tavsiflangan: qaysi qoida, skill va hook nima qiladi, yangi va tayyor loyihada qadam-baqadam qanday ishlash kerak. Tizim fayllari `~/projects/claude-skills/` git repo'sida turadi va `~/.claude` ga symlink orqali ulangan. O'rnatish, o'zgartirish va tiklash tartibi [`README.md`](../README.md) da. Tizim quyidagi loyihalar uchun mo'ljallangan: sayt va landing page (HTML/CSS/JS, PHP), Telegram bot (Python, aiogram), web ilova (FastAPI yoki Django + React + PostgreSQL), Node.js va Go servis yoki agent. Ular monorepo bo'lib birlashishi mumkin. Loyiha multi-tenant (SaaS) yoki multibot bo'lsa, bu loyiha profilida yoziladi va qo'shimcha qoidalar majburiy bo'ladi.

---

## Mundarija

0. [Tizim qanday ishlaydi](#0-tizim-qanday-ishlaydi)
1. [Fayllar xaritasi](#1-fayllar-xaritasi)
2. [Umumiy qoidalar: `~/.claude/CLAUDE.md`](#2-umumiy-qoidalar-claudeclaudemd)
3. [Loyiha shablonlari](#3-loyiha-shablonlari)
4. [Skill'lar](#4-skilllar)
5. [Subagent: `tekshiruvchi`](#5-subagent-tekshiruvchi)
6. [Himoya va formatlash: hook'lar va ruxsat qoidalari](#6-himoya-va-formatlash-hooklar-va-ruxsat-qoidalari)
7. [Kerakli dasturlar](#7-kerakli-dasturlar)
8. [Yangi loyihada ishlash](#8-yangi-loyihada-ishlash)
9. [Tayyor loyihada ishlash](#9-tayyor-loyihada-ishlash)
10. [Kundalik vazifa sikli](#10-kundalik-vazifa-sikli)
11. [Tizimni o'zgartirish](#11-tizimni-ozgartirish)
12. [Muammolarni hal qilish](#12-muammolarni-hal-qilish)

---

## 0. Tizim qanday ishlaydi

Tizim to'rt qatlamdan iborat va har bir qatlamning kuchi har xil. `CLAUDE.md` faqat maslahat beradi, hook esa amalni har safar majburan to'xtatadi ([Claude Code: memory](https://code.claude.com/docs/en/memory), [Claude Code: hooks](https://code.claude.com/docs/en/hooks)).

| Qatlam       | Fayllar                                 | Qanday ishlaydi                                 | Kafolat                                              |
| ------------ | --------------------------------------- | ----------------------------------------------- | ---------------------------------------------------- |
| Qoidalar     | `~/.claude/CLAUDE.md` + loyiha shabloni | Har sessiya boshida kontekstga yuklanadi        | Maslahat: Claude ularga amal qilishga harakat qiladi |
| Jarayonlar   | skill'lar (4-bo'lim)                    | Siz `/nom` yozganingizda ishga tushadi          | Qadamlar skill matnida yozilgan                      |
| Tekshiruvchi | `tekshiruvchi` subagent'i               | `/tahlil` uni chaqiradi                         | Faqat o'qiydi: fayl o'zgartiradigan tool'i yo'q      |
| Himoya       | hook'lar + `permissions.deny`           | Claude Code har bir tool chaqiruvida tekshiradi | Majburiy: Claude qaroridan qat'i nazar               |

```text
Siz ── /yangi-loyiha ──► loyiha CLAUDE.md ──(@import)──► ~/.claude/shablonlar/<tur>.md
                          ▲
       ~/.claude/CLAUDE.md (umumiy qoidalar, har sessiyada yuklanadi)

Siz ── /tahlil (plan mode) ──► tekshiruvchi × N (parallel) ──► docs/AUDIT.md
Siz ── /tuzat A-001 ...    ──► fix/audit-<sana> branch: har bir guruh = test + tuzatish + commit
Siz ── /yakunla            ──► lint + test ──► docs/ yangilanadi ──► commit (ruxsatingiz bilan)
Siz ── /topshir            ──► topshirishdan oldingi tekshiruv ──► ruxsat bilan TOPSHIRISH, ADMIN, BACKUP + Kwork xabari
Siz ── /yangi-bot, /yangi-sayt     ──► talablar (bitta xabar) ──► reja ──► funksiyalar: test + commit ──► docs/PROJECT_MAP.md
Siz ── /mavjud-bot, /mavjud-sayt  ──► PROJECT_MAP ──► OLDIN testlar ──► o'zgarish (kontrakt saqlanadi) ──► KEYIN testlar
Siz ── /xato <tavsif>             ──► yiqiladigan test ──► asl sabab ──► minimal tuzatish ──► regression test
Siz ── /xavfsizlik ──► /deploy (faqat fayllar va buyruqlar) ──► /topshir
Siz ── /tenant-tekshir ──► kirish nuqtalari jadvali + RLS ──► A/B testlar (yiqilgani xfail T-ID) ──► docs/TENANT.md ──► /xato T-00N

Buyurtma:   mijoz xabari ── /tz ──► docs/TZ.md + TZ.ru.md ── /baho ──► Kwork taklifi (+ docs/BAHO.md, .gitignore da)
Qabul:      begona loyiha ── /qabul ──► PROJECT_MAP + QABUL.md + mijozga holat xabari ── /tahlil (plan mode) ──► /tuzat
Ish:        /ci ──► .github/workflows/ci.yml (push va rulesets sizda)   /ish-vaqti ──► git sessiyalari ──► BAHO bilan solishtirish
            /git-yordam ──► tashxis ──► zaxira branch ──► ruxsat ──► amal (force push buyrug'i faqat sizga)
Qurish+:    /demo-data ──► lokal bazaga seed, dublikatsiz     /ui ──► tokenlar ──► 360/1440, holatlar, a11y ──► sahifama-sahifa commit
            /go-servis ──► modul + whitelist amallar + imzo ──► gofmt, vet, lint, test -race ──► amd64/arm64 binar + SHA256SUMS + systemd unit
Integratsiya: /tolov, /ai-qosh, /admin-panel, /cron, /sms, /rassilka, /hujjat-yarat, /xarita, /fayl-yuklash, /realtime, /analitika
              ──► rasmiy hujjat (WebFetch) ──► reja ──► kod + testlar ──► .env.example (faqat nomlar)
Sifat:      /test-yoz ──► faqat testlar        /refaktor ──► OLDIN testlar ──► kichik qadamlar ──► KEYIN jadvali
            /tezlik ──► o'lchov ──► tuzatish ──► o'lchov    /yangilash ──► changelog ──► bittadan: test + commit
            /tezlik (o'lchov keshni ko'rsatsa) ──► /kesh ──► qayta o'lchov ──► OLDIN/KEYIN
Production: /monitoring ──► health, Sentry, Telegram, backup kuzatuvi ──► docs/MONITORING.md
            /backup ──► pg_dump + media ──► age (ochiq kalit) ──► rclone (tashqi joy) ──► muddat ──► lokal tiklash sinovi
            /reliz ──► semver + CHANGELOG ──► build + SHA256SUMS ──► imzo (siz) ──► tekshiruv ──► tag, push, Release (siz)
            prod yiqildi ── /hodisa ──► diagnostika (siz bajarasiz) ──► rollback ──► mijozga xabar ──► docs/HODISALAR.md
            /log <log> ──► xato guruhlari ──► fayl:qator ──► /xato
Sessiya:    /davom (boshida) ··· /yakunla (oxirida) ──► /mijoz-hisobot ──► /topshir ──► /portfolio
Profil:     loyiha CLAUDE.md: Multi-tenant: ha | Bot: multibot | Tuzilma: monorepo ──► umumiy/multi-tenant.md, multibot.md, monorepo.md barcha skill'larda majburiy
Tizim:      /skill-yangi ──► andoza ──► tekshir.py ──► CLAUDE.md + 10-ish-tizimi.md ──► ornatish.sh ──► /reload-skills
Dars:       /dars ──► ~/darslar/<sinf>-sinf/<mavzu>.md + <mavzu>-javoblar.md (git'siz)

Claude'ning tool chaqiruvlari:
  bajarilishidan oldin (Edit, Write, NotebookEdit, Bash, Read, Grep) ─► permissions.deny (.env, maxfiy fayllarni o'qish) ─► pre-himoya.py (.env, maxfiy fayllarni o'qish, rm -rf, main) ─► blok yoki ruxsat
  bajarilgandan keyin (Edit, Write) ─► post-format.py (ruff / prettier / eslint / php-cs-fixer / gofmt) ─► lint xatolari Claude'ga qaytadi
```

> 💡 Nega hammasi `CLAUDE.md`ga yozilmagan: "`.env`ga tegma" degan ko'rsatma Claude uchun faqat iltimos, hook esa kafolat ([Claude Code: features overview](https://code.claude.com/docs/en/features-overview#compare-similar-features)). Shuning uchun albatta bajarilishi kerak bo'lgan qoidalar hook va `deny` qoidalari bilan yozilgan.

---

## 1. Fayllar xaritasi

### 1.1. Tizim fayllari

Tizim fayllari `~/projects/claude-skills/` repo'sida turadi. Claude Code ularni `~/.claude` dagi symlink'lar orqali o'qiydi. Har bir fayl nima qilishi, symlink xaritasi, o'rnatish va tiklash: [`README.md`, 1-bo'lim](../README.md#1-papka-tuzilishi-va-symlinklar).

### 1.2. Loyiha ichida

| Fayl                         | Kim yaratadi    | Qanday yangilanadi                                                         |
| ---------------------------- | --------------- | -------------------------------------------------------------------------- |
| `CLAUDE.md`                  | `/yangi-loyiha` | Qo'lda: "Loyihaga xos" bo'limiga loyiha farqlari yoziladi                  |
| `docs/HOLAT.md`              | `/yangi-loyiha` | `/yakunla`: tegishli bo'lim joyida yangilanadi                             |
| `docs/ARXITEKTURA.md`        | `/yangi-loyiha` | Joyida yangilanadi, faqat arxitektura o'zgarganda                          |
| `docs/QARORLAR.md`           | `/yangi-loyiha` | Faqat yangi yozuv qo'shiladi, eng yangisi tepada                           |
| `docs/CHANGELOG.md`          | `/yangi-loyiha` | Faqat yangi yozuv qo'shiladi, eng yangisi tepada                           |
| `docs/AUDIT.md`              | `/tahlil`       | `/tuzat`: topilmalarning `Holat` qatori va "Tuzatishlar tarixi" bo'limi. `/tahlil qolgan`: yangi topilmalar va qamrov hisoboti |
| `docs/AUDIT-inventar.md`     | `/tahlil`       | Har bir auditda qayta yoziladi, eskisi sanali nom bilan saqlanadi. `/tahlil qolgan` uni to'ldiradi |
| `docs/PROJECT_MAP.md`        | `/yangi-bot`, `/yangi-sayt`, `/mavjud-*`, `/qabul` | Har bir vazifa oxirida o'zgargan bo'limlar joyida yangilanadi |
| `docs/map/<qism>.md`         | Monorepo'da: `/yangi-loyiha` (indeks), qurish skill'lari | Qism xaritasi. Faqat o'sha qism o'zgarganda yangilanadi |
| `docs/QABUL.md`              | `/qabul`        | Ruxsat bilan. Qayta qabulda yangi bo'lim fayl tepasiga qo'shiladi          |
| `.github/workflows/ci.yml`   | `/ci`           | `/ci` qayta ishga tushirilganda, farqlar ko'rsatilib, ruxsat bilan          |
| `docs/DEPLOY.md`, `Dockerfile`, `docker-compose.prod.yml`, `deploy/nginx/` | `/deploy` | `/deploy` qayta ishga tushirilganda, farqlar ko'rsatilib |
| `docs/TOPSHIRISH.md`, `ADMIN.md`, `BACKUP.md` | `/topshir` | Har bir topshirishda, ruxsat bilan                         |
| `docs/TZ.md`, `docs/TZ.ru.md` | `/tz`          | `/tz` qayta ishga tushirilganda, ruxsat bilan                              |
| `docs/BAHO.md`               | `/baho`         | Yangi baho fayl tepasiga qo'shiladi. Fayl `.gitignore` da: mijozga topshiriladigan repo'ga tushmaydi |
| `docs/MONITORING.md`         | `/monitoring`   | `/monitoring` qayta ishga tushirilganda                                    |
| `deploy/backup/`, `docs/DEPLOY.md` "Backup" | `/backup` | `/backup` qayta ishga tushirilganda; `/backup sinov` oxirgi tiklash sinovi sanasini yangilaydi |
| `docs/HODISALAR.md`          | `/hodisa`       | Faqat yangi yozuv qo'shiladi, eng yangisi tepada                           |
| `docs/TENANT.md`             | `/tenant-tekshir` | `/xato` T-ID'ni tuzatgach `Holat` qatorini yangilaydi. Qayta tekshiruvda eskisi sanali nom bilan saqlanadi |
| `docs/PORTFOLIO.md`          | `/portfolio`    | Ruxsat bilan. Fayl `.git/info/exclude` da, commit qilinmaydi               |
| `.gitignore`, `.env.example` | `/yangi-loyiha` | Qo'lda. Yangi o'zgaruvchi qo'shilganda Claude `.env.example` ni yangilaydi |
| Formatter config'lari        | `/yangi-loyiha` | Qo'lda ([README, 3-bo'lim](../README.md#3-tizimni-ozgartirish))                           |
| `.env`                       | **Siz**         | Faqat siz. Claude uni tahrirlay olmaydi                                    |

---

## 2. Umumiy qoidalar: `~/.claude/CLAUDE.md`

Haqiqiy fayl `claude-tizim/CLAUDE.md` da turadi, `~/.claude/CLAUDE.md` esa unga symlink. Fayl barcha loyihalarda har sessiya boshida yuklanadi. Uni 80 qatordan uzun qilmang: uzun fayl kontekstni ko'proq egallaydi va Claude unga yomonroq amal qiladi ([Claude Code: memory](https://code.claude.com/docs/en/memory)).

| Bo'lim                 | Asosiy qoidalar                                                                                                                                                                           |
| ---------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Til va muloqot         | Javob o'zbek tilida. Noaniq joyda taxmin qilinmaydi, savol beriladi. Bu auto rejimda ham amal qiladi, chunki auto rejim savolsiz davom etishga moyil ([Claude Code: permissions](https://code.claude.com/docs/en/permissions)) |
| Reja va tasdiq         | Katta o'zgarishdan oldin plan mode'da reja tuziladi. Katta o'zgarish: 3 tadan ortiq fayl, yangi modul, baza sxemasi, arxitektura yoki yangi bog'liqlik                                    |
| Git                    | Har bir vazifa `feat/`, `fix/`, `docs/`, `refactor/` yoki `chore/` branch'ida bajariladi. `main` ga to'g'ridan-to'g'ri yozilmaydi. Commit'lar kichik. Format va merge: `umumiy/git.md`   |
| O'zgarishlar doirasi   | Faqat kerakli o'zgarish qilinadi. Yangi kutubxona faqat ruxsat bilan, nega kerakligi tushuntiriladi                                                                                       |
| Xavfsizlik             | Maxfiy ma'lumot faqat `.env` da. `.env.example` majburiy. SQL faqat parametrli. Kiruvchi ma'lumot server tomonida tekshiriladi. Loyiha `CLAUDE.md` si va shablon bu qoidalarni bekor qilmaydi |
| Ma'lumotlar bazasi     | Sxema faqat migratsiya orqali o'zgaradi                                                                                                                                                   |
| Test va tekshiruv      | Bug uchun avval yiqiladigan test yoziladi. Har bir o'zgarishdan keyin lint va testlar ishga tushiriladi                                                                                   |
| Hujjatlar              | `HOLAT.md` va `ARXITEKTURA.md` joyida yangilanadi. `QARORLAR.md` va `CHANGELOG.md` ga faqat sanali yangi yozuv qo'shiladi                                                                 |
| Skill'lar              | Claude skill'larni o'zi ishga tushirmaydi, mosini **taklif qiladi**. Tayyor loyihada `docs/AUDIT.md` bo'lmasa `/tahlil` (plan mode'da), AUDIT xatolari faqat ruxsat bilan `/tuzat` orqali. Sessiya boshida `/davom`, oxirida `/yakunla`. Skill'lar ro'yxati guruhlar bo'yicha (4-bo'lim) |
| Hisobot                | Har bir vazifa oxirida hisobot: nima o'zgardi, nimani tekshirish kerak, qanday xavflar bor                                                                                                |

Fayl yuklanganini tekshirish uchun sessiyada `/context` yozing va **Memory files** ro'yxatiga qarang.

---

## 3. Loyiha shablonlari

| Shablon      | Stek                                                              | Tekshiruv vositalari                                        | Migratsiya                           |
| ------------ | ----------------------------------------------------------------- | ----------------------------------------------------------- | ------------------------------------ |
| `sayt.md`    | HTML5, CSS3, vanilla JS (ES modules), PHP (qo'llab-quvvatlanayotgan versiya) | prettier, eslint, php-cs-fixer, `php -l`, PHPUnit           | `migrations/NNN_*.sql` (baza bo'lsa) |
| `tg-bot.md`  | Python 3.12+, aiogram 3, uv, pydantic-settings, SQLAlchemy 2      | ruff, pytest + pytest-asyncio                               | Alembic                              |
| `web-app.md` | FastAPI, Pydantic v2, SQLAlchemy 2, React + TS + Vite + Tailwind, react-i18next, PostgreSQL | ruff, pytest, prettier, eslint, `tsc --noEmit`, Vitest      | Alembic                              |
| `web-app-django.md` | Django 5 + DRF, React + TS + Vite + Tailwind, react-i18next, PostgreSQL | ruff, pytest-django, `manage.py check`, prettier, eslint, `tsc --noEmit`, Vitest | Django migratsiyalari |
| `django-sayt.md` | Django 5 + server-rendered templates, vanilla JS, Django i18n, PostgreSQL | ruff, pytest-django, `manage.py check`, prettier (statik CSS va JS) | Django migratsiyalari |
| `django-api.md` | Django 5 + DRF, faqat API (frontend'siz), PostgreSQL | ruff, pytest-django, `manage.py check`, drf-spectacular sxemasi | Django migratsiyalari |
| `node.md`    | Node.js LTS, TypeScript, Fastify yoki Express, zod                | prettier, eslint, `tsc --noEmit`, `node --test` yoki Vitest | Prisma yoki Knex                     |
| `go.md`      | Go (versiya `go.mod` dan), standart kutubxona, `slog`, systemd    | `gofmt`, `go vet`, golangci-lint, `go test -race`           | — (servis yoki agent)                |

Har bir shablonda bir xil bo'limlar bor: stek, papka tuzilmasi, buyruqlar, qoidalar, xavfsizlik, test va "tayyor" mezoni.

Django shablonlari (`web-app-django.md`, `django-sayt.md`, `django-api.md`) `/yangi-loyiha` turlari ro'yxatida yo'q. Skelet `web-app` turida yaratiladi, keyin `/yangi-sayt` import qatorini tanlangan Django shabloniga almashtiradi.

**Import qanday ishlaydi:**

- Loyiha `CLAUDE.md` faylida alohida qator bor: `@~/.claude/shablonlar/tg-bot.md`. Bu qator backtick ichiga olinmaydi, aks holda import ishlamaydi ([Claude Code: memory](https://code.claude.com/docs/en/memory)).
- Bu tashqi import hisoblanadi. Loyihada birinchi marta tasdiqlash oynasi chiqadi va uni **qabul qilish kerak**. Rad etsangiz, import o'chiq qoladi va bu oyna boshqa chiqmaydi.
- Claude avval shablonni, keyin loyiha `CLAUDE.md` faylining qolgan qismini o'qiydi. Shuning uchun "Loyihaga xos" bo'limidagi farqlar shablondan ustun turadi.
- **Hajm:** umumiy `CLAUDE.md` (80 qatordan oshmaydi) va eng uzun shablon (100 qatorga yaqin) birga 180 qatorgacha. Tavsiya etilgan 200 qatorgacha loyiha `CLAUDE.md`si uchun 20–30 qator qoladi, qolgan tafsilot `docs/` ga yoziladi. Hozirgi hajm: `wc -l ~/.claude/CLAUDE.md ~/.claude/shablonlar/*.md`.

---

## 4. Skill'lar

Barcha skill'larda `disable-model-invocation: true` bor. Buning ikki oqibati bor:

- Claude ularni o'zi ishga tushira olmaydi. U faqat taklif qiladi va buyruqni siz yozasiz.
- Skill tavsiflari Claude kontekstida turmaydi, shuning uchun ishlatilmagan skill token sarflamaydi ([Claude Code: skills](https://code.claude.com/docs/en/skills)).

Skill'lar umumiy qoidalarni `~/.claude/umumiy/` dan o'qiydi:
- `git.md`: branch prefikslari, `tur(soha): tavsif` formati, bo'sh xabar taqiqi, `merge --no-edit`, muallif, Claude bajarmaydigan git buyruqlari, `.gitignore` majburiy qatorlari;
- `ish-tartibi.md`: branch va commit jarayoni (ruxsat, stage), vositalar va hisobot;
- `project-map.md`: `docs/PROJECT_MAP.md` formati;
- `fayllararo.md`: fayllararo tekshiruvlar va ulanishlar xaritasi (✅ mos, ❌ mos emas, ❔ tekshirib bo'lmadi): env, API, sxema ↔ TS turlari, migratsiyalar, bot router'lari va `callback_data`, importlar, rejali vazifalar, docker-compose, Go agent, o'lik kod;
- `xavfsizlik.md`, `i18n.md`, `frontend.md` va `postgres.md`;
- `integratsiya.md`: tashqi xizmatlar (rasmiy hujjat, kalitlar, timeout va retry, webhook);
- `testlar.md`: test vositalari, ustuvorlik va qoidalar;
- `mijoz-xabar.md`: mijozga rus tilidagi matn qoidalari;
- `prod.md`: production diagnostikasi, buyruqlar va maxfiylik;
- `redis.md`: Redis kalitlari, TTL, atomik naqshlar, rate limit va Redis ishlamay qolgandagi xulq;
- `ozbekiston.md`: `+998` telefon, so'm, sana, hududlar, lotin va kirill;
- `multi-tenant.md`: SaaS izolyatsiyasi — tenant konteksti, har kirish nuqtasida egasi tekshiruvi, UUID, RLS, A/B testlar va MT tekshiruvlari;
- `multibot.md`: bitta aiogram jarayoni ko'p bot tokeniga webhook orqali xizmat qiladi; tokenlar shifrlangan, har bot uchun alohida secret, kirish rejimi `owner` yoki `public`;
- `monorepo.md`: qismlar (backend, bot, webapp, agent), har qismda o'z `CLAUDE.md`, faqat o'zgargan qismlar uchun lint, test va build, CI'da `changes` va `ci-ok`;
- `backup.md`: shifrlangan backup (maxfiy kalit serverda yo'q), tashqi nusxa, saqlash muddati, faqat lokal tiklash sinovi, B-01–B-08 tekshiruvlari. `postgres.md` ning 3-bo'limi endi shunga havola qiladi;
- `telegram-webapp.md`: Mini App — versiya tekshiruvi, mavzu ranglari, `MainButton` va `BackButton`, viewport va safe area, xavfli amallar uchun tasdiq va PIN. `initData` qoidalari faqat `xavfsizlik.md`, X-19 da.

**Loyiha profili** (`ish-tartibi.md`, 5-bo'lim): loyiha `CLAUDE.md` faylidagi `Multi-tenant: ha` kabi qator. U bo'lsa, tegishli umumiy fayl barcha skill'larda majburiy bo'ladi. Profil yo'q loyihada skill'lar avvalgidek ishlaydi.

Shuning uchun bir xil qoida har bir skill'da qayta yozilmaydi.

| Skill           | Qachon ishlatiladi                                        | Misol                                    | Nima qilmaydi                                                    |
| --------------- | --------------------------------------------------------- | ---------------------------------------- | ---------------------------------------------------------------- |
| `/yangi-loyiha` | Yangi loyiha skeleti yoki tayyor loyihaga tizim fayllari  | `/yangi-loyiha tg-bot dokon-bot`         | Mavjud faylning ustidan yozmaydi, kod va paket qo'shmaydi        |
| `/yangi-bot`    | Skeletdan keyin yangi bot yoki Mini App qurish            | `/yangi-bot bot buyurtma boti`           | Talablarsiz va rejani tasdiqlatmasdan qurmaydi                    |
| `/mavjud-bot`   | Tayyor botga funksiya qo'shish yoki o'zgartirish          | `/mavjud-bot savatga chegirma qo'sh`     | Komanda, `callback_data` va FSM holatlarini ruxsatsiz o'zgartirmaydi |
| `/yangi-sayt`   | Skeletdan keyin yangi sayt yoki web ilova qurish          | `/yangi-sayt django kurslar platformasi` | Talablarsiz qurmaydi, kutubxonani ruxsatsiz qo'shmaydi           |
| `/mavjud-sayt`  | Tayyor saytga funksiya qo'shish yoki o'zgartirish         | `/mavjud-sayt narx bo'yicha filtr`       | API kontraktini ruxsatsiz buzmaydi, yangi yiqilish bilan commit qilmaydi |
| `/xato`         | Bitta aniq bug                                            | `/xato login 500 qaytaradi`              | Qayta hosil qilmasdan va sababini topmasdan tuzatmaydi            |
| `/tahlil`       | Tayyor loyihaning to'liq auditi, plan mode'da             | `/tahlil backend/`, `/tahlil qolgan`     | Kodni o'zgartirmaydi, tuzatmaydi; pytest va `alembic check` ni faqat ruxsatingiz bilan ishga tushiradi |
| `/tuzat`        | `docs/AUDIT.md` dagi topilmalarni tuzatish                | `/tuzat kritik`                          | Push va merge qilmaydi, ruxsatsiz kutubxona qo'shmaydi            |
| `/migratsiya`   | Model o'zgarganda migratsiyani yaratish va sinash         | `/migratsiya orders status ustuni`       | Production bazada hech narsa bajarmaydi                           |
| `/tillar`       | Matnlar va uz/ru/en tarjimalarni tekshirish, to'ldirish   | `/tillar toldir`                         | `tekshir` rejimida fayl yozmaydi, ishlatilmagan kalitni o'chirmaydi |
| `/xavfsizlik`   | Deploy yoki topshirishdan oldin xavfsizlik tekshiruvi     | `/xavfsizlik`                            | Faqat o'qiydi, tuzatmaydi                                         |
| `/tenant-tekshir` | SaaS: mijozlar ma'lumoti bir-biridan ajratilganmi        | `/tenant-tekshir backend/`               | Production kodini tuzatmaydi, yiqilgan testni ruxsatsiz commit qilmaydi |
| `/deploy`       | Serverga chiqarish uchun fayllar va buyruqlar             | `/deploy firstbyte api.dokon.uz`         | Serverga ulanmaydi va unda hech narsa bajarmaydi                  |
| `/topshir`      | Loyihani mijozga topshirishdan oldin                      | `/topshir dokon-bot, mijoz Aziz`         | Topilmalarni tuzatmaydi, kodga tegmaydi, push qilmaydi            |
| `/yakunla`      | Har bir vazifa oxirida                                    | `/yakunla login sahifasi`                | Testlar yiqilsa commit qilmaydi, `.env` ni stage qilmaydi         |
| `/tz`           | Yangi buyurtma: mijoz xabaridan texnik topshiriq          | `/tz mijoz-xabari.txt`                   | Kod yozmaydi, xabarda yo'q narsani to'qimaydi                     |
| `/baho`         | TZ'dan keyin: bosqichlar, soat, muddat, narx              | `/baho shoshilinch`                      | Kod yozmaydi, mijozga soat va stavkani ko'rsatmaydi               |
| `/tolov`        | Payme, Click yoki Uzum to'lovini ulash                    | `/tolov payme buyurtma uchun`            | Rasmiy hujjatsiz kod yozmaydi, production kaliti bilan sinamaydi  |
| `/ai-qosh`      | Claude yoki OpenAI API ni qo'shish                        | `/ai-qosh claude savol-javob`            | Prompt va javob matnini loglamaydi, SDK'ni ruxsatsiz qo'shmaydi   |
| `/admin-panel`  | Django admin, sqladmin yoki bot admin buyruqlari          | `/admin-panel django Excel eksport`      | Admin'ni `/admin/` yo'lida qoldirmaydi, eksportni himoyasiz bermaydi |
| `/cron`         | Rejali (fon) vazifa                                       | `/cron apscheduler kunlik eslatma`       | Serverda cron o'rnatmaydi, faqat qatorini tayyorlaydi             |
| `/test-yoz`     | Testsiz muhim kodga test yozish                           | `/test-yoz app/services`                 | Production kodiga tegmaydi, yiqilgan testni commit qilmaydi       |
| `/refaktor`     | Kodni xulqini o'zgartirmasdan yaxshilash                  | `/refaktor services/order.py takrori`    | Kontraktni, baza sxemasini va test assert'larini o'zgartirmaydi   |
| `/tezlik`       | Sekin sahifa, endpoint yoki bundle                        | `/tezlik /api/v1/orders sekin`           | O'lchovsiz tuzatmaydi, production'da yuklama testi qilmaydi       |
| `/yangilash`    | Kutubxonalarni xavfsiz yangilash                          | `/yangilash xavfsizlik`                  | Bir nechta paketni birga yangilamaydi, lock'ni qo'lda tahrirlamaydi |
| `/log`          | Log tahlili: xato guruhlari va sababi                     | `/log backend.log`                       | Faqat o'qiydi, serverga ulanmaydi                                 |
| `/monitoring`   | Health, uptime, Sentry, Telegram xabarlari                | `/monitoring sentry`                     | Tashqi xizmatda akkaunt ochmaydi, shaxsiy ma'lumotni yubormaydi   |
| `/hodisa`       | Production yiqilganda                                     | `/hodisa sayt 502 qaytaryapti`           | Serverga ulanmaydi, tasdiqsiz rollback yoki restore buyrug'i bermaydi |
| `/davom`        | Sessiya boshida: qayerda qoldik                           | `/davom`                                 | Faqat o'qiydi, `git fetch` qilmaydi                               |
| `/mijoz-hisobot` | Mijozga davr bo'yicha progress hisoboti                  | `/mijoz-hisobot oxirgi hafta Aziz`       | Faqat o'qiydi, manbada yo'q ishni yozmaydi                        |
| `/portfolio`    | Topshirilgan loyihadan case study                         | `/portfolio`                             | Ruxsatsiz mijoz nomini yozmaydi, raqam to'qimaydi, portfolio repo'siga tegmaydi |
| `/qabul`        | Begona loyihani qabul qilish, `/tahlil` dan oldin         | `/qabul mijoz Aziz`                      | Kodga tegmaydi, buyruqlarni ruxsatsiz ishga tushirmaydi, production'ga ulanmaydi |
| `/ci`           | GitHub Actions: lint, testlar, build                      | `/ci web-app`                            | Deploy qilmaydi, `secrets` ishlatmaydi, branch himoyasini o'zi yoqmaydi |
| `/git-yordam`   | Konflikt, xato branch, commit'ni bekor qilish, `.env` git'da | `/git-yordam kochir main'ga commit qildim` | Push va force push qilmaydi, zaxira va ruxsatsiz xavfli buyruq bajarmaydi |
| `/ish-vaqti`    | Git log'dan ish soatlari, `BAHO.md` bilan solishtirish    | `/ish-vaqti shu oy`                      | Hech narsa yozmaydi, natijani mijozga bermaydi                    |
| `/skill-yangi`  | claude-tizim'ga yangi skill qo'shish                      | `/skill-yangi eslatma`                   | Boshqa repo'da ishlamaydi, push qilmaydi                          |
| `/demo-data`    | Demo uchun o'zbek va rus ma'lumotlari                     | `/demo-data django orta`                 | Production bazaga yozmaydi, qayta ishga tushirilsa dublikat yaratmaydi |
| `/ui`           | Tayyor sahifalarni sayqallash                             | `/ui /katalog`                           | Mantiq va API'ga tegmaydi, UI kutubxona qo'shmaydi                |
| `/sms`          | Eskiz yoki Playmobile orqali OTP va SMS                   | `/sms eskiz otp`                         | Hujjatsiz kod yozmaydi, kodni production'da loglamaydi            |
| `/rassilka`     | Bot foydalanuvchilariga ommaviy xabar                     | `/rassilka rasm aksiya`                  | Test guruhi va tasdiqsiz yubormaydi, bir odamga ikki marta yubormaydi |
| `/hujjat-yarat` | PDF va Excel: chek, faktura, hisobot, shartnoma           | `/hujjat-yarat pdf faktura`              | Shartnoma matnini to'qimaydi, fiskal chek o'rnini bosmaydi        |
| `/xarita`       | Xarita, geolokatsiya, masofa, manzil qidirish             | `/xarita yandex web filiallar`           | Koordinata tartibini taxmin qilmaydi, joylashuvni loglamaydi      |
| `/fayl-yuklash` | Fayl va rasm yuklash                                      | `/fayl-yuklash disk rasm`                | Foydalanuvchi bergan nomni yo'lda ishlatmaydi, SVG qabul qilmaydi |
| `/realtime`     | WebSocket: chat, jonli holat                              | `/realtime fastapi buyurtma holati`      | URL'ga JWT qo'ymaydi, serverda nginx'ni o'zi o'zgartirmaydi       |
| `/kesh`         | Redis: kesh, rate limit, sessiyalar                       | `/kesh kesh GET /api/v1/katalog`         | O'lchovsiz kesh qo'shmaydi, yaxshilanmagan o'zgarishni qoldirmaydi |
| `/analitika`    | Metrika, GA4 yoki bot statistikasi                        | `/analitika metrika`                     | Shaxsiy ma'lumot yubormaydi, dev'da hisoblagich yuklamaydi         |
| `/dars`         | Informatika darsi materiallari                            | `/dars "Python: for sikli" 8 45`         | Git va `docs/` ishlatmaydi, darslik va DTS mazmunini to'qimaydi    |
| `/reliz`        | Versiya, checksum, imzo, agent yangilanishi               | `/reliz minor`                           | Tag, push va Release qilmaydi, maxfiy kalitni o'qimaydi, imzosiz yangilanishni tarqatmaydi |
| `/backup`       | Baza va media'ning shifrlangan backup'i                   | `/backup`, `/backup sinov`               | Serverga ulanmaydi, maxfiy kalitni o'qimaydi, production'da tiklash sinovini qilmaydi |
| `/go-servis`    | Go servis yoki serverdagi agent                           | `/go-servis agent servislarni qayta ishga tushiradi` | Serverga ulanmaydi, ixtiyoriy shell amalini qo'shmaydi, imzosiz buyruq va yangilanishni qabul qilmaydi |

### 4.1. `/yangi-loyiha`

1. **Papkani tekshiradi.** Papka `~` yoki `~/.claude` bo'lsa, ogohlantiradi. Keyin loyiha yangi yoki tayyor ekanini aniqlaydi. Tayyor loyiha degani: papkada kod bor yoki git'da kamida bitta commit bor.
2. **Tayyor loyihada fayl yaratishdan oldin branch ochadi.**
   - Git yoki commit yo'q bo'lsa, to'xtaydi va mavjud kodni git'ga saqlash buyruqlarini ko'rsatadi.
   - Ishchi daraxt toza bo'lmasa, nima qilishni so'raydi.
   - `main` da bo'lsangiz, `chore/claude-tizimi` branch'ini ochadi.
3. **So'raydi:** loyiha turi, nomi, tavsifi. `sayt` uchun PHP kerakmi yoki yo'qmi ham so'raladi. Tayyor loyihada formatter config'lari haqida **alohida** so'raydi va oqibatini tushuntiradi. Tavsiya etilgan javob: "Qo'shma".
4. **Tasdiq kutadi.** Yaratiladigan va o'tkazib yuboriladigan fayllar ro'yxatini ko'rsatadi.
5. **Quyidagilarni yaratadi:**
   - `CLAUDE.md` (shablon importi bilan), `README.md`, `.gitignore`, `.env.example`;
   - `docs/` dagi to'rtta fayl;
   - tanlangan formatter config'lari.

   `.gitignore` andozalarida `umumiy/git.md`, 8-bo'limdagi barcha majburiy qatorlar bor (`.env`, `node_modules/`, `.venv/`, `media/` va boshqalar). Mavjud `.gitignore` da ulardan biri bo'lmasa, uni qo'shishni taklif qiladi.
6. **Commit qiladi**, faqat ruxsatingiz bilan:
   - yangi loyihada `git init -b main` va `main` ga `chore: loyiha skeleti`;
   - tayyor loyihada 2-qadamdagi branch'ga `chore: Claude ish tizimi fayllari`.

   Commit'dan oldin git pre-commit hook o'rnatiladi. U terminaldagi commit'larda ham maxfiy ma'lumotni tekshiradi. Loyihada `core.hooksPath` yoki o'z `pre-commit` hook'i bo'lsa, o'rnatilmaydi.
7. **Hisobot beradi** va keyingi qadamlarni aytadi: import oynasi, `.env`, dev vositalarni o'rnatish va formatter ishonch belgisi (`git config tizim.formatter ishonchli`, uni o'zingiz qo'yasiz). Tayyor loyihada butun loyihani bir marta formatlash va `/tahlil` ni ham taklif qiladi.

**Formatter config'lari.** Loyihada vositaning o'z config'i bo'lsa (masalan, `.eslintrc.json` yoki `pyproject.toml` dagi `[tool.ruff]`), shu vosita uchun bizning andoza hech qachon qo'shilmaydi. Shunday qilinmasa, ESLint 9 yangi `eslint.config.mjs` ni eski `.eslintrc` dan ustun qo'yib, loyihaning lint qoidalarini jimgina almashtirib yuborardi. Qolgan holatlarda quyidagi config'lar qo'shiladi:

| Tur       | Fayllar                                                            |
| --------- | ------------------------------------------------------------------ |
| `sayt`    | `.prettierrc`, `eslint.config.mjs`, PHP bo'lsa `.php-cs-fixer.php` |
| `tg-bot`  | `ruff.toml`                                                        |
| `web-app` | `ruff.toml`, `.prettierrc`, `frontend/eslint.config.mjs`           |
| `node`    | `.prettierrc`, `eslint.config.mjs`                                 |

**Go va monorepo.** `go` turi `go.md` shablonini, `.gitignore` va `.env.example` andozalarini qo'shadi. `monorepo` turida qismlar so'raladi (backend, bot, webapp, agent). Root'da profil (`Tuzilma: monorepo`), `docs/` va `PROJECT_MAP.md` indeksi yaratiladi. Har qism papkasida faqat o'z shablonini import qiladigan `CLAUDE.md` va formatter config bo'ladi (`skills/yangi-loyiha/monorepo-skelet.md`).

Misol: `/yangi-loyiha tg-bot dokon-bot`, `/yangi-loyiha monorepo servis-platforma`

### 4.2. `/tahlil`

Maqsad: qamrovdagi **har bir fayl oxirgi qatorigacha o'qilgan** bo'lsin.

1. Plan mode'da bo'lmasangiz, avval unga o'tishni taklif qiladi.
2. Loyihani o'rganadi: `CLAUDE.md`, `README`, `docs/` (jumladan `PROJECT_MAP.md`), manifest fayllar va git holati.
3. **Inventar tuzadi:** `git ls-files` ro'yxati va har bir faylning qatorlar soni. `node_modules`, `.venv`, `dist`, lock, binar, generatsiya qilingan fayllar va avtomatik yaratilgan migratsiyalar sababi bilan qamrovdan chiqariladi. Ichida qo'lda yozilgan mantiq (`RunPython`, `op.execute`) bor migratsiya qamrovda qoladi. Har fayl `[x]` o'qildi, `[~]` qisman yoki `[ ]` o'qilmadi deb belgilanadi.
4. **Asboblar bilan tekshiradi** (faqat o'rnatilganlari, hech narsa o'zgartirilmaydi): `tsc --noEmit`, eslint, mypy yoki pyright, ruff yoki flake8 (loyiha config'iga qarab), `manage.py check`, `go vet`, `go build ./...` (binar repo'dan tashqariga yoziladi). `--fix`, `npx`, `uvx` va `uv run` ishlatilmaydi. pytest va `alembic check` bazaga yoki tashqi xizmatga ulanishi mumkin. Shuning uchun Claude avval ular qaysi env o'zgaruvchi nomlarini ishlatishini va tashqi chaqiruvlar mock qilinganini ko'rsatadi, keyin har safar ruxsat so'raydi. Yo'q, ishlamagan yoki ruxsat berilmagan vosita sababi bilan yoziladi. Tafsilot: `skills/tahlil/asboblar.md`.
5. Fayllarni ~3000 qatorlik qismlarga bo'ladi va har biriga `tekshiruvchi` ni **aniq fayl ro'yxati va qatorlar soni** bilan parallel ishga tushiradi (bir vaqtda ko'pi bilan 6 ta). Katta fayllar bo'laklab, oxirigacha o'qiladi. **150+ faylli loyiha** modullarga bo'linadi: modul xaritasi rejada ko'rsatiladi, har modulni alohida subagent o'qiydi, qismlar to'lqinlab, lekin hammasi shu ishga tushirishda tekshiriladi.
6. **Qamrovni tekshiradi.** Agent "N/N qator o'qildi" deb tasdiqlagan fayl `[x]`, qisman o'qilgani `[~]` bo'ladi. Yetishmagan fayllar 2 martagacha qayta yuboriladi, keyin qolganini Claude o'zi o'qiydi. Hech bir fayl "keyinroq" deb qoldirilmaydi. `[ ]` va `[~]` faqat texnik sabab bilan, aniq xato matni bilan qoladi.
7. **Fayllararo tekshiruvlarni o'zi bajaradi va ulanishlar xaritasini tuzadi.** Har bir juft ✅ mos, ❌ mos emas yoki ❔ tekshirib bo'lmadi deb, ikkala tomoni `fayl:qator` bilan yoziladi:
   - env va `.env.example`;
   - frontend API chaqiruvlari va backend endpoint'lari: URL, metod, so'rov va javob maydonlari;
   - Pydantic yoki DRF sxemalari va TypeScript turlari;
   - modellar va migratsiyalar (`makemigrations --check --dry-run`, ruxsat bilan `alembic check`);
   - uz/ru/en tarjima kalitlari;
   - e'lon qilingan va ishlatilgan bog'liqliklar;
   - bot handler'lari va ro'yxatdan o'tgan router'lar, `callback_data` yaratilgan va ushlangan joylar;
   - import qilingan funksiya va klasslar: mavjudligi va argumentlari;
   - celery va cron vazifalari, docker-compose servislari, Go agent va API kontrakti;
   - ishlatilmay qolgan endpoint, funksiya va komponentlar;
   - TODO, `print` va `console.log` qoldiqlari;
   - `.gitignore`: `umumiy/git.md`, 8-bo'limdagi qatorlardan yo'qlari bitta topilma (`.env` qatorlari 🟡, qolganlari 🟢).
8. Yaqinda qo'shilgan kirish nuqtalari (X-27) birinchi qismlarda ustuvor tekshiriladi va `AUDIT.md` da "🤖 Yaqinda qo'shilgan kirish nuqtalari" jadvaliga yoziladi. Topilmalar oddiy A-ID bilan, shuning uchun `/tuzat` o'zgarishsiz ishlaydi.
9. Natijalarni birlashtiradi. 🔴 topilmalarni o'zi qayta o'qib tasdiqlaydi va `A-001`, `A-002`... ID beradi. `fayl:qator` dalilisiz topilma yozilmaydi.
10. Natijani reja sifatida ko'rsatadi: qamrov hisoboti va topilmalar. Rejani tasdiqlaganingizdan keyingina `docs/AUDIT.md` va `docs/AUDIT-inventar.md` ni yozadi. Eskilari sanali nom bilan saqlanadi.
11. **Qamrov hisoboti majburiy.** U reja, `AUDIT.md` va yakuniy hisobotda bo'ladi: "X/Y fayl to'liq o'qildi", qisman va o'qilmagan fayllar sababi bilan, ulanishlar jadvali (✅, ❌, ❔ soni, barcha ❌ va ❔), asboblar natijasi. Qamrov 100% bo'lmasa, `QAMROV: TO'LIQ EMAS (X/Y)` deb yoziladi va keyingi buyruq ko'rsatiladi: `/tahlil qolgan`.
12. Qaysi topilmalarni tuzatishni so'raydi va tayyor buyruqni ko'rsatadi, masalan `/tuzat kritik`.

**`/tahlil qolgan`** oldingi auditda `[ ]` va `[~]` bo'lib qolgan fayllarni, shuningdek audit commit'idan keyin o'zgargan fayllarni tekshiradi. Natija o'sha auditga qo'shiladi: yangi topilmalar oxirgi ID dan davom etadi, `/tuzat` yozgan `Holat` qatorlari saqlanadi, arxiv nusxa olinmaydi.

Darajalar:
- 🔴 kritik: xavfsizlik, ma'lumot yo'qolishi, production'ning ishlamay qolishi;
- 🟡 o'rta: real xato ehtimoli, tekshiruv yetarli emas;
- 🟢 past: uslub, hujjat, imlo.

Formatlar: `claude-tizim/skills/tahlil/audit-formati.md` va `inventar-formati.md`. Qamrov, katta loyiha va `qolgan` rejimi: `qamrov.md`.

Misol: `Shift+Tab` bilan plan mode'ga o'ting, keyin `/tahlil` yoki faqat bir qism uchun `/tahlil backend/`. Qamrov to'liq bo'lmasa: `/tahlil qolgan`.

### 4.3. `/tuzat`

1. `docs/AUDIT.md` ni o'qiydi va tanlovni aniqlaydi. Faqat `⬜ ochiq` holatdagi topilmalar olinadi.
2. `git status` ni tekshiradi: `docs/AUDIT.md` dan boshqa o'zgarish bo'lmasligi kerak.
3. Agar `main` da bo'lsangiz, `fix/audit-<sana>` branch'ini ochadi. Commit qilinmagan `AUDIT.md` ni shu branch'da birinchi bo'lib commit qiladi.
4. Topilmalarni 5 tagacha guruhlaydi, 🔴 lar birinchi. Guruhlar ro'yxatini tasdiqlatadi.
5. Har bir guruh uchun: avval xatoni takrorlaydigan test, keyin minimal tuzatish, keyin lint va testlar. Hammasi o'tsa, `fix(audit): A-001, A-002 — ...` xabari bilan commit qiladi. Ikki urinishda ham tuzatib bo'lmasa, to'xtaydi.
6. Oxirida `AUDIT.md` (holat ✅ va commit hash), "Tuzatishlar tarixi" va `CHANGELOG.md` ni yangilab, ularni alohida commit qiladi.
7. Hisobot beradi. Branch'ni siz ko'rib chiqasiz va `main` ga o'zingiz merge qilasiz.

Misollar: `/tuzat kritik`, `/tuzat A-001 A-004 A-007`, `/tuzat hammasi`.

### 4.4. `/yakunla`

1. `git status`, joriy branch va diff'ni ko'radi. `main` da bo'lsangiz, avval branch ochishni taklif qiladi.
2. Formatter, linter va testlarni ishga tushiradi. Testlar yiqilsa, commit qilmaydi.
3. `docs/` ni qoida bo'yicha yangilaydi:
   - `HOLAT.md` joyida;
   - `ARXITEKTURA.md` faqat arxitektura o'zgargan bo'lsa;
   - `QARORLAR.md` va `CHANGELOG.md` da yangi sanali yozuv.
4. Stage qilinadigan fayllar ro'yxati va `umumiy/git.md` bo'yicha xabarni (`tur(soha): o'zbekcha tavsif`, ≤72 belgi, bo'sh xabarsiz) ko'rsatib, ruxsat so'raydi. Commit'da `Co-Authored-By` bo'lmaydi.
5. Ruxsat bersangiz, commit qiladi. Push qilmaydi.
6. Hisobot beradi: nima o'zgardi, nimani tekshirish kerak, qanday xavflar bor va keyingi qadam.

Misol: `/yakunla login sahifasi`

### 4.5. `/topshir`

1. **Tekshiruv.** Loyihani mijozga topshirishdan oldin tekshiradi, bu qadamda faqat o'qiydi. 13 ta tekshiruv bor:
   - git holati;
   - lint va testlar (faqat o'rnatilgan vositalar bilan);
   - README;
   - `.env.example`;
   - maxfiy ma'lumotlar, jumladan butun git tarixi (`gitleaks git --redact`, u bo'lmasa `maxfiy-tekshir.py --tarix`);
   - lock fayl va migratsiyalar;
   - TODO va qoldiqlar;
   - xavfsizlik, baza, kod sifati, bog'liqliklar, frontend, deploy va kuzatuv.

   Oxirgi 6 tasi ship-gate g'oyalari asosida qo'shilgan.
2. **Natija.** 🔴/🟡/🟢 va `🖐` (qo'lda tasdiqlanadigan bandlar) bilan ko'rsatadi. 🔴 bo'lsa, to'xtab, nima qilishni so'raydi va hech narsani o'zi tuzatmaydi. Git tarixida maxfiy ma'lumot topilsa, topshirish so'rovsiz to'xtaydi va tozalash yo'li (`/git-yordam env`) ko'rsatiladi: tarixni o'zi o'zgartirmaydi.
3. **Hujjatlar.** Qaysi hujjatlarni yozishni so'raydi va tanlanganlarini rus tilida yozadi:
   - `docs/TOPSHIRISH.md`: o'rnatish, ishga tushirish, o'zgaruvchilar, deploy, nima qilingani va cheklovlar;
   - `docs/ADMIN.md`: kirish, rollar, kundalik vazifalar, loglar, qayta ishga tushirish;
   - `docs/BACKUP.md`: qo'lda va avtomatik backup, restore, backup'ni tekshirish.
4. **Kwork xabari.** Rus tilidagi qisqa xabarni ko'rsatadi, uni faylga yozmaydi.
5. **Commit.** Ruxsat bilan hujjatlarni commit qiladi. `main` da bo'lsangiz, `docs/topshirish` branch'ini ochadi. Push qilmaydi.

Misol: `/topshir dokon-bot, mijoz Aziz`

### 4.6. `/yangi-bot`

1. Skelet borligini tekshiradi: `tg-bot.md` (Mini App uchun `web-app.md`) importi va `docs/`. Skelet yo'q bo'lsa, avval `/yangi-loyiha` ni ishga tushirishni aytadi va to'xtaydi.
2. Talablarni andoza bilan **bitta xabarda** so'raydi.
3. Plan mode'da reja tuzadi va kutubxonalarni tasdiqlatadi.
4. Asosni quradi: config, baza, Alembic, i18n, error handler, lokal PostgreSQL uchun `docker-compose.yml`.
5. Funksiyalarni birma-bir quradi: model, migratsiya, service, handler, uz/ru/en matnlar, test va commit.
6. Oxirida `docs/PROJECT_MAP.md` ni yaratadi. Mini App'da `initData` server tomonida tekshiriladi.

**Multibot** (`/yangi-bot multibot`): foydalanuvchilar o'z bot tokenini qo'shadi, bitta jarayon hammasiga webhook orqali xizmat qiladi (`umumiy/multibot.md`).
- Marshrut `/tg/<bot_uuid>`: token URL'da va logda bo'lmaydi. Har bot uchun alohida `secret_token`.
- Tokenlar bazada shifrlangan (X-25). Qo'shish, almashtirish va o'chirish dinamik: `getMe`, `setWebhook`, kesh tozalash.
- Kirish rejimi bot sozlamasida: `owner` (standart: egasi va u qo'shgan yordamchilar, ro'yxat bazada) yoki `public` (har kim yozadi, lekin ma'lumot faqat shu tenant doirasida).
- Profil qatorlari `Bot: multibot` va `Multi-tenant: ha` yoziladi, shuning uchun `/mavjud-bot`, `/rassilka` va boshqalar bot doirasida ishlaydi.

### 4.7. `/mavjud-bot`

1. `docs/PROJECT_MAP.md` ni o'qiydi yoki koddan yaratadi.
2. Testlarni o'zgarishdan oldin ishga tushiradi va natijani bazaviy holat sifatida saqlaydi.
3. 2–3 ta o'xshash handler'ni o'qib, loyiha uslubiga moslashadi.
4. Komandalar, `callback_data`, FSM holatlari va baza ustunlari ruxsatsiz o'zgarmaydi (`kontrakt.md`).
5. Migratsiya faqat qo'shuvchi bo'ladi. Yangi matn loyihadagi barcha tillarga qo'shiladi.
6. Testlardan keyin natijani bazaviy holat bilan solishtiradi va xaritani yangilaydi.

### 4.8. `/yangi-sayt`

1. Avval backend'ni so'raydi va shablonni tanlaydi:
   - landing → `sayt.md`;
   - FastAPI → `web-app.md`;
   - Django → ikkinchi savol: React bilan (`web-app-django.md`), server-rendered templates (`django-sayt.md`) yoki faqat DRF API (`django-api.md`). Skelet `web-app` turida yaratiladi, keyin `django.md` bo'yicha tanlangan variantga o'tkaziladi.
2. Talablarni bitta xabarda so'raydi va plan mode'da reja tuzadi.
3. Vite, Tailwind, react-i18next va API klient bilan asos quradi.
4. Funksiyalarni quradi: backend endpoint va test → frontend tiplari → sahifa.
5. Har bir sahifada mobile-first, loading/error/empty holatlari, uz/ru/en va SEO bo'ladi.

### 4.9. `/mavjud-sayt`

1. `docs/PROJECT_MAP.md` bilan ishlaydi.
2. Build, lint va testlarni **o'zgarishdan oldin** ishga tushiradi va natijani saqlaydi.
3. API kontraktiga faqat qo'shuvchi o'zgarish kiritadi (`api-kontrakt.md`).
4. Frontend va backend bitta o'zgarishda birga yangilanadi.
5. Build, lint va testlarni **o'zgarishdan keyin** qayta ishga tushiradi va OLDIN va KEYIN jadvalini ko'rsatadi.

### 4.10. `/xato`

Bitta aniq xatoni tuzatadi. `/tuzat` dan farqi: `AUDIT.md` kerak emas.

1. Xatoni yiqiladigan test bilan qayta hosil qiladi.
2. Asl sababni "nega?" zanjiri bilan topadi, har bir qadam `fayl:qator` dalili bilan.
3. Minimal tuzatish kiritadi, regression test o'tishini ko'rsatadi.
4. O'xshash joylarni faqat hisobotda ko'rsatadi.

### 4.11. `/migratsiya`

1. Migratsiyani yaratadi va qo'lda ko'rib chiqadi: nom o'zgarishi, `NOT NULL`, index, enum.
2. Xavf jadvalini tuzadi.
3. Lokal yoki dev bazada ruxsat bilan sinaydi: `pg_dump` → upgrade → tekshiruv → `downgrade -1` → upgrade.
4. Production uchun buyruqlar va rollback rejasini tayyorlaydi, lekin ularni o'zi bajarmaydi.

### 4.12. `/tillar`

1. `tekshir` rejimi:
   - i18n tizimini aniqlaydi;
   - kodga yozilgan matnlarni topadi;
   - yetishmayotgan, bo'sh va placeholder'i mos kelmaydigan kalitlarni ko'rsatadi.
2. `toldir` rejimi: ruxsat bilan matnlarni kalitlarga ko'chiradi va tarjimalarni to'ldiradi. Mashina tarjimasi hisobotda belgilanadi.

### 4.13. `/xavfsizlik`

Faqat o'qiydi.

1. `maxfiy-tekshir.py --hammasi` ni ishga tushiradi.
2. `umumiy/xavfsizlik.md` dagi barcha X tekshiruvlarini bajaradi: DEBUG, CORS, auth, IDOR, rate limit va brute force, JWT, cookie, SQLi, XSS (Telegram HTML ham), logdagi maxfiy ma'lumot, initData, SSRF (X-23), webhook imzolari (X-24), bazada ochiq kalitlar (X-25), fayl yuklash, Docker va bog'liqliklar. X-27: yaqinda qo'shilgan endpoint va handler'lar (AI yozgan kod; `Co-Authored-By` bo'yicha 🤖, tizimda bu qator o'chirilgani uchun faqat eski yoki boshqa vositalar commit'larida) huquq, egasi va validatsiya bo'yicha alohida bo'limda tekshiriladi. Yangi bandlarda **Talab** qismi ham bor: qurish skill'lari unga amal qiladi.
3. Himoyasiz endpoint'lar ro'yxatini tasdiqlash uchun ko'rsatadi.

### 4.14. `/deploy`

Serverga ulanmaydi.

1. Fayllarni tayyorlaydi:
   - multi-stage `Dockerfile`;
   - `docker-compose.prod.yml`, portlar faqat `127.0.0.1` da;
   - host nginx config'i va `.dockerignore`;
   - `docs/DEPLOY.md`.
2. Umumiy serverda (FirstByte) siz joylagan `ss` va `docker ps` natijasi bo'yicha port to'qnashuvini tekshiradi.
3. DNS, certbot va serverda bajariladigan buyruqlarni raqamlangan ro'yxat sifatida beradi.
4. **`/deploy github-pages`** statik frontend uchun: Docker va nginx o'rniga `.github/workflows/pages.yml` ni tayyorlaydi.
   - Vite `base` workflow'da beriladi: project saytda `/<repo>/`, user sayt yoki custom domenda `/`.
   - SPA marshrutlari uchun `404.html` build'dan keyin yaratiladi.
   - Custom domen Settings → Pages'da kiritiladi, `CNAME` fayli kerak emas. DNS yozuvlarini ko'rsatadi.
   - Bepul tarifda faqat public repo'da ishlaydi. Pages sayti doim ochiq bo'ladi.

### 4.15. `/tz`

1. Mijoz xabarini (uz yoki ru) maqsad, rollar, `F-` raqamli funksiyalar, ekranlar yoki bot oqimi, integratsiyalar va chegaralarga ajratadi. Har bandda manba bor: iqtibos yoki "taxmin".
2. Bo'shliqlarni loyiha turi bo'yicha savollar ro'yxati bilan topadi.
3. Ruxsat bilan ikki fayl yozadi: `docs/TZ.md` (o'zbekcha, ishchi) va `docs/TZ.ru.md` (mijoz uchun).
4. Mijozga savollarni rus tilida `text` blokida beradi.

### 4.16. `/baho`

1. `docs/TZ.md` dagi funksiyalarni bosqichlarga guruhlaydi va min–max soat qo'yadi.
2. Soatlik stavka, valyuta va kunlik ish soatini sizdan so'raydi.
3. Risk koeffitsienti bilan muddat va narx oralig'ini hisoblaydi.
4. Kwork taklifini rus tilida beradi: unda soat va stavka ko'rsatilmaydi.
5. Ruxsat bilan `docs/BAHO.md` ga yozadi va uni `.gitignore` ga qo'shadi.

### 4.17. `/tolov`

1. Provayderni so'raydi. Botda Telegram Payments variantini ham taklif qiladi.
2. Rasmiy hujjatni har gal WebFetch bilan o'qiydi. O'qib bo'lmasa, spetsifikatsiyani sizdan so'raydi.
3. Quradi: buyurtma va tranzaksiya modellari, holatlar, webhook (avval imzo yoki auth tekshiruvi), idempotentlik, xizmatni bir marta berish.
4. Har bir metod va xato kodi uchun test yozadi. Sandbox qadamlarini tayyorlaydi.

### 4.18. `/ai-qosh`

1. Claude yoki OpenAI. SDK, model va narxni rasmiy hujjatdan oladi.
2. Promptlar `prompts/` da turadi. Timeout aniq yoziladi, retry SDK'niki.
3. Global parallel chaqiruvlar cheklanadi, foydalanuvchiga kunlik kvota qo'yiladi.
4. Har chaqiruvning token va xarajati logga yoziladi, prompt matni yozilmaydi.
5. Xato xabarlari loyihaning barcha tillarida (standart uz/ru/en). Testlarda client mock qilinadi.

### 4.19. `/admin-panel`

1. Stekka qarab variant tanlaydi: Django admin, sqladmin yoki bot admin buyruqlari (`ADMIN_IDS`).
2. Quradi: rollar, ro'yxat, qidiruv, filtrlar, statistika.
3. CSV yoki Excel eksport formula injection'dan himoyalanadi. Admin yo'li `/admin/` emas, amallar loglanadi.

### 4.20. `/cron`

1. Variant: APScheduler 3.x, Celery beat, tizim cron yoki django-crontab. APScheduler 4.x pre-release bo'lgani uchun ishlatilmaydi.
2. Vaqt mintaqasi `Asia/Tashkent`.
3. Dublikatga qarshi uch qatlam: bitta scheduler, bir vaqtda bitta nusxa, davr kaliti.
4. Har ishga tushish loglanadi. Prod uchun cron qatori yoki compose servisi faqat tayyorlanadi.

### 4.21. `/test-yoz`

1. Testsiz muhim kodni coverage va naqshlar bilan topadi. Ustuvorlik: pul, auth, webhook.
2. Tanlanganlariga loyiha uslubida test yozadi. Faqat test fayllari qo'shiladi.
3. Kod xatosi topilsa, uni tuzatmaydi va `/xato` buyrug'ini tayyorlaydi.

### 4.22. `/refaktor`

1. Yashil testlardan boshlaydi. Qoplanmagan joyga avval xulqni qotiruvchi test yozadi.
2. Katalogdagi xavfsiz qadamlar bilan o'zgartiradi. Har qadamdan keyin test va lint: yiqilsa, qadam bekor qilinadi.
3. Oxirida OLDIN va KEYIN jadvali.

### 4.23. `/tezlik`

1. Avval o'lchaydi: so'rovlar soni, javob vaqti, `EXPLAIN`, profil, bundle hajmi.
2. Sababni dalil bilan topadi: N+1, indeks, katta javob, async ichida sinxron chaqiruv, bundle.
3. Tuzatgach qayta o'lchaydi va regression test qo'shadi. Yaxshilanmagan o'zgarish bekor qilinadi.

### 4.24. `/yangilash`

1. Eskirgan va zaif paketlar jadvalini tuzadi.
2. Har bir paketning changelog'idagi breaking change'larni rasmiy manbadan o'qiydi.
3. Paketlarni bittadan yangilaydi: test, so'ng lock bilan alohida commit. Yiqilgan yangilanish qaytariladi.

### 4.25. `/log`

1. Siz bergan log'ni format bo'yicha ajratadi va xatolarni imzo bo'yicha guruhlaydi.
2. Har guruh uchun soni, vaqti va `fayl:qator` dagi sababi.
3. Kod xatosiga `/xato`, infratuzilma muammosiga `/hodisa` taklif qiladi.
4. Maxfiy qiymatlar `***`. Faqat o'qiydi.

### 4.26. `/monitoring`

1. Quradi: `/health` va `/health/ready`, Docker healthcheck (botda heartbeat), Sentry (SDK versiyasiga qarab shaxsiy ma'lumot o'chiriladi), Telegram xato xabarlari (chastota chegarasi bilan).
2. Uptime monitor'ni siz sozlaysiz, yo'riqnomasi beriladi.
3. Natija: `docs/MONITORING.md`.

### 4.27. `/hodisa`

1. Diagnostika buyruqlarini beradi, ularni siz bajarasiz. Natijani triage jadvali bo'yicha tahlil qiladi.
2. Ta'sirni kamaytirish: rollback, qayta ishga tushirish yoki tiklash. Har biri tasdiq bilan.
3. Mijozga rus tilida xabar tayyorlaydi.
4. Keyin `docs/HODISALAR.md` ga aybdor qidirmaydigan tahlil yozadi.

### 4.28. `/davom`

1. Git holatini (`git stash list` bilan) va `docs/` dagi HOLAT, CHANGELOG, PROJECT_MAP, AUDIT, HODISALAR, TENANT, TZ va BAHO fayllarini o'qiydi.
2. Qisqa xulosa beradi: qayerda qoldik, ochiq ishlar, keyingi qadam va mos skill.
3. Branch nomi yoki oxirgi commit xabarlari `umumiy/git.md` ga mos kelmasa, buni ziddiyat sifatida aytadi.
4. Hech narsa yozmaydi va `git fetch` qilmaydi.

### 4.29. `/mijoz-hisobot`

1. Davr ichidagi commit'lar va CHANGELOG ishlarini bosqichlarga moslaydi. Bosqichlar `docs/BAHO.md` dan, u bo'lmasa `docs/TZ.md` dan olinadi.
2. Moslik jadvalini sizga ko'rsatadi.
3. Rus tilida, texnik atamalarsiz hisobot beradi: qilindi, jarayonda, qoldi, sizdan kerak, savollar.

### 4.30. `/portfolio`

1. Mijoz nomi, havola va raqamlar uchun ruxsat so'raydi.
2. uz va ru tillarida case study yozadi: muammo, yechim, imkoniyatlar, stek, natija va skrinshotlar ro'yxati.
3. Ruxsat bilan `docs/PORTFOLIO.md` ga yozadi: yo'l `.git/info/exclude` ga qo'shiladi, fayl commit qilinmaydi va mijoz repo'siga tushmaydi.
4. Portfolio sayti uchun `projects.ts` va 4 tildagi matnlar namunasini chatda beradi.

### 4.31. `/qabul`

1. Stek, versiyalar va mos shablonni manifestlardan aniqlaydi, `docs/PROJECT_MAP.md` qoralamasini tuzadi.
2. Ishga tushirish qadamlarini README, Makefile, `package.json` va compose'dan topadi. Ularni **har biri alohida ruxsat bilan** sinaydi: begona loyihaning install skriptlari kod bajaradi. Bot faqat test token bilan ishga tushiriladi.
3. Xavflar jadvali (Q-01…Q-11): maxfiy ma'lumot, `.env` tarixda, zaif va eskirgan paketlar, testlar, migratsiyalar, CI.
4. Ruxsat bilan `docs/qabul` branch'ida `PROJECT_MAP.md` va `QABUL.md` ni yozadi. Mijozga rus tilida "состояние проекта" xabarini beradi. Oxirida `/tahlil` ni taklif qiladi.

### 4.32. `/ci`

1. Faqat loyihada sozlangan vositalar uchun qadam qo'shadi: ruff, pytest, `manage.py check`, eslint, `tsc`, vitest, build. Har qadam avval lokal sinaladi.
2. Trigger'lar: `pull_request` va `main` ga push. Huquq `contents: read`, keshlar yoqiq, kerak bo'lsa PostgreSQL service.
3. Action versiyalarini har gal README va releases sahifasidan oladi. `paths` filtri standart holatda qo'yilmaydi: rasmiy hujjatga ko'ra, u majburiy tekshiruvni "Pending" holatida qoldirishi mumkin.
4. Branch himoyasi (rulesets) yo'riqnomasini beradi, uni siz yoqasiz.
5. Go uchun `go` job (gofmt, vet, `test -race`, golangci-lint). Monorepo'da `changes` job faqat o'zgargan qismlarni ishga tushiradi, yig'uvchi `ci-ok` job'i esa yagona majburiy tekshiruv bo'ladi.

### 4.33. `/git-yordam`

1. Avval faqat o'qiydigan tashxis: `status`, `log --graph`, `reflog`, nima push qilingan.
2. Har xavfli buyruqdan oldin `zaxira/<holat>-<sana>` branch'i va ruxsat. Push qilingan tarix uchun `revert`.
3. `.env` git'ga tushgan bo'lsa: avval kalitlarni almashtirish, keyin `git rm --cached <fayl>` (hook bloklamaydi: fayl faqat indeksdan chiqadi, Claude ruxsat bilan bajaradi), oxirida GitHub hujjati bo'yicha `git filter-repo` (hook bloklagani uchun buni ham siz bajarasiz).
4. Hook bloklagan buyruqlarni (har qanday push, `reset --hard`, `branch -D`, `clean -f`, `restore .`, `stash drop`, `filter-branch`, `update-ref -d` va boshqalar, 6.1-bo'lim jadvali) faqat sizga beradi.

### 4.34. `/ish-vaqti`

1. `skills/ish-vaqti/hisobla.py` git author vaqtlaridan sessiyalarni ajratadi. Tanaffus chegarasi sozlanadi, standart 45 daqiqa.
2. Kunlar va commit scope'lari bo'yicha jadval beradi, sezgirlik uchun 30 va 90 daqiqa bilan ham hisoblaydi.
3. Moslikni sizga ko'rsatib, `docs/BAHO.md` bosqichlari bilan solishtiradi. Hech narsa yozmaydi.

### 4.35. `/skill-yangi`

1. Faqat claude-tizim repo'sida ishlaydi. Nomni va mavjud skill'lar bilan o'xshashlikni tekshiradi.
2. `andoza.md` bo'yicha yozadi va `tekshir.py` bilan README 3.1 ro'yxatini tekshiradi. `--havolalar` repo'dagi havolalar, anchor'lar, `~/.claude/...` yo'llari va "`fayl.md`, N-bo'lim" havolalarini tekshiradi. Shuning uchun umumiy fayllarga yangi bo'lim faqat oxiriga qo'shiladi.
3. `CLAUDE.md` va shu bo'limni yangilaydi, `claude plugin validate` ni ishga tushiradi. `bash ornatish.sh --dry-run` va `bash ornatish.sh` ni sizga ko'rsatadi: ularni `pre-himoya` Claude uchun bloklaydi, o'z terminalingizda bajarasiz.

### 4.36. `/demo-data`

1. O'zbek va rus ismlari, manzillar, so'mdagi narxlar va `+998` telefonlar bilan seed yaratadi: Django command, FastAPI skript yoki SQL.
2. Tabiiy kalit va qat'iy seed tufayli qayta ishga tushirilsa dublikat bo'lmaydi. Ikki marta ishga tushirib tekshiriladi.
3. Seed ichidagi himoya production sozlamasida va lokal bo'lmagan bazada ishlashga yo'l qo'ymaydi.

### 4.37. `/ui`

1. Loyihadagi dizayn tokenlarini yig'adi va ulardan chetga chiqishlarni topadi: qattiq rang, `[13px]` kabi qiymat, inline stil.
2. 360 va 1440px, loading, empty va error holatlari va a11y'ni tekshiradi. Playwright bo'lsa skrinshot oladi, bo'lmasa DevTools qadamlarini beradi.
3. Faqat ko'rinish o'zgaradi. Har sahifa alohida commit, OLDIN va KEYIN jadvali bilan.

### 4.38. `/sms`

1. Eskiz yoki Playmobile. Eskiz hujjati avtomatik o'qilmaydi, shuning uchun spetsifikatsiyani sizdan so'raydi.
2. OTP: HMAC bilan saqlash, TTL, urinishlar soni, qayta yuborish oralig'i, telefon va IP limitlari. Raqam ro'yxatda bor-yo'qligi bilinmaydi.
3. Test rejimida SMS yuborilmaydi. Production'da test rejimi yoqilsa, ilova ishga tushmaydi.

### 4.39. `/rassilka`

1. Admin xabarni avval test guruhiga yuboradi, keyin ikki marta tasdiqlaydi. Qabul qiluvchilar ro'yxati shu paytdagi holatda olinadi.
2. Yagona worker rasmiy FAQ limitlari bo'yicha yuboradi va `retry_after` ga amal qiladi. Botni bloklaganlar belgilanadi.
3. Pauza va davom ettirish ishlaydi, qayta ishga tushganda ham bir odamga ikki marta yuborilmaydi. Oxirida adminga hisobot keladi.

### 4.40. `/hujjat-yarat`

1. Shablon alohida faylda. Kirill va `oʻ`/`gʻ` harflarini qo'llaydigan shrift loyiha ichida, litsenziyasi bilan.
2. Summa so'z bilan uz va ru tillarida: rod va kelishik qoidalari, test jadvali.
3. Faktura raqami takrorlanmaydi, berilgan hujjat o'zgarmaydi. Excel `admin-panel/eksport.md` himoyasidan foydalanadi.
4. PDF fiskal chek ham, rasmiy elektron hisob-faktura ham emas: bu sizga aytiladi.

### 4.41. `/xarita`

1. Yandex yoki Google. Koordinata tartibi, til va kalit cheklovi rasmiy hujjatdan olinadi: Yandex Geocoder `longlat` tartibida ishlaydi.
2. Masofa haversine bilan, ko'p nuqtada bounding box bilan. Geocoding server proksisi orqali, kalit yashirin.
3. Botda joylashuv tugmasi (faqat shaxsiy chatda ishlaydi) va matnli muqobil. Web'da geolokatsiya xatolari va muqobil yo'l.

### 4.42. `/fayl-yuklash`

1. Hajm nginx va ilovada cheklanadi. Tur magic baytlar bo'yicha allowlist'dan tekshiriladi, SVG taqiqlanadi.
2. Fayl nomi uuid bilan beriladi. Rasm EXIF va GPS'siz qayta kodlanadi, juda katta rasm rad etiladi.
3. Shaxsiy fayl `X-Accel-Redirect` yoki presigned URL orqali, egasi tekshirilib beriladi. Eski fayllar `/cron` bilan tozalanadi, avval dry-run.

### 4.43. `/realtime`

1. Avval SSE yoki polling yetarlimi, so'raydi.
2. Auth: cookie va `Origin` tekshiruvi yoki bir martalik tiket. Har xona uchun ruxsat.
3. Bir nechta worker uchun Redis pub/sub yoki channels-redis. Klient backoff bilan qayta ulanadi va o'tkazib yuborgan xabarlarni REST orqali oladi.
4. nginx `Upgrade` bloki. Umumiy serverda `map` oldindan tekshiriladi.

### 4.44. `/kesh`

1. Kesh faqat `/tezlik` o'lchovidan keyin qo'shiladi. O'lchov bo'lmasa, skill to'xtaydi.
2. Cache-aside: TTL va jitter, `on_commit` dan keyin invalidatsiya, stampede qulfi. Redis ishlamasa, ma'lumot bazadan o'qiladi.
3. Rate limit va sessiyalar ham shu skill orqali qo'shiladi. Natija OLDIN/KEYIN jadvali bilan beriladi.

### 4.45. `/analitika`

1. Metrika: `defer: true` va har marshrutda `hit`. GA4: enhanced measurement'da history hodisalari.
2. Hisoblagich faqat production build'da yuklanadi. URL'lar tozalanadi, shaxsiy ma'lumot yuborilmaydi, Webvisor standart holatda o'chiq.
3. Bot: matnsiz hodisalar jadvali, DAU/WAU/MAU, retention, voronka va `/stats`.

### 4.46. `/dars`

1. Mavzu, sinf va davomiylikni so'raydi, qisqa rejani tasdiqlatadi.
2. `~/darslar/<sinf>-sinf/<mavzu>.md` ga o'qituvchi rejasi, metodichka, 3 darajali mashqlar va uyga vazifani yozadi. Javoblar alohida `<mavzu>-javoblar.md` faylida.
3. Daqiqalar yig'indisini tekshiradi va kodli javoblarni ishga tushirib ko'radi. Git va `docs/` ishlatilmaydi.

### 4.47. `/tenant-tekshir`

Multi-tenant (SaaS) loyihada A mijoz B mijozning ma'lumotini ko'ra olmasligini tekshiradi.

1. Profilni o'qiydi. `Multi-tenant: ha` yo'q bo'lsa, belgilarini qidiradi va sizdan so'raydi.
2. Barcha kirish nuqtalarini topadi: endpoint'lar, bot handler'lari va FSM qadamlari, WebSocket, fon vazifalar, webhook'lar, eksport va fayl berish.
3. Har biri uchun jadval tuzadi: tenant qayerdan olinadi, egasi tekshiriladimi, yozishda tenant qayerdan qo'yiladi. Har qator `fayl:qator` va MT ID bilan.
4. RLS'ni tekshiradi: migratsiyalardagi `ENABLE`, `FORCE` va siyosatlar, ilova roli superuser emasligi, kontekst `set_config(..., true)` bilan o'rnatilishi.
5. Ruxsat bilan har kirish nuqtasiga "A foydalanuvchi B ma'lumotini so'raydi → rad" testini, ro'yxat testlarini, RLS testini va qamrov testini yozadi. Qamrov testi yangi endpoint testsiz qolsa, o'zi yiqiladi.
6. Yiqilgan test teshikni ko'rsatadi. U ruxsat bilan `xfail(strict=True, reason="T-00N")` bo'lib commit qilinadi. Natija `docs/TENANT.md` ga yoziladi, tuzatish esa `/xato T-00N` bilan.

Misol: `/tenant-tekshir`

### 4.48. `/go-servis`

Kichik Go servis yoki mijoz serverida ishlaydigan agent quradi (`shablonlar/go.md`).

1. Skeletni tekshiradi (`/yangi-loyiha go` yoki monorepo'dagi agent qismi) va turini so'raydi: servis yoki agent.
2. Talablarni bitta xabarda so'raydi: aloqa, amallar ro'yxati, platformalar, konfiguratsiya, o'z-o'zini yangilash.
3. Go versiyasi, golangci-lint va systemd direktivalarini rasmiy hujjatdan o'qiydi, plan mode'da reja tuzadi.
4. Asos: `cmd/`, `internal/`, config, `slog`, muloyim to'xtash, versiya, `Makefile`, `.golangci.yml`.
5. Agent uchun majburiy: faqat whitelist amallar (ixtiyoriy shell yo'q), Ed25519 bilan imzolangan buyruqlar (nonce, muddat, agent ID), imzolangan yangilanishlar (versiya pasaymaydi, atomik almashtirish, bosqichma-bosqich) va aloqa uzilganda yangi amal bajarilmaydi.
6. Build: `CGO_ENABLED=0`, linux amd64 va arm64, `SHA256SUMS`. Huquqlari cheklangan systemd unit va `docs/DEPLOY.md` dagi buyruqlar. Ularni serverda siz bajarasiz.

Misol: `/go-servis agent`

### 4.49. `/backup`

PostgreSQL va media fayllar uchun shifrlangan avtomatik backup'ni sozlaydi (`umumiy/backup.md`).

1. Loyihani o'qiydi va hozirgi holatni B-01–B-08 bo'yicha baholaydi. Eski ochiq cron qatori bo'lsa, uni ko'rsatadi.
2. Bitta xabarda so'raydi: tashqi joy, saqlash muddati, vaqt, media, maxfiy kalit kimda, kuzatuv.
3. Variantni tanlatadi: age + rclone (standart, server faqat shifrlaydi), gpg yoki restic. Hujjatlarni rasmiy manbadan o'qiydi.
4. Loyihaga `deploy/backup/backup.sh` (pg_dump + media → age → rclone, `rclone check`, kunlik/haftalik/oylik muddat, manifest va SHA-256, qulf, heartbeat va Telegram xato xabari), `tiklash-sinov.sh` va systemd timer'ni yozadi.
5. Ruxsat bilan lokal sinov o'tkazadi: dev bazasi va vaqtinchalik sinov kaliti bilan.
6. `docs/DEPLOY.md` ga "Backup" bo'limini yozadi: o'rnatish qadamlari (ularni serverda siz bajarasiz) va oylik tiklash sinovi.

`/backup sinov`: tiklash sinovi buyrug'ini beradi. Uni o'z terminalingizda ishga tushirasiz, chunki maxfiy kalit faqat sizda. Natijani joylaysiz, skill sanasini hujjatga yozadi. Sinov production serverda hech qachon o'tkazilmaydi.

### 4.50. `/reliz`

1. Oxirgi tag'dan beri commit'lar bo'yicha semver versiyani taklif qiladi: `feat` — minor, `fix` — patch, `!` yoki `BREAKING CHANGE` — major.
2. Lint, testlar va maxfiy ma'lumot tekshiruvi. O'z-o'zini yangilaydigan agentda R-01–R-05 tekshiriladi: imzo, versiya pasaymasligi, atomik almashtirish. Bittasi yo'q bo'lsa, reliz to'xtaydi.
3. `chore/reliz-v<versiya>` branch'ida versiya fayllari va CHANGELOG yozuvi commit qilinadi.
4. Binar bo'lsa: build, `SHA256SUMS`, imzo buyrug'i (uni siz bajarasiz, maxfiy kalit sizda) va ochiq kalit bilan tekshiruv. Format `/go-servis` agenti bilan bir xil (Ed25519, `cmd/imzo`).
5. Agent bo'lsa: imzolangan `manifest.json` va bosqichlar (5% → 25% → 100%), to'xtatish va orqaga qaytarish.
6. Merge, tag, tag push va GitHub Release buyruqlarini sizga beradi.

---

## 5. Subagent: `tekshiruvchi`

- **Fayl:** `claude-tizim/agents/tekshiruvchi.md`. Claude Code uni `~/.claude/agents/` symlink'i orqali o'qiydi.
- **Tool'lar:** faqat `Read`, `Grep`, `Glob`, ya'ni fayl o'zgartira olmaydi va buyruqni ishga tushira olmaydi. Model asosiy sessiyadan olinadi (`model: inherit`).
- **Qanday o'qiydi:** har bir faylni oxirgi qatorigacha, katta fayllarni bo'laklab o'qiydi.
- **Nimani tekshiradi:** xavfsizlik (injection, XSS, kodga yozilgan kalit, IDOR, CSRF, CORS, fayl yuklash), mantiqiy xatolar, async, baza (jumladan N+1), unumdorlik, konfiguratsiya, testlar, sifat (jumladan o'lik kod) va foydalanuvchiga chiqadigan matnlardagi imlo.
- **Javob formati:** boshida `## O'qilgan fayllar` ro'yxati (`[x] yo'l (N/N)`). Keyin har bir topilma qat'iy blok ko'rinishida: daraja, fayl va qator, tur, sabab, yechim, ishonch darajasi. Maxfiy qiymatlar `***` bilan yashiriladi.
- **Kim chaqiradi:** odatda `/tahlil`. Uni to'g'ridan-to'g'ri chaqirish ham mumkin: `tekshiruvchi subagent'i bilan src/auth/ ni tekshir`.

> 💡 Subagent'lar o'z kontekstida ishlaydi. Shuning uchun katta loyihani tekshirish asosiy suhbat kontekstini to'ldirib yubormaydi ([Claude Code: best practices](https://code.claude.com/docs/en/best-practices)).

---

## 6. Himoya va formatlash: hook'lar va ruxsat qoidalari

### 6.1. `pre-himoya.py` (`PreToolUse`)

Bu hook Edit, Write, NotebookEdit, Bash, Read va Grep tool'lari bajarilishidan **oldin** ishlaydi (Read va Grep'da faqat maxfiy fayl yo'li tekshiriladi). Amalni bloklasa, `exit 2` qaytaradi va sababini Claude'ga yozadi ([Claude Code: hooks](https://code.claude.com/docs/en/hooks)). Skript topilmasa nima bo'lishi [6.5-bo'limda](#65-hook-skripti-topilmasa) yozilgan.

| Bloklanadi                                                                                                                        | Bloklanmaydi                                                     |
| --------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------- |
| `.env`, `.env.*`, `*.env`, `.envrc` ni Edit, Write yoki NotebookEdit bilan o'zgartirish                                                     | `.env.example` (tahrirlash va yozish mumkin)                     |
| Bash orqali `.env` ga yozish: `>`, `>>`, `tee`, `sed -i`, `cp`/`mv` manzili, `rm`, `touch`, `git restore`/`checkout`              | `.env.example` ni o'qish; `ls .env`, `git check-ignore .env`, `git check-ignore -v --no-index .env`, `git log --name-only -- .env`, `git log --name-only -- .env ':!*.env.example'`; naqsh sifatida `grep '\.env' .gitignore`; `git rm --cached .env` (faylni faqat indeksdan chiqaradi) |
| Maxfiy fayllarni Bash, Read va Grep orqali o'qish (`.env`, `.env.*`, `*.env`, `.envrc`, `*.pem`, `*.key`, `~/.ssh/` va 6.3 dagi boshqa kalit va kredensial fayllari) va maxfiy qiymat chiqaradigan buyruqlar (`gh auth token`, `rclone config show`, `kubectl config view --raw`): `cat`, `head`, `grep`, `sed`, `awk`, `source`/`.`, `< fayl`, `cp`/`scp`/`ln` manbasi, `tar`, `curl -F @fayl`, `git show rev:.env`, `git log -p`/`diff` dagi fayl, `python3 -c "open('.env')"`, `bash <<EOF` ichidagi buyruqlar | `cat .env.example` |
| `rm -rf` va uning variantlari: `-fr`, `-r -f`, `-Rf`, `--recursive --force`, `sudo rm`, `bash -c '...'`, `$(...)`, `xargs rm -rf` | `rm fayl`, `rm -r papka`, `rm -i`, matn ichidagi `echo 'rm -rf'` |
| `main` yoki `master` da `git commit`, `merge`, `rebase`, `cherry-pick`, `revert`, `am`                                            | Boshqa branch'larda bu buyruqlarning hammasi                     |
| Har qanday `git push`: `-u origin feat/x`, `--force`, `--force-with-lease`, `--tags`, `bash -c '...'` ichida | `git stash push`, matndagi `echo 'git push'` |
| `git reset --hard`, `git branch -D` (`-d -f`, `--delete --force`), `git clean -f` (`-fd`, `-xdf`), `git filter-branch`, `git filter-repo`, `git update-ref -d`, `git rebase <upstream> main`; qisqartmalar (`--ha`, `--forc`) ham | `reset --soft`, `reset --keep`, `branch -d`, `clean -n`, `rebase main` (feature branch'da), `update-ref` (`-d` siz) |
| `git restore .` va `git checkout -- .`, `git checkout/switch -f`, `git stash drop/clear`; `main` ni qayta yozish: `branch -f/-M/-C main`, `checkout -B main`, `switch -C main`, `update-ref refs/heads/main` | `restore --staged .`, `restore fayl`, `stash pop/list`, `branch -f feat/x`, `branch -m` |
| `git -c alias.*`, `core.pager`, `core.sshCommand` va boshqa xavfsiz bo'lmagan kalitlar, `--config-env`; `git switch main && git merge ...` (bitta buyruqda) | `git -c user.name=... -c color.ui=never ...`, `git switch -c feat/y && git commit` |
| `git config KALIT QIYMAT` (`set`, `--add`, `--unset`, `-e`), `.git/config` va `~/.claude.json` ga yozish (Edit/Write ham) | `git config --get`, `git config --list`, `cat .git/config` |
| `GIT_SSH_COMMAND=... git fetch`, `GIT_DIR=... git commit`, `GIT_CONFIG_*`, `GIT_PAGER`, `GIT_EDITOR` va shu turdagi o'zgaruvchilar (`env`, `export` bilan ham) | `GIT_EDITOR=true git rebase --continue`, `GIT_PAGER=cat git log`, `GIT_TRACE=1` |
| Boshqa loyiha sessiyasidan jonli tizim fayllariga yozish (Edit/Write va Bash): `hooks/`, `skills/`, `umumiy/`, `agents/`, `shablonlar/`, `CLAUDE.md`, `settings.tizim.json`, `ornatish.sh`, `tizim.sh`, `zaxira.sh` (`~/.claude/...` symlink'lari orqali ham) | claude-tizim sessiyasidan tahrirlash; istalgan joydan o'qish va nusxa olish; boshqa loyihaning o'z `CLAUDE.md` va `skills/` i |
| Bash orqali `.claude/settings*.json`, `~/.claude/settings*.json`, `~/.ssh`, `~/.aws` va boshqa maxfiy papkalarga yozish (`>`, `tee`, `cp`, `install`, `sed -i`, `mkdir` ...) | `install ... .git/hooks/pre-commit` (`/yangi-loyiha`), sozlamalarni o'qish |
| Boshqa loyiha sessiyasidan `~/.claude/skills/`, `~/.claude/commands/`, `~/.claude/agents/` da yangi fayl yoki papka, `~/.claude/CLAUDE.md`, `~/.claude/settings*.json` (Edit/Write, `mkdir`, `cp`, `ln`, `mv`, `>`, `git clone`, `curl -o`, `wget`) | claude-tizim sessiyasidan; `~/.claude/plans/`, `projects/`, `todos/`; loyihaning o'z `.claude/commands/` i |
| Maxfiy ma'lumotli `git commit`: token, parol, kalit, paroli bor ulanish satri, `.env` faylining o'zi. Shu buyruqdagi `git add` va `commit -a` ham hisobga olinadi | Bo'sh va namunaviy qiymatlar (`<parol>`, `${VAR}`, `change_me`), `.env.example` andozalari |
| `ornatish.sh` va `zaxira.sh` (`--dry-run` bilan ham), `tizim saqla`, `tizim yangila`, `tizim zaxira`: Claude ularni hech qaysi sessiyadan ishga tushirmaydi | Shu buyruqlarni o'z terminalingizda bajarish; `tizim tekshir`, `tizim holat` |
| `.git/hooks/` dagi fayllarni Edit yoki Write bilan o'zgartirish | Bash'da `install -m 755 ... .git/hooks/pre-commit` (`/yangi-loyiha`) |
| —                                                                                                                                 | Hali birorta commit'i yo'q yangi repodagi birinchi commit        |

Git buyrug'i bloklanganda xabarda "bu buyruqni o'zing bajar: `<buyruq>` (papka: ...)" bo'ladi: Claude shu buyruqni sizga beradi. Qoidalar ro'yxati: `umumiy/git.md`, 7-bo'lim.

Bloklangan amal transkriptda `PreToolUse:Bash hook error: ... Bloklandi (pre-himoya hook): ...` ko'rinishida chiqadi. Bu xato emas, hook'ning odatdagi bloklash xabari. Claude sababni o'qiydi va boshqa yo'l taklif qiladi yoki sizdan buyruqni o'zingiz bajarishingizni so'raydi.

### 6.2. `post-format.py` (`PostToolUse`)

Bu hook Edit va Write'dan **keyin** ishlaydi va hech qachon ishni to'xtatmaydi: doim `exit 0` qaytaradi.

| Kengaytma                                    | Vositalar                           |
| -------------------------------------------- | ----------------------------------- |
| `.py`                                        | `ruff format` + `ruff check --fix`  |
| `.js`, `.jsx`, `.ts`, `.tsx`, `.mjs`, `.cjs` | `prettier --write` + `eslint --fix` |
| `.css`, `.html`                              | `prettier --write`                  |
| `.php`                                       | `php-cs-fixer fix` + `php -l`       |
| `.go`                                        | `gofmt -w` (yuqori papkada `go.mod` bo'lsa) |

**Vosita qachon ishlaydi ("tanlash" qoidasi):**

- Faylni qayta yozadigan vosita faqat loyiha uni **tanlagan** bo'lsa ishga tushadi. Tanlagan degani: loyihada vositaning config fayli bor (`ruff.toml`, `[tool.ruff]`, `.prettierrc`, `eslint.config.*`, `.php-cs-fixer.php`) yoki vosita loyihaning o'zida o'rnatilgan (`.venv/bin`, `node_modules/.bin`, `vendor/bin`).
- Bu qoida bo'lmasa, global o'rnatilgan prettier yoki ruff eski mijoz kodini standart sozlamalar bilan butunlay qayta formatlab yuborardi.
- ESLint qo'shimcha ravishda config faylini talab qiladi.
- `php -l` faylni o'zgartirmaydi, shuning uchun `php` o'rnatilgan bo'lsa doim ishlaydi.

**Ishonch belgisi (begona loyiha kodi bajarilmaydi):**

- Loyiha ichidagi vositalar (`.venv/bin`, `node_modules/.bin`, `vendor/bin`), prettier, eslint va php-cs-fixer repo'dagi config va plaginlarni kod sifatida yuklaydi. Begona (`/qabul`) loyihada bu repo muallifining kodini bajarish demak.
- Shuning uchun ular faqat loyiha `.git/config` ida `tizim.formatter = ishonchli` bo'lsa ishlaydi. Belgini o'zingiz qo'yasiz: `git config tizim.formatter ishonchli`. U clone bilan kelmaydi, Claude esa `.git/config` ga yoza olmaydi (`pre-himoya`). `/yangi-loyiha` buyruqni hisobotda ko'rsatadi.
- Belgisiz ham ishlaydi: global `ruff` (TOML config kod emas), `gofmt`, `php -l`. Qolganlari o'tkazib yuborilganda hook Claude'ga `additionalContext` bilan aytadi.
- Begona loyihaga belgini kod ko'rib chiqilgandan keyin qo'ying. Test: `hooks/test_post_format.py`.

**Boshqa qoidalar:**

- Vosita topilmasa, hook jim o'tib ketadi.
- `node_modules`, `vendor`, `.venv`, `dist`, `build` va `.git` ichidagi fayllar o'tkazib yuboriladi.
- Avtomatik tuzatib bo'lmagan lint xatolari Claude'ga `additionalContext` bo'lib qaytadi va Claude ularni tuzatadi ([Claude Code: hooks](https://code.claude.com/docs/en/hooks)).

### 6.3. `permissions.deny` (ikkinchi qatlam)

```json
"permissions": {
	"deny": ["Edit(.env)", "Edit(.env.*)", "Edit(*.env)", "Edit(!.env.example)", "Edit(.envrc)",
	         "Read(.env)", "Read(.env.*)", "Read(*.env)", "Read(!.env.example)", "Read(.envrc)",
	         "Read(*.pem)", "Read(*.key)", "Read(~/.ssh/**)", "Read(//**/*.pem)", "Read(//**/*.key)",
	         "Read(//**/*.p12)", "Read(//**/*.pfx)", "Read(//**/*.jks)", "Read(//**/*.keystore)",
	         "Read(//**/id_rsa*)", "Read(//**/id_ed25519*)", "Read(//**/.pgpass)", "Read(//**/.netrc)",
	         "Read(//**/.pypirc)", "Read(~/.npmrc)", "Read(~/.aws/**)", "Read(~/.kube/config)",
	         "Read(~/.docker/config.json)", "Read(~/.config/rclone/rclone.conf)", "Read(~/.config/age/**)",
	         "Read(~/.gnupg/**)", "Read(~/maxfiy/**)", "Read(//**/credentials.json)",
	         "Read(//**/service-account*.json)", "Read(//**/secrets.yml)", "Read(//**/secrets.yaml)",
	         "Read(//**/*.tfvars)", "Read(//**/terraform.tfstate*)"]
}
```

- `Edit` qoidalari fayllarni tahrirlaydigan barcha o'rnatilgan tool'larga va Bash'dagi `> fayl` kabi yo'naltirishlarga qo'llanadi ([Claude Code: permissions](https://code.claude.com/docs/en/permissions)).
- Oxiridagi `!` qoidasi `.env.example` ni istisno qiladi. U o'zidan oldingi qoidalardan keyin turishi kerak.
- `Read` qoidalari Read, Grep va Glob tool'lariga, Bash'dagi taniqli o'qish buyruqlariga (`cat`, `head`, `sed`) qo'llanadi, shu yo'lda Edit va Write'ni ham bloklaydi ([Claude Code: permissions](https://code.claude.com/docs/en/permissions)). Bash'dagi qolgan yo'llarni `pre-himoya.py` ushlaydi. Ikkalasi ham ushlamaydigan yo'l: skript ichida ochiladigan fayl (`python3 x.py`, dotenv).
- Nisbiy naqshlar (`Read(.env)`) faqat joriy loyiha papkasiga tegishli. Kalit va kredensial fayllari uchun butun fayl tizimiga tegishli `//**/` qoidalari bor. Ro'yxat `pre-himoya.py` dagi `MAXFIY_*` o'zgarmaslari bilan bir xil: ro'yxat o'zgarsa, ikkala joy birga yangilanadi. `.env` uchun mutlaq qoida yo'q: sinovda `Read(!//**/.env.example)` istisnosi ishlamadi va `.env.example` hamma joyda bloklandi. Loyihadan tashqaridagi `.env` va kalit fayllarini Read, Grep va Bash orqali o'qishni `pre-himoya.py` ushlaydi (matcher'da `Read|Grep` bor), `deny` qoidalari esa faqat joriy papka va uning ichini yopadi.
- Sinovda `.env` ga yozish urinishini birinchi bo'lib aynan shu qoida to'xtatdi, hook'dan oldin. Demak ikkala qatlam ham ishlaydi.
- Qoidalar repo'dagi `settings.tizim.json` da turadi. `settings.json` ga ular `ornatish.sh` orqali o'tadi ([README, 2-bo'lim](../README.md#2-ornatish)).

### 6.4. Cheklovlar

- **Hook buyruq matnini tekshiradi.** Bajarilganda hisoblanadigan nom (`f=.env; cat $f`) va skript ichida ochiladigan fayl (`python3 x.py`) ni u ushlamaydi: fayl nomi buyruq matnida yo'q. To'liq ro'yxat: [README, 3.5](../README.md#35-hook-nimani-toxtata-olmaydi). `python3 -c "open('.env','w')"` kabi matnda nomi bor buyruqni esa bloklaydi ([Claude Code: permissions](https://code.claude.com/docs/en/permissions)).
- **Bash orqali o'zgargan fayllarda `PostToolUse` ishlamaydi**, shuning uchun bunday fayllar formatlanmaydi ([Claude Code: hooks](https://code.claude.com/docs/en/hooks)).
- **Papkaga ishonch kerak.** Interaktiv sessiyada hook'lar papkaga ishonch oynasi qabul qilingandan keyingina ishlaydi ([Claude Code: hooks](https://code.claude.com/docs/en/hooks)).
- **Hook'lar faqat Claude'ning tool chaqiruvlariga ta'sir qiladi.** O'zingizning terminalingizda bajargan `git merge`, `git push`, `rm -rf` va boshqa buyruqlar bloklanmaydi. Git alias (`git p`) yoki skript ichidagi `git push` ni hook ko'rmaydi. Terminaldagi commit'lardagi maxfiy ma'lumotni faqat loyihadagi git pre-commit hook tekshiradi. Uni `/yangi-loyiha` o'rnatadi, tayyor repo'ga o'rnatish [README, 3.4](../README.md#34-terminaldagi-commitlar-git-pre-commit-hook) da.
- **Maxfiy ma'lumot tekshiruvi ham buyruq matniga qaraydi.** Fayl commit bilan bitta buyruqda yaratilsa (`echo ... > f && git add f && git commit`) yoki commit skript ichida bo'lsa (`bash commit.sh`), PreToolUse uni ko'rmaydi. Bunday commit'ni git pre-commit hook ushlaydi.

### 6.5. Hook skripti topilmasa

- `pre-himoya.py` topilmasa, Claude'ning **barcha** Edit, Write, NotebookEdit, Bash, Read va Grep chaqiruvlari bloklanadi. Xabarda nima qilish kerakligi yozilgan. Himoya jimgina o'chib qolmasligi uchun shunday qilingan.
- `post-format.py` topilmasa, faqat ogohlantirish chiqadi va ish davom etadi.
- Hook buyrug'i qanday tuzilgani: [README, 1.2](../README.md#12-hook-buyrugi-qanday-tuzilgan). Tuzatish: [README, 6.1](../README.md#61-pre-himoya-hook-skripti-topilmadi-va-hamma-narsa-bloklangan).

---

## 7. Kerakli dasturlar

Tizim Ubuntu'da ishlaydi. Kompyuterda qaysi dasturlar borligini tekshirish:

```bash
for t in git python3 uv node npm ruff prettier eslint php composer php-cs-fixer docker psql pg_dump go gofmt golangci-lint shellcheck age rclone; do printf '%-13s %s\n' "$t" "$(command -v "$t" || echo "yo'q")"; done
```

- **Majburiy:** `git`, `python3` (3.9+: hook'lar `str.removeprefix` ishlatadi). Hook'lar va skill'lar ularsiz ishlamaydi.
- **Loyiha turiga qarab:** `uv` (Python), `node` va `npm`, `php`, `docker` va `docker compose`, `psql` va `pg_dump` (`/migratsiya`, backup), `go` va `gofmt` (`/go-servis`, gofmt hook'i), `golangci-lint` (Go lint), `shellcheck` (`/backup` skriptlari).
- **Backup uchun:** `age` lokal kompyuterda (kalit yaratish va tiklash sinovi) va serverda (shifrlash), `rclone` serverda va tiklash sinovi uchun lokal kompyuterda. Ularni serverda siz o'rnatasiz.
- **Formatter'lar:** global o'rnatish shart emas. `post-format` hook ularni loyiha ichidan (`.venv/bin`, `node_modules/.bin`, `vendor/bin`) topadi, loyihada ishonch belgisi bo'lsa ([6.2-bo'lim](#62-post-formatpy-posttooluse)): `git config tizim.formatter ishonchli`.

| Tur       | O'rnatish buyruqlari (loyiha ichida)                                                                                                                                                |
| --------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `sayt`    | `npm init -y`, `npm i -D prettier eslint @eslint/js globals`. PHP bo'lsa: `sudo apt-get install php-cli composer`, `composer require --dev friendsofphp/php-cs-fixer`               |
| `tg-bot`  | `uv init --bare`, `uv add --dev ruff pytest pytest-asyncio`                                                                                                                         |
| `web-app` | `cd backend && uv init --bare && uv add --dev ruff pytest pytest-asyncio httpx`. Frontend uchun `frontend/` ichida: `npm i -D prettier eslint @eslint/js globals typescript-eslint` |
| `node`    | `npm init -y`, `npm pkg set type=module` (shablon ES modules talab qiladi, `npm init` esa `type` yozmaydi yoki `commonjs` yozadi), `npm i -D prettier eslint @eslint/js globals typescript-eslint typescript` |
| `go`      | `go mod init <modul yo'li>`. golangci-lint rasmiy usul bilan: https://golangci-lint.run/                                                                                              |
| `monorepo` | har qism o'z papkasida, o'z turidagi buyruqlar bilan                                                                                                                                 |

- Vositalarni har bir loyihaga alohida o'rnatgan ma'qul. Shunda hook ularni loyiha ichidan topadi va versiyalar loyihadan loyihaga aralashmaydi.
- **Kerak:** sandbox uchun `bubblewrap` va `socat` (`sudo apt-get install bubblewrap socat`). `ornatish.sh` ularsiz to'xtaydi. Sozlama va sinov: [README, 2.1](../README.md#21-sandbox).

---

## 8. Yangi loyihada ishlash

1. **Papka oching.** Loyihalar `~/projects/<nom>` ichida turadi:
   ```bash
   mkdir -p ~/projects/dokon-bot && cd ~/projects/dokon-bot
   claude
   ```
   Papkaga ishonch oynasi chiqadi, uni qabul qiling.
2. **Skelet yarating:** `/yangi-loyiha tg-bot dokon-bot`. Tavsifni yozing va fayllar ro'yxatini tasdiqlang. Boshlang'ich commit'ga ham ruxsat bering.
3. **Claude Code'ni qayta oching** (`/exit`, keyin `claude`). Shablon importi uchun tasdiqlash oynasi chiqadi, uni **qabul qiling**. `/context` yozib, **Memory files** ro'yxatida `~/.claude/CLAUDE.md`, loyiha `CLAUDE.md` fayli va `tg-bot.md` borligini tekshiring.
4. **`.env` faylini yarating** va qiymatlarni o'zingiz yozing: `cp .env.example .env`. Claude bu faylni tahrirlay olmaydi.
5. **Dev vositalarni o'rnating** ([7-bo'lim](#7-kerakli-dasturlar)) va loyiha papkasida ishonch belgisini qo'ying: `git config tizim.formatter ishonchli` ([6.2-bo'lim](#62-post-formatpy-posttooluse)). Formatter config'lari tayyor, belgi bilan formatlash va lint darhol ishlay boshlaydi. Belgisiz `post-format` loyiha ichidagi ruff, prettier va eslint'ni o'tkazib yuboradi.
6. **Botni yoki saytni qurishni boshlang:** `/yangi-bot` yoki `/yangi-sayt`. Skill talablarni bitta xabarda so'raydi, rejani tasdiqlatadi va funksiyalarni birma-bir quradi. Alohida vazifani oddiy so'rov bilan ham berish mumkin, masalan:
   ```text
   aiogram 3 bilan /start buyrug'iga javob beradigan bot skeletini shablondagi tuzilma bo'yicha yarat. Kerakli kutubxonalarni avval menga ayt.
   ```
   Claude `feat/...` branch'ini ochadi. Vazifa katta bo'lgani uchun avval plan mode'da reja tuzib, tasdiqingizni kutadi.
7. **Vazifani yoping:** `/yakunla`. Hisobotni o'qing va commit'ga ruxsat bering.
8. **Merge qiling** o'z terminalingizda:
   ```bash
   git switch main && git merge --no-ff --no-edit feat/start
   ```

**Monorepo** (masalan, backend + bot + webapp + agent):

1. `/yangi-loyiha monorepo <nom>`: qismlarni va papka nomlarini tanlaysiz. Root'da profil va `docs/` yaratiladi, `PROJECT_MAP.md` indeksida "Qismlar" jadvali bo'ladi. Har qism papkasida o'z shablonini import qiladigan `CLAUDE.md` turadi.
2. Qismlarni alohida qurasiz: backend va webapp uchun `/yangi-sayt`, bot uchun `/yangi-bot` (SaaS bo'lsa `multibot`), agent uchun `/go-servis`.
3. `/yakunla`, `/mavjud-*` va `/ci` faqat o'zgargan qismlarni va ularga bog'liq qismlarni tekshiradi. Qaysi qismlar va nega tanlangani ishga tushirishdan oldin ko'rsatiladi.
4. Multi-tenant bo'lsa, deploy'dan oldin `/tenant-tekshir`, `/xavfsizlik` va `/backup`, keyin `/reliz`.

---

## 9. Tayyor loyihada ishlash

1. **Holatni saqlang.** `git status` toza bo'lsin. Loyiha git'da bo'lmasa, avval o'zingiz quyidagilarni qiling ([Claude Code: checkpointing](https://code.claude.com/docs/en/checkpointing#not-a-replacement-for-version-control)):
   - `git init -b main`;
   - `.gitignore` ni yozing ([umumiy/git.md, 8-bo'lim](../umumiy/git.md#8-gitignore)) va tekshiring: `for p in .env node_modules/x .venv/x; do git check-ignore -q --no-index "$p" || echo "ignore emas: $p"; done` (hech narsa chiqmasligi kerak: natija faqat `-q` kodidan, `-v` faqat qoidani ko'rsatadi);
   - `git add -A`, keyin `python3 ~/.claude/hooks/maxfiy-tekshir.py --hammasi`. Topilma bo'lsa, commit qilmang: faylni `git rm --cached` bilan chiqarib `.gitignore` ga yozing yoki kalitni `.env` ga ko'chiring. Terminaldagi commit'ni pre-himoya ko'rmaydi, git pre-commit hook esa hali o'rnatilmagan;
   - `git status --short` ni ko'rib, `git commit -m "chore: boshlang'ich holat"`.
2. **`claude` ni ishga tushiring.** `docs/AUDIT.md` yo'qligi uchun Claude `/tahlil` ni taklif qiladi, lekin o'zi boshlamaydi. Loyiha boshqa dasturchidan qabul qilingan bo'lsa, auditdan oldin `/qabul` ni ishga tushiring: u stek, ishga tushirish natijasi va xavflarni beradi hamda mijozga holat xabarini tayyorlaydi.
3. **Auditni boshlang.** `Shift+Tab` bilan `⏸ plan mode on` holatiga o'ting va `/tahlil` yozing. Katta loyihada uni qismlab ishga tushirish mumkin: `/tahlil backend/`.
4. **Rejani ko'rib chiqing.** Unda topilmalar soni va 🔴, 🟡 ro'yxati bo'ladi. Rejani tasdiqlang, shundan keyin `docs/AUDIT.md` yoziladi.
5. **Nimani tuzatishni tanlang.** Claude tayyor buyruqni ko'rsatadi, masalan `/tuzat kritik`. Uni yozing.
6. **Guruhlarni tasdiqlang.** Har bir guruh `fix/audit-<sana>` branch'ida alohida commit bo'ladi.
7. **Natijani ko'rib chiqing va merge qiling:**
   ```bash
   git log --oneline main..fix/audit-2026-10-05
   git diff main...fix/audit-2026-10-05
   git switch main && git merge --no-ff --no-edit fix/audit-2026-10-05
   ```
8. **Keyingi o'zgarishlar** uchun `/mavjud-bot` yoki `/mavjud-sayt` dan, bitta bug uchun `/xato` dan foydalaning. Ular `docs/PROJECT_MAP.md` ni yaratadi va testlarni o'zgarishdan oldin va keyin solishtiradi.
9. **Kerak bo'lsa, `/yangi-loyiha` ni ham ishlating.** U yetishmayotgan `CLAUDE.md`, `docs/` va config fayllarini qo'shadi, mavjudlariga tegmaydi. Tayyor loyihada skill o'zi:
   - fayl yaratishdan oldin `chore/claude-tizimi` branch'ini ochadi va commit'ni o'sha branch'ga qiladi, `main` ga emas;
   - formatter config'lari haqida alohida so'raydi.

   ⚠️ Config qo'shishga rozi bo'lsangiz, Claude tahrirlagan har bir eski fayl to'liq qayta formatlanadi. Diff'lar toza bo'lishi uchun vositalar o'rnatilgach butun loyihani alohida commit'da bir marta formatlang, masalan `ruff format .` yoki `npx prettier --write .`. Keyin branch'ni ko'rib chiqib, `main` ga o'zingiz merge qiling.

---

## 10. Kundalik vazifa sikli

| Qadam | Siz                                                                                                                           | Claude                                                                                                    |
| ----- | ----------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------- |
| 1     | `git switch main && git pull`, keyin `/davom`                                                                                                 | Qayerda qoldik: ochiq ishlar va keyingi qadam                                                                                                         |
| 2     | Aniq vazifa berasiz: qaysi fayl, qanday cheklov, "tayyor" mezoni ([Claude Code: best practices](https://code.claude.com/docs/en/best-practices)) | Noaniq joyda savol beradi                                                                                 |
| 3     | —                                                                                                                             | `feat/<nom>` yoki `fix/<nom>` branch'ini ochadi                                                           |
| 4     | Katta vazifada plan mode'ga o'tasiz (`Shift+Tab`) va rejani tasdiqlaysiz                                                      | Reja tuzadi                                                                                               |
| 5     | —                                                                                                                             | Kod yozadi. Hook formatlaydi va lint qiladi, `.env` va `rm -rf` bloklanadi. Bug bo'lsa, avval test yozadi |
| 6     | `/yakunla` yozasiz                                                                                                            | Lint va test, `docs/` yangilanishi, commit xabari taklifi                                                 |
| 7     | Commit'ga ruxsat berasiz va diff'ni ko'rasiz ([Claude Code: best practices](https://code.claude.com/docs/en/best-practices))            | Commit qiladi va hisobot beradi                                                                           |
| 8     | Merge va push'ni o'zingiz qilasiz                                                                                             | —                                                                                                         |

---

## 11. Tizimni o'zgartirish

Qoida, shablon, skill yoki hook'ni o'zgartirish, yangi skill yoki loyiha turi qo'shish tartibi [README, 3-bo'lim](../README.md#3-tizimni-ozgartirish) da. Qisqacha:

- o'zgarish `~/projects/claude-skills` da, alohida branch'da qilinadi va commit qilinadi;
- yangi skill qo'shilsa yoki `settings.tizim.json` o'zgarsa, `bash ornatish.sh` ni o'z terminalingizda ishga tushirasiz (Claude uchun bloklangan);
- yangi skill'ni `/skill-yangi` bilan qo'shish qulay: u README 3.1 tartibini bajaradi va `skills/skill-yangi/tekshir.py` bilan tekshiradi;
- yon ta'sirli skill'larda `disable-model-invocation: true` qoladi: Claude ularni o'zi ishga tushirmaydi, faqat taklif qiladi;
- o'zgarishdan keyin `tizim tekshir` (`tizim.sh`): skill'lar, havolalar, `~/.claude/...` yo'llari, "`fayl.md`, N-bo'lim" havolalari, `plugin validate`, `hooks/test_pre_himoya.py` (hook regressiya testi), `hooks/test_maxfiy_tekshir.py` (maxfiy ma'lumot qidiruvi), `hooks/test_post_format.py` (formatter ishonch belgisi), `hooks/test_git_shaxs.py` (SessionStart git email ogohlantirishi), `test_tizim.py` (`tizim.sh` testi), `test_ornatish.py` (`ornatish.sh` testi, vaqtinchalik HOME va repo nusxasida), `test_andozalar.py` (andozalardagi `backup.sh` va `tiklash-sinov.sh` testi, deploy andozalari mosligi) va `test_skriptlar.py` (`tekshir.py` va `hisobla.py` testi). Birortasi yiqilsa, ❌ va exit 1. Oxirida joriy repo'dagi git email `TIZIM_GIT_EMAIL` bilan solishtiriladi: mos kelmasa ⚠️ va tuzatish buyrug'i chiqadi, lekin natija ❌ bo'lmaydi;
- `tizim holat`: repo holati, skill'lar soni, git `user.name` va `user.email`. Sessiya boshida ham `SessionStart` hook'i (`git-shaxs.py`) email'ni tekshiradi va mos kelmasa ogohlantiradi;
- `tizim` har chaqirilganda `tizim.sh` ni qayta o'qiydi, shuning uchun `tizim yangila` yoki merge'dan keyin terminalni qayta ochish yoki `source ~/.zshrc` qilish shart emas;
- xavfsizlik va multi-tenant skill'larining sifatini ataylab xato qo'yilgan alohida sinov loyihasida tekshiring. Xatolar ro'yxati (javoblar) repo'dan tashqarida saqlanadi, natija o'sha faylga yozib boriladi.

---

## 12. Muammolarni hal qilish

### Hook ishlamayapti

- `/hooks` yozing va hook to'g'ri hodisa ostida turganini tekshiring.
- Papkaga ishonch oynasi qabul qilinganini tekshiring.
- Skriptni [README, 3.3](../README.md#33-hookni-sinash-va-ochirish) dagi buyruq bilan qo'lda ishga tushiring.
- "pre-himoya hook skripti topilmadi" xabari chiqsa, symlink yoki repo'dagi `hooks/` fayli yo'qolgan. Avval `bash ornatish.sh` ni ishga tushiring ([README, 6.1](../README.md#61-pre-himoya-hook-skripti-topilmadi-va-hamma-narsa-bloklangan)).
- Batafsil logni ko'rish uchun `claude --debug` bilan ishga tushiring.

### Hook menga kerakli amalni blokladi

- Buyruqni o'zingizning terminalingizda bajaring, masalan `rm -rf node_modules`, `git push -u origin feat/x` yoki `main` ga merge. Git buyrug'ida hook xabari aniq buyruqni ko'rsatadi.
- Qoida umuman noto'g'ri bo'lsa, `pre-himoya.py` ni [README, 3-bo'lim](../README.md#3-tizimni-ozgartirish) bo'yicha o'zgartiring.

### Shablon yuklanmayapti

- `/context` dagi **Memory files** ro'yxatida shablon fayli borligini tekshiring.
- `CLAUDE.md` dagi import qatori backtick ichiga olinmaganini va alohida qatorda turganini tekshiring.
- Tashqi import oynasini rad etgan bo'lsangiz, import o'chiq qoladi ([Claude Code: memory](https://code.claude.com/docs/en/memory)).

### Skill ko'rinmayapti yoki ishlamayapti

- `/skills` yozing. Sessiya boshida mavjud bo'lmagan papka uchun `/reload-skills` dan foydalaning ([Claude Code: skills](https://code.claude.com/docs/en/skills)).
- Frontmatter xatolarini tekshiring: `claude plugin validate ~/projects/claude-skills/skills` (haqiqiy papka).
- `ls -la ~/.claude/skills/` bilan har bir skill symlink'i repo'dagi `skills/` ga ko'rsatishini tekshiring. Yangi skill ulanmagan bo'lsa, `bash ornatish.sh` ni ishga tushiring.
- Skill'larni Claude o'zi chaqirmaydi. Buyruqni o'zingiz yozishingiz kerak.

### Formatlash ishlamayapti

- Loyihada config fayl bor-yo'qligini **va** vosita o'rnatilganini tekshiring ([6.2-bo'lim](#62-post-formatpy-posttooluse)).
- Loyiha vositalari (`node_modules/.bin`, `.venv/bin`, `vendor/bin`), prettier, eslint va php-cs-fixer faqat ishonch belgisi bilan ishlaydi: `git config --local --get tizim.formatter` natijasi `ishonchli` bo'lishi kerak.
- ESLint o'z xatosi bilan tugasa (masalan, `globals` yoki `typescript-eslint` paketi yo'q), hook jim qoladi. Sababini ko'rish uchun eslint'ni qo'lda ishga tushiring: `npx eslint fayl.js`.
- Bash bilan o'zgargan fayllar formatlanmaydi ([6.4-bo'lim](#64-cheklovlar)).

### `/tahlil` `AUDIT.md` ni yozmadi

- `AUDIT.md` reja tasdiqlangandan keyingina yoziladi. Rejani tasdiqlaganingizni tekshiring.
- `tekshiruvchi` topilmasa, `/tahlil` uning o'rniga `Explore` subagent'idan foydalanadi. Ro'yxatni `ls -la ~/.claude/agents/` bilan tekshiring: unda `tekshiruvchi.md` bo'lishi kerak.

### `/tahlil` qamrovi "TO'LIQ EMAS"

- `AUDIT.md` dagi "Qamrov hisoboti" da `[~]` va `[ ]` fayllar sababi bilan yozilgan. Sabab faqat texnik bo'ladi: Read xatosi, kodlash yoki hook bloki.
- Qolganini tekshirish uchun: plan mode'da `/tahlil qolgan`. U o'sha auditni to'ldiradi, yangisini boshlamaydi.
- Fayl hook bilan bloklangan bo'lsa (masalan, maxfiy deb topilgan), u qayta urinishda ham o'qilmaydi. Fayl haqiqatan maxfiy emasligini tekshiring.

### `/tuzat` darhol to'xtadi

- `git status` da `docs/AUDIT.md` dan boshqa o'zgarish bor. Ularni avval commit qiling yoki `git stash` qiling.

### Hook maxfiy faylni o'qishni blokladi

- Bu kutilgan xulq: `.env`, kalit va kredensial fayllarini Claude o'qimaydi (6.1 va 6.3). O'zgaruvchi nomlari `.env.example` da bo'ladi.
- Qiymat haqiqatan kerak bo'lsa, buyruqni o'zingiz terminalda bajaring va natijani maxfiy qiymatlarsiz joylang.
- Naqsh noto'g'ri bloklagan bo'lsa (fayl maxfiy emas), `pre-himoya.py` dagi `MAXFIY_*` o'zgarmaslarini va `settings.tizim.json` dagi `Read` qoidalarini birga o'zgartiring.

### `.env.example` o'qilmayapti yoki tahrirlanmayapti

- `/permissions` yoki `~/.claude/settings.json` dagi `deny` ro'yxatini ko'ring. `Read(!.env.example)` va `Edit(!.env.example)` istisnolari env qoidalaridan **keyin** turishi kerak.
- `//**/.env` kabi mutlaq naqsh qo'shilgan bo'lsa, uni olib tashlang: sinovda mutlaq naqshda `!` istisnosi ishlamadi va `.env.example` hamma joyda bloklandi.
- `ornatish.sh` deny qoidalarini faqat qo'shadi. `settings.tizim.json` dan olib tashlangan qoida `settings.json` da qoladi, uni `/permissions` orqali o'zingiz o'chirasiz.

