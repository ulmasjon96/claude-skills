---
name: mavjud-sayt
description: Tayyor sayt yoki web ilova ustida ishlaydi. docs/PROJECT_MAP.md dan foydalanadi, build, lint va testlarni o'zgarishdan OLDIN va KEYIN ishga tushirib solishtiradi, API kontraktini buzmaydi, frontend va backendni birga o'zgartirib tekshiradi. Qachon: kodi bor saytga funksiya qo'shish, uni o'zgartirish yoki undagi xatoni tuzatish kerak bo'lganda.
argument-hint: "[vazifa]"
disable-model-invocation: true
allowed-tools: Read(~/.claude/umumiy/**) Read(~/.claude/shablonlar/**) Bash(git status *) Bash(git diff *) Bash(git log *) Bash(git branch *) Bash(git switch *) Bash(git add *) Bash(git commit *) Bash(git rev-parse *) Bash(git ls-files *) Bash(git grep *)
---

# /mavjud-sayt — tayyor sayt ustida ishlash

Vazifa: $ARGUMENTS. Bo'sh bo'lsa, vazifani so'ra.

Qoidalar `~/.claude/umumiy/` da:
- `ish-tartibi.md`: branch, commit, vositalar, hisobot;
- `project-map.md`: loyiha xaritasi;
- `fayllararo.md`: fayllararo tekshiruvlar;
- `frontend.md` va `i18n.md`: frontend sifati va matnlar;
- `xavfsizlik.md`: **Talab** qismlari, yangi va o'zgargan kodda majburiy.

Loyihaning o'z uslubi va `CLAUDE.md` fayli shablondan ustun.

## 1. Tayyorgarlik

- Branch oching: `ish-tartibi.md`, 1-bo'lim. `docs/AUDIT.md` yo'q bo'lsa, `/tahlil` ni taklif qil.
- Profilni o'qi (`ish-tartibi.md`, 5-bo'lim). `Tuzilma: monorepo` bo'lsa, `monorepo.md` majburiy: OLDIN rejadagi qismlar uchun, KEYIN o'zgargan va bog'liq qismlar uchun (4–5-bo'limlar), xarita `docs/map/<qism>.md`.
- Buyruqlarni aniqla. Manbalar: loyiha `CLAUDE.md`, `package.json` skriptlari, `pyproject.toml`, `manage.py`.
  - frontend: `npm run build`, `tsc --noEmit`, eslint, vitest;
  - backend: ruff, pytest, Django'da `manage.py check`;
  - oddiy sayt: prettier, eslint, `php -l`.

## 2. Xarita

`docs/PROJECT_MAP.md` ni o'qi yoki `project-map.md` andozasi bo'yicha koddan tuz. Faylga ruxsat bilan yoziladi. Ayniqsa muhim bo'limlar: "API", "Frontend" va "O'zgarmas kontrakt".

## 3. OLDIN: bazaviy holat

- 1-qadamdagi barcha buyruqlarni o'zgarish kiritishdan **oldin** ishga tushir.
- Natijani jadvalga yoz: buyruq, natija (o'tdi yoki N ta xato), yiqilgan testlar nomi.
- **Yiqilgan buyruq bo'lsa,** uni ko'rsat va AskUserQuestion bilan so'ra: "Davom et (eski xatolar hisobotda alohida)" yoki "To'xta". Eski xatolar bu vazifa doirasida tuzatilmaydi.
- Vosita yo'q bo'lsa, "o'rnatilmagan" deb yoz.

## 4. Uslub va kontrakt

- Vazifaga eng yaqin 2–3 ta komponent, endpoint va service'ni to'liq o'qi. Yangi kod ular bilan bir xil uslubda yoziladi.
- [api-kontrakt.md](api-kontrakt.md) bo'yicha tegiladigan endpoint va sxemalarni ro'yxatga ol. Har birini kim chaqirishini `git grep` bilan aniqla.
- O'zgarish faqat qo'shuvchi bo'ladi. Buzuvchi o'zgarish kerak bo'lsa, to'xta, ta'sirini tushuntir va AskUserQuestion bilan ruxsat so'ra.

## 5. Reja

Katta o'zgarish bo'lsa (`CLAUDE.md` mezoni bo'yicha), plan mode'da reja tuz. Rejada:
- o'zgaradigan fayllar, backend va frontend alohida;
- migratsiyalar;
- yangi matn kalitlari;
- testlar;
- API kontraktiga ta'siri.

## 6. Bajarish

- **Frontend va backend birga:** backend sxemasi o'zgarsa, frontend tiplari va `src/api/` dagi chaqiruvlar **shu o'zgarishda** yangilanadi.
- **Bug:** avval xatoni takrorlaydigan va hozir yiqiladigan test yoziladi.
- **Migratsiya:** faqat qo'shuvchi, xavflar `~/.claude/umumiy/postgres.md` ning 4-bo'limida.
- **Yangi UI:** `frontend.md` mezoni bo'yicha: 360px'dan boshlab, loading/error/empty holatlari, matnlar loyihadagi barcha tillarda.
- **Yangi env:** `.env.example` ga ham qo'shiladi.
- **Multi-tenant** (profil, `ish-tartibi.md`, 5-bo'lim): yangi yoki o'zgargan har kirish nuqtasida egasi tekshiruvi va A/B testi majburiy (`multi-tenant.md`, 3 va 8-bo'limlar). 7-qadamda o'zgargan kod MT tekshiruvlari bo'yicha ham ko'riladi.

## 7. KEYIN: solishtirish

- 3-qadamdagi buyruqlarni xuddi shu tartibda qayta ishga tushir va OLDIN va KEYIN jadvalini tuz.
- Yangi yiqilish bo'lsa, uni tuzat. Tuzatib bo'lmasa, commit qilma va sababini ayt.
- `fayllararo.md` bo'yicha o'zgargan qismni tekshir: 2-bo'lim (frontend va backend), 1-bo'lim (env), 4-bo'lim (tarjima kalitlari).
- Qo'lda sinash qadamlarini yoz: asosiy oqim, 360px va 1440px.

## 8. Yakunlash

- `docs/PROJECT_MAP.md`: o'zgargan bo'limlar va oxirgi commit yangilanadi.
- `docs/HOLAT.md` yangilanadi, `docs/CHANGELOG.md` ga yangi yozuv qo'shiladi.
- Commit ruxsat bilan qilinadi.

## Misol

```text
/mavjud-sayt kurslar ro'yxatiga narx bo'yicha filtr qo'sh
```

## Hisobot

`ish-tartibi.md`, 4-bo'lim. Qo'shimcha:
- OLDIN va KEYIN jadvali;
- API kontraktiga ta'siri: "o'zgarmadi" yoki ro'yxat va deploy tartibi.
