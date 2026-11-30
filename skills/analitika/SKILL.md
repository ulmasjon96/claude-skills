---
name: analitika
description: Analitika qo'shadi - saytga Yandex Metrika yoki Google Analytics 4 (SPA marshrutlari bilan, faqat production build'da, URL'lar tozalangan holda), botga ichki statistika (yangi foydalanuvchilar, DAU/WAU/MAU, retention, voronka va konversiya, matnsiz hodisalar jadvali va /stats). Shaxsiy ma'lumot tashqariga yuborilmaydi. Hisoblagich usullari rasmiy hujjatdan olinadi. Qachon: mijoz tashrif, konversiya yoki bot faolligini ko'rmoqchi bo'lganda, odatda ishga tushirishdan oldin.
argument-hint: "[metrika | ga4 | bot] [izoh]"
disable-model-invocation: true
allowed-tools: Read(~/.claude/umumiy/**) Read(~/.claude/skills/admin-panel/**) Bash(git status *) Bash(git diff *) Bash(git log *) Bash(git branch *) Bash(git switch *) Bash(git add *) Bash(git commit *) Bash(git rev-parse *) Bash(git grep *) WebFetch(domain:yandex.ru) WebFetch(domain:yandex.com) WebFetch(domain:developers.google.com) WebFetch(domain:support.google.com) WebFetch(domain:docs.aiogram.dev)
---

# /analitika — Metrika, GA4 va bot statistikasi

Argumentlar: $ARGUMENTS

Qoidalar `~/.claude/umumiy/` da:
- `ish-tartibi.md`: branch, commit, hisobot;
- `integratsiya.md`: rasmiy hujjat;
- `postgres.md`: migratsiya xavflari;
- `i18n.md`: matnlar;
- `testlar.md`: testlar.

Web: [web.md](web.md). Bot: [bot.md](bot.md). Admin buyruqlari: `~/.claude/skills/admin-panel/bot-admin.md`.

## 1. Loyiha va talab

- O'qiladi: `CLAUDE.md`, shablon, `docs/PROJECT_MAP.md`, `docs/TZ.md`.
- Variant argumentdan olinadi, bo'lmasa so'raladi: sayt uchun Metrika yoki GA4 (yoki ikkalasi), bot uchun ichki statistika.
- So'raladi:
  - qaysi konversiyalar muhim;
  - hisoblagich ID'si (foydalanuvchi kabinetdan beradi);
  - rozilik banneri kerakmi. Huquqiy matnni foydalanuvchi yoki mijoz beradi.
- Bot uchun: admin buyruqlari va `/stats` bormi. Yo'q bo'lsa, `/admin-panel bot` taklif qilinadi yoki minimal `/stats` shu ishda qo'shiladi (ruxsat bilan).

## 2. Rasmiy hujjat

- Web: [web.md](web.md) dagi sahifalar WebFetch bilan o'qiladi (SPA, `hit`, enhanced measurement, PII qoidalari, consent).
- O'qilmagan sahifa uchun: `integratsiya.md`, 1-bo'lim.

## 3. Reja

Plan mode'da reja tuziladi. Rejada bo'ladi:
- hodisalar ro'yxati (nom, qachon, parametrlar);
- URL tozalash qoidalari;
- web uchun ID nomlari va yuklash sharti;
- bot uchun jadvallar, indekslar, migratsiya, ko'rsatkichlar va `/stats` ko'rinishi;
- testlar ro'yxati.

Tasdiqdan keyin branch: `feat/analitika-<variant>`.

## 4. Qurish

**Web:**
1. Skriptni shartli yuklash va marshrut kuzatuvi ([web.md](web.md), 1–3-bo'limlar).
2. Hodisalar yordamchisi va URL tozalash (4-bo'lim).
3. Testlar (5-bo'lim).

**Bot:**
1. Jadval va maydonlar, migratsiya ([bot.md](bot.md), 1-bo'lim).
2. Middleware va `track` (2-bo'lim).
3. Ko'rsatkich so'rovlari (3-bo'lim) va `/stats` (4-bo'lim).
4. Testlar (5-bo'lim).

Har qadamdan keyin lint va testlar ishga tushiriladi.

## 5. Sinov

- **Web:**
  - production build lokal serverda ochiladi (`npm run build` va preview);
  - brauzer Network oynasida hisoblagich so'rovlari ko'riladi;
  - kabinetdagi real vaqt hisobotida tashrif ko'rinishi kerak;
  - dev rejimda so'rov ketmasligi tekshiriladi.
- **Bot:** test bot bilan voronka qadamlari bosib chiqiladi, keyin `/stats` raqamlari tekshiriladi.

## 6. Yakunlash

- **`.env.example`:** `VITE_METRIKA_ID`, `VITE_GA_ID`.
- **`docs/PROJECT_MAP.md`:** hodisa nomlari va `/stats` kontrakti.
- **`docs/ARXITEKTURA.md`:** "Tashqi xizmatlar" ga hisoblagich va o'qilgan sahifalar.
- **`docs/CHANGELOG.md`:** yangi yozuv.
- Commit ruxsat bilan: `feat(analitika): <variant>`.

## Misol

```text
/analitika metrika SPA, buyurtma konversiyasi
/analitika bot voronka: start, telefon, buyurtma
```

## Hisobot

`ish-tartibi.md`, 4-bo'lim. Qo'shimcha:
- hodisalar ro'yxati;
- kabinetda sozlanadigan narsalar (maqsadlar, enhanced measurement);
- shaxsiy ma'lumot bo'yicha qarorlar (Webvisor, banner);
- rasmiy hujjatdan tasdiqlanmagan joylar.
