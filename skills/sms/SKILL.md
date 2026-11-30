---
name: sms
description: Eskiz yoki Playmobile orqali SMS va OTP qo'shadi - kod yuborish va tekshirish, kod muddati, urinishlar soni, qayta yuborish oralig'i, telefon va IP bo'yicha limitlar, +998 format, test rejimi (SMS yubormasdan) va testlar. Provayder API'sini faqat rasmiy hujjatdan oladi. Eskiz hujjati avtomatik o'qilmaydi, shuning uchun spetsifikatsiyani sizdan so'raydi. Qachon: telefon orqali ro'yxatdan o'tish, login, tasdiqlash yoki SMS bildirishnoma kerak bo'lganda.
argument-hint: "[eskiz | playmobile] [otp | xabar] [izoh]"
disable-model-invocation: true
allowed-tools: Read(~/.claude/umumiy/**) Bash(git status *) Bash(git diff *) Bash(git log *) Bash(git branch *) Bash(git switch *) Bash(git add *) Bash(git commit *) Bash(git rev-parse *) Bash(git grep *) WebFetch(domain:eskiz.uz) WebFetch(domain:documenter.getpostman.com) WebFetch(domain:playmobile.uz) WebFetch(domain:wiki.playmobile.uz) WebFetch(domain:core.telegram.org)
---

# /sms — SMS va OTP: Eskiz yoki Playmobile

Argumentlar: $ARGUMENTS

Qoidalar `~/.claude/umumiy/` da:
- `ish-tartibi.md`: branch, commit, hisobot;
- `integratsiya.md`: rasmiy hujjat, kalitlar, chiquvchi so'rov, webhook;
- `redis.md`: limitlar va bir martalik qiymatlar;
- `ozbekiston.md`: telefon formati;
- `xavfsizlik.md`, X-08: SMS endpoint'larida rate limit;
- `testlar.md`: mock va testlar.

Provayderlar: [provayderlar.md](provayderlar.md). OTP oqimi: [otp.md](otp.md).

## 1. Loyiha va provayder

- O'qiladi: `CLAUDE.md`, shablon, `docs/PROJECT_MAP.md`, `docs/TZ.md`. Aniqlanadi:
  - stek;
  - foydalanuvchi modeli va auth usuli;
  - Redis bormi;
  - SMS faqat OTP uchunmi yoki bildirishnoma uchun ham.
- Provayder argumentda bo'lmasa, AskUserQuestion bilan so'raladi: Eskiz yoki Playmobile.
- Botda telefon kerak bo'lsa, SMS'siz muqobil taklif qilinadi ([otp.md](otp.md), 6-bo'lim).
- Mijozdan kerak bo'ladi: provayder kabineti, test va production kalitlari, yuboruvchi nomi, SMS shabloni (moderatsiya bo'lsa).

## 2. Rasmiy hujjat

- Playmobile wiki WebFetch bilan o'qiladi.
- Eskiz hujjati avtomatik o'qilmaydi: spetsifikatsiya foydalanuvchidan so'raladi. Nima kerakligi [provayderlar.md](provayderlar.md), 1-bo'limda.
- Bo'sh qolgan har narsa (endpoint, maydon, status, test rejimi) uchun to'xtaladi va so'raladi. **Taxmin bilan kod yozilmaydi.**

## 3. Reja

Plan mode'da reja tuziladi. Rejada bo'ladi:
- endpoint'lar yoki bot handler'lari;
- saqlash joyi (Redis yoki jadval);
- limitlar jadvali ([otp.md](otp.md), 1-bo'lim);
- `.env.example` nomlari;
- testlar ro'yxati;
- mijoz kabinetida qilinadigan ishlar.

Redis yoki HTTP client kutubxonasi yo'q bo'lsa, u ruxsat bilan qo'shiladi. Tasdiqdan keyin branch: `feat/sms-<provayder>`.

## 4. Qurish

1. **Provayder interfeysi** va implementatsiyalar, shu jumladan `TestProvider` ([provayderlar.md](provayderlar.md), 3-bo'lim).
2. **OTP:** yuborish va tekshirish [otp.md](otp.md), 2–4-bo'limlar bo'yicha.
3. **Status callback** (bo'lsa): `integratsiya.md`, 4-bo'lim.
4. **Matnlar** i18n orqali, loyihaning barcha tillarida (standart uz/ru/en, `~/.claude/umumiy/i18n.md`). SMS matni GSM-7 ga mos bo'ladi ([provayderlar.md](provayderlar.md), 4-bo'lim).
5. **Testlar:** [otp.md](otp.md), 7-bo'lim. Tarmoqqa chiqilmaydi. Har qadamdan keyin lint va testlar ishga tushiriladi.

## 5. Test rejimi va sinov

- Lokal sinov `SMS_PROVAYDER=test` bilan o'tkaziladi: kod logda ko'rinadi.
- Haqiqiy SMS bilan sinash qadamlari yoziladi: test kaliti, foydalanuvchining o'z raqami, provayder kabinetida natijani ko'rish. Uni foydalanuvchi o'zi bajaradi.
- Production kalitlari bilan avtomatik sinov o'tkazilmaydi.

## 6. Yakunlash

- **`.env.example`:** yangi nomlar bo'sh qiymat va izoh bilan.
- **`docs/PROJECT_MAP.md`:** "O'zgarmas kontrakt" ga endpoint'lar va callback yo'li yoziladi.
- **`docs/ARXITEKTURA.md`:** "Tashqi xizmatlar" ga provayder, o'qilgan hujjat (yoki "foydalanuvchi bergan spetsifikatsiya") va sanasi.
- **`docs/CHANGELOG.md`:** yangi yozuv.
- Commit ruxsat bilan: `feat(sms): <provayder> orqali OTP`. Keyin `/xavfsizlik` taklif qilinadi.

## Misol

```text
/sms eskiz otp telefon orqali login
/sms playmobile xabar buyurtma holati haqida SMS
```

## Hisobot

`ish-tartibi.md`, 4-bo'lim. Qo'shimcha:
- `.env` ga yoziladigan o'zgaruvchilar nomlari;
- limitlar jadvali;
- mijoz kabinetida qilinadigan ishlar (shablon, yuboruvchi nomi, callback URL);
- rasmiy hujjatdan o'qilmagan va foydalanuvchidan olingan joylar.
