---
name: tolov
description: Payme, Click yoki Uzum to'lovini ulaydi - merchant API webhook'i, imzo yoki auth tekshiruvi, idempotentlik, buyurtma holatlari, test (sandbox) rejimi va har bir metod uchun testlar. Bot uchun Telegram Payments variantini ham taklif qiladi. Metod, maydon va xato kodlarini har gal rasmiy hujjatdan o'qiydi, xotiradan yozmaydi. Qachon: loyihaga onlayn to'lov qo'shish kerak bo'lganda.
argument-hint: "[payme | click | uzum] [izoh]"
disable-model-invocation: true
allowed-tools: Read(~/.claude/umumiy/**) Bash(git status *) Bash(git diff *) Bash(git log *) Bash(git branch *) Bash(git switch *) Bash(git add *) Bash(git commit *) Bash(git rev-parse *) WebFetch(domain:developer.help.paycom.uz) WebFetch(domain:docs.click.uz) WebFetch(domain:developer.uzumbank.uz) WebFetch(domain:core.telegram.org)
---

# /tolov — Payme, Click yoki Uzum to'lovi

Argumentlar: $ARGUMENTS

Qoidalar `~/.claude/umumiy/` da:
- `ish-tartibi.md`: branch, commit, hisobot;
- `integratsiya.md`: rasmiy hujjat, kalitlar, webhook (4-bo'lim);
- `testlar.md`: testlar va mock;
- `postgres.md`: migratsiya xavflari;
- `project-map.md`: o'zgarmas kontrakt.

To'lov oqimi va modellar: [oqim.md](oqim.md). Provayderlar: [payme.md](payme.md), [click.md](click.md), [uzum.md](uzum.md).

## 1. Loyiha va provayder

- O'qiladi: `CLAUDE.md`, shablon, `docs/PROJECT_MAP.md`, `docs/TZ.md`. Aniqlanadi: stek, buyurtma (order) modeli bormi, HTTP server bormi. Polling'dagi botda server yo'q.
- Provayder argumentda bo'lmasa, AskUserQuestion bilan so'raladi: Payme, Click yoki Uzum.
- **Bot bo'lsa,** yana bir savol: "Telegram Payments (BotFather'dagi provider token)" yoki "Merchant API (webhook, HTTPS server kerak)". Telegram tanlansa, `oqim.md` 6-bo'lim bo'yicha ishlanadi.
- Mijozdan nima kerakligi ro'yxat qilinadi: merchant kabinet, kassa yoki servis ID, test kalitlari, kabinetga endpoint URL kiritish.

## 2. Rasmiy hujjat

- Provayder faylidagi havolalar WebFetch bilan o'qiladi: metodlar, maydonlar, auth yoki imzo, xato kodlari, holatlar, sandbox.
- Faylda "tekshirilmagan" deb belgilangan har bir narsa albatta o'qiladi.
- Sahifa o'qilmasa: `integratsiya.md`, 1-bo'lim. Foydalanuvchidan kerakli bo'lim matni so'raladi. **Taxmin bilan kod yozilmaydi.**

## 3. Reja

- Plan mode'da reja tuziladi. Rejada bo'ladi:
  - modellar va holatlar jadvali (`oqim.md`, 1–2-bo'limlar);
  - webhook yo'li va har bir metod;
  - `.env.example` dagi nomlar;
  - testlar ro'yxati;
  - mijoz kabinetida qilinadigan ishlar.
- Tasdiqdan keyin branch ochiladi: `feat/tolov-<provayder>` (`ish-tartibi.md`, 1-bo'lim).

## 4. Qurish

1. **Model va migratsiya:** `oqim.md`, 1-bo'lim. Migratsiya loyiha vositasi bilan yaratiladi va qo'lda ko'rib chiqiladi. Mavjud jadval o'zgarsa, `/migratsiya` taklif qilinadi.
2. **Webhook:** `integratsiya.md` 4-bo'limdagi tartibda. Javob formati va xato kodlari provayder hujjatidagidek bo'ladi.
3. **To'lov havolasi yoki tugma:** provayder hujjati bo'yicha. Summa serverda buyurtmadan olinadi.
4. **Xizmatni berish:** buyurtma `paid` ga o'tgach, faqat bir marta, fon vazifasi orqali (`oqim.md`, 3-bo'lim).
5. **Testlar:** `oqim.md`, 5-bo'lim. Tarmoqqa chiqilmaydi. Har qadamdan keyin lint va testlar ishga tushiriladi.

## 5. Sandbox

- Qo'lda sinash qadamlari yoziladi: test kalitlari, kabinetdagi endpoint URL, provayder sandbox'idagi tekshiruvlar.
- Lokal webhook'ni sinash uchun HTTPS tunnel kerak bo'lsa, uni foydalanuvchi o'zi ishga tushiradi.

## 6. Yakunlash

- **`.env.example`:** yangi o'zgaruvchilar nomi bo'sh qiymat va izoh bilan.
- **`docs/PROJECT_MAP.md`:** "O'zgarmas kontrakt" ga webhook yo'li, metodlar va holatlar yoziladi.
- **`docs/ARXITEKTURA.md`:** "Tashqi xizmatlar" ga provayder, o'qilgan hujjat URL'i va sanasi.
- **`docs/CHANGELOG.md`:** yangi yozuv.
- Commit ruxsat bilan: `feat(tolov): <provayder> integratsiyasi`. Keyin `/xavfsizlik` taklif qilinadi.

## Misol

```text
/tolov payme buyurtma uchun to'lov
/tolov click bot ichida obuna to'lovi
```

## Hisobot

`ish-tartibi.md`, 4-bo'lim. Qo'shimcha:
- `.env` ga yoziladigan o'zgaruvchilar nomlari (qiymatini o'zingiz yozasiz);
- merchant kabinetida qilinadigan ishlar (endpoint URL, test kaliti);
- sandbox'da sinash va production'ga o'tish qadamlari;
- rasmiy hujjatdan o'qilmay qolgan joylar.
