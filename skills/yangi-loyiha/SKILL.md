---
name: yangi-loyiha
description: Yangi loyiha skeletini yaratadi. Loyiha turini so'raydi, shablon importi bilan CLAUDE.md, docs/, .gitignore, .env.example, README.md va formatter config'larini yaratadi, git'ni ishga tushiradi va maxfiy ma'lumot uchun git pre-commit hook o'rnatadi. Tayyor loyihada avval branch ochadi va config'lar haqida alohida so'raydi. Qachon: yangi loyiha boshlanganda yoki tayyor loyihaga tizim fayllari (CLAUDE.md, docs/, config'lar) kerak bo'lganda.
argument-hint: "[sayt | tg-bot | web-app | node | go | monorepo] [loyiha nomi]"
disable-model-invocation: true
allowed-tools: Read(~/.claude/umumiy/**) Read(~/.claude/shablonlar/**) Read(~/.claude/skills/yangi-sayt/**) Bash(git init *) Bash(git status *) Bash(python3 ~/.claude/hooks/git-toza.py *) Bash(git rev-parse *) Bash(git branch *) Bash(git switch *) Bash(git add *) Bash(git commit *) Bash(git config --get *) Bash(git check-ignore *) Bash(install -m 755 ${CLAUDE_SKILL_DIR}/fayllar/git-hooks/pre-commit *) Bash(mkdir *)
---

# /yangi-loyiha — loyiha skeleti

Argumentlar: $ARGUMENTS

Andozalar `${CLAUDE_SKILL_DIR}/fayllar/` papkasida, loyiha turlarining shablonlari esa `~/.claude/shablonlar/<tur>.md` da. Turlar, andozalar, formatter'lar va o'rnatish buyruqlari: [turlar.md](turlar.md).

## 1. Papkani tekshirish

- Joriy papka loyiha ildizi bo'lishi kerak. `pwd` ni va papkadagi fayllarni ko'rsat.
- Papka `~`, `~/.claude` yoki `/mnt/c/...` bo'lsa, ogohlantir: loyiha `~/projects/<nom>` kabi Linux papkasida bo'lgani ma'qul. Foydalanuvchi tasdiqlasagina davom et.
- Loyiha holatini aniqla:
  - **yangi loyiha:** papka bo'sh yoki unda kod yo'q, git'da commit ham yo'q;
  - **tayyor loyiha:** papkada kod bor yoki git'da kamida bitta commit bor (`git rev-parse --verify HEAD`).
- Tayyor loyihada faqat yetishmayotgan fayllar yaratilishini ayt va `/tahlil` ni eslat. Mavjud faylning ustidan yozma: bor fayllarni ro'yxatda "o'tkazib yuboriladi" deb belgila.

## 2. Tayyor loyihada: avval branch

Bu qadam faqat tayyor loyihada, hech qanday fayl yaratishdan oldin bajariladi. Yangi loyihada uni o'tkazib yubor.

- **Git repo yoki commit yo'q bo'lsa,** to'xta. Fayl qo'shishdan oldin mavjud kodni git'ga saqlash kerakligini tushuntir. Foydalanuvchi o'zi bajaradigan buyruqlarni ko'rsat, keyin `/yangi-loyiha` ni qayta ishga tushirishni so'ra. Pre-commit hook hali yo'q (6-bo'lim), shuning uchun tekshiruv qo'lda: `check-ignore -q` biror nom uchun 0 dan farqli kod qaytarsa (`ignore emas: <nom>` chiqadi), avval `.gitignore` to'ldiriladi (`~/.claude/umumiy/git.md`, 8-bo'lim: natija faqat `-q` kodidan, `-v` faqat qoidani ko'rsatadi); `git status` da keraksiz yoki maxfiy fayl bo'lsa yoki `maxfiy-tekshir.py` topilma bersa, commit qilinmaydi, `git reset` bilan stage bekor qilinadi:
  ```bash
  git init -b main                            # repo bo'lmasa
  for p in .env node_modules/x .venv/x __pycache__/x.pyc; do git check-ignore -q --no-index "$p" || echo "ignore emas: $p"; done  # hech narsa chiqmasligi kerak
  git add -A && git status --short            # .env, node_modules/, .venv/, baza va dump fayllari yo'qligini ko'ring
  python3 ~/.claude/hooks/maxfiy-tekshir.py && git commit -m "chore: boshlang'ich holat"
  ```
- **`python3 ~/.claude/hooks/git-toza.py` toza bo'lmasa** (sandbox placeholder'larisiz `git status --short`), o'zgarishlarni ko'rsat va AskUserQuestion bilan so'ra: "Davom et" (o'zgarishlar yangi branch'ga o'tadi, lekin commit'ga kirmaydi) yoki "To'xta".
- **`git branch --show-current` ni tekshir:**
  - `main` yoki `master` da bo'lsang, `git switch -c chore/claude-tizimi` bilan yangi branch och. Nom band bo'lsa, oxiriga `-2` qo'sh;
  - boshqa branch'da bo'lsang, AskUserQuestion bilan so'ra: "Shu branch'da davom et" yoki "`chore/claude-tizimi` ni och".

## 3. Ma'lumot so'rash

AskUserQuestion bilan argumentlarda berilmagan ma'lumotlarni so'ra:

- **Loyiha turi:** `turlar.md`, 1-bo'lim. Turlar 6 ta, AskUserQuestion esa 2–4 variant oladi: ikki bosqichda so'ra. 1-savol: `sayt`, `tg-bot`, `web-app`, "Boshqa: node, go, monorepo"; "Boshqa" tanlansa, 2-savol: `node`, `go`, `monorepo`. Tayyor loyihada turni manifest fayllardan taxmin qil va tavsiya etilgan variant sifatida o'z savolida birinchi qo'y. `monorepo` tanlansa, qismlar, papkalar va sxema egasi [monorepo-skelet.md](monorepo-skelet.md), 1-bo'lim bo'yicha so'raladi.
- **Loyiha nomi:** standart qiymati papka nomi. **PHP ishlatiladimi:** faqat `sayt` turi uchun.
- **Tavsif:** 1-2 jumla, oddiy savol bilan. Foydalanuvchi bu savolni o'tkazib yuborsa, tavsif o'rniga `(tavsif keyinroq yoziladi)` deb yoz.

### Formatter config'lari

1. **Loyihaning o'z config'larini tekshir** (`turlar.md`, 2-bo'lim). Loyihada vositaning o'z config'i bo'lsa, shu vosita uchun bizning andoza **hech qachon** qo'shilmaydi.
2. **Yangi loyihada** qolgan barcha mos config'lar so'ramasdan qo'shiladi.
3. **Tayyor loyihada** qolgan config'lar uchun AskUserQuestion bilan **alohida** so'ra. Savolda oqibatini tushuntir: config qo'shilsa, `post-format` hook shu vositani yoqadi va Claude keyin tahrirlagan har bir eski fayl to'liq qayta formatlanadi. Shuning uchun diff'lar kattalashadi.
   - Variantlar: "Qo'shma (tavsiya etiladi)" va "Hammasini qo'sh". Ba'zilarini tanlash uchun foydalanuvchi fayl nomlarini "Other" orqali yozadi.

## 4. Reja va tasdiq

Yaratiladigan va o'tkazib yuboriladigan fayllar ro'yxatini ko'rsat, keyin AskUserQuestion bilan tasdiq so'ra:

- `CLAUDE.md`, `README.md`, `.gitignore`, `.env.example`, `docs/HOLAT.md`, `docs/ARXITEKTURA.md`, `docs/QARORLAR.md`, `docs/CHANGELOG.md`;
- 3-qadamda tanlangan formatter config'lari;
- git pre-commit hook: maxfiy ma'lumot tekshiruvi (6-qadam);
- git: yangi loyihada `git init -b main` (repo bo'lmasa), tayyor loyihada 2-qadamda ochilgan branch.
- `docs/TZ.md`, `docs/TZ.ru.md` bor, kuzatilmagan va ignore qilinmagan bo'lsa (`/tz` repo yo'q paytda commit qilmaydi): ular ham shu commit'ga, alohida band bilan tasdiqlanadi. Aks holda ular untracked qoladi va keyingi skill'lar `git status` toza emas deb to'xtaydi.

## 5. Yaratish

Har bir andozani o'qi, o'rinbosarlarni almashtir va faylni yoz. Andozalar va o'rinbosarlar: `turlar.md`, 3-bo'lim. **Tayyor loyihada** docs andozalaridagi yangi loyiha matni ("skelet yaratildi, kod hali yozilmagan", "Hali yo'q", "Deploy: hali sozlanmagan") yolg'on holat bo'ladi: ular "aniqlanmadi, `/qabul` yoki `/tahlil` dan keyin to'ldiriladi" bilan, manifestdan aniq bo'lsa qisqa holat bilan (stek, kirish nuqtasi) almashtiriladi; CHANGELOG yozuvi "Claude ish tizimi fayllari qo'shildi". `CLAUDE.md` dagi import qatori `@~/.claude/shablonlar/<tur>.md` alohida qatorda turishi va backtick ichiga olinmasligi kerak, aks holda import ishlamaydi.

**`.gitignore` allaqachon bo'lsa** (masalan, uni `/baho` bitta qator bilan yaratgan bo'lsa): uni tanlangan turning `.gitignore` andozasi bilan solishtir. Andozadagi, faylda yo'q qatorlar (izoh va bo'sh qatorlarsiz): `grep -vxF -f .gitignore <andoza> | grep -v -e '^#' -e '^$'`. `~/.claude/umumiy/git.md`, 8-bo'limdagi majburiy qatorlar `git check-ignore -q --no-index <namuna>` bilan ham tekshiriladi, `.env` qatorlari yo'qligi alohida ta'kidlanadi. `check-ignore` faqat git repo ichida ishlaydi: repo bo'lmasa u 128 bilan yiqiladi va hamma qator, `.env` ham, yo'qdek ko'rinadi. Shuning uchun yangi loyihada repo bo'lmasa, 6-qadamdagi `git init -b main` shu tekshiruvdan oldin bajariladi. Yo'q qatorlarning hammasini ko'rsat va ularni fayl oxiriga qo'shishni AskUserQuestion bilan taklif qil. Faylning ustidan yozilmaydi, unga faqat qator qo'shiladi.

**Monorepo'da** fayllar `monorepo-skelet.md`, 2–3-bo'limlar bo'yicha yaratiladi: root fayllar va har qism papkasida faqat `CLAUDE.md` va formatter config (pastdagi kod papkasi qoidasiga istisno).

**Formatter sozlamalari.** Faqat 3-qadamda tanlangan config'lar `turlar.md` ning 4-bo'limi bo'yicha o'zgarishsiz nusxalanadi. Vositalar o'rnatilishi bilan formatlash ishlaydi.

- Kod papkalarini (`src/`, `bot/` va boshqalar) yaratma va bog'liqliklarni o'rnatma: ular birinchi vazifada, ruxsat bilan qo'shiladi. Yagona istisno `web-app` dagi `frontend/` papkasi: unda faqat ESLint config turadi. `.env` faylini yaratma.

## 6. Git

- **Yangi loyiha:**
  - repo bo'lmasa (5-qadamda `.gitignore` tekshiruvi uchun ochilmagan bo'lsa), `git init -b main` ni ishga tushir;
  - boshlang'ich commit uchun AskUserQuestion bilan ruxsat so'ra. Commit'ga faqat yaratilgan fayllar va 4-qadamda tasdiqlangan TZ fayllari kiradi, xabari: `chore: loyiha skeleti`. Bu `main` ga qilinadigan yagona to'g'ridan-to'g'ri commit, keyingi har bir vazifa alohida branch'da bajariladi.
- **Tayyor loyiha:**
  - commit 2-qadamda ochilgan branch'da, faqat ruxsat bilan qilinadi. Xabari: `chore: Claude ish tizimi fayllari`. `main` ga commit va merge qilma: merge'ni foydalanuvchi o'zi qiladi.
- **Maxfiy ma'lumot tekshiruvi (git pre-commit hook).** Ikkala holatda ham commit'dan oldin o'rnatiladi. Hook terminaldagi commit'larni ham `~/.claude/hooks/maxfiy-tekshir.py` bilan tekshiradi:
  - `git config --get core.hooksPath` bo'sh bo'lmasa, o'rnatma: loyihada boshqa hook tizimi bor (husky, pre-commit);
  - yo'lni `git rev-parse --git-path hooks/pre-commit` bilan aniqla. U yerda fayl bo'lsa, ustidan yozma;
  - aks holda `install -m 755 ${CLAUDE_SKILL_DIR}/fayllar/git-hooks/pre-commit "<yo'l>"` bilan o'rnat. Buyruq aynan shu ko'rinishda bo'lsa, `allowed-tools` dagi tor qoida uni so'rovsiz bajaradi. Boshqa `install` buyrug'i ruxsat so'raydi;
  - hook `.git/` ichida turadi va commit'ga kirmaydi. O'rnatilmagan bo'lsa, sababini hisobotda ayt.
- Ikkala holatda ham faqat yaratilgan va o'zgartirilgan fayllarni aniq nomi bilan stage qil (`git add <fayllar>`), `git add -A` ishlatma. Push qilma.

## 7. Hisobot

- Yaratilgan va o'tkazib yuborilgan fayllar ro'yxati. Tayyor loyihada branch nomi va qaysi config'lar qo'shilgani (yoki nega qo'shilmagani) ham yoziladi. Pre-commit hook o'rnatilgani yoki nega o'rnatilmagani ham aytiladi.
- Keyingi qadamlar:
  1. Claude Code'ni shu papkada qayta oching. `CLAUDE.md` dagi shablon importi uchun tasdiqlash oynasi chiqadi, uni qabul qiling. Keyin `/context` da shablon yuklanganini tekshiring.
  2. `.env` bo'lmasa, `cp .env.example .env` bilan nusxa oling va qiymatlarni o'zingiz to'ldiring.
  3. Dev vositalarni o'rnating: buyruqlar va izohlar `turlar.md`, 5-bo'limda. Ularni ko'rsat, o'zing o'rnatma. Formatter hook'i loyiha vositalarini ishlatishi uchun foydalanuvchi o'zi bajaradi: `git config tizim.formatter ishonchli` (begona kodli tayyor loyihada kod ko'rib chiqilgandan keyin).
  4. **Tayyor loyihada config qo'shilgan bo'lsa:** vositalar o'rnatilgach, butun loyihani alohida commit'da bir marta formatlashni taklif qil, masalan `ruff format .`, `npx --no prettier --write .` (web-app'da `frontend/` ichida, prettier faqat u yerda) yoki `vendor/bin/php-cs-fixer fix`. Shunda keyingi diff'larda faqat haqiqiy o'zgarishlar ko'rinadi.
  5. **Monorepo'da:** qo'shimcha qadamlar `monorepo-skelet.md`, 4-bo'limda.
  6. **Tayyor loyihada:** branch'ni ko'rib chiqib, `main` ga o'zingiz merge qiling. Audit uchun plan mode'da `/tahlil` ni ishga tushiring.
