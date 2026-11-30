---
name: demo-data
description: Demo va sinov uchun haqiqatga yaqin ma'lumot yaratadi - o'zbek va rus ismlari, O'zbekiston manzillari, so'mdagi narxlar, +998 telefonlar. Django management command yoki fixture, FastAPI seed skripti yoki toza SQL ko'rinishida. Qayta ishga tushirilsa dublikat bo'lmaydi (tabiiy kalit va qat'iy seed). Faqat lokal yoki dev bazaga yozadi: production sozlamasida ishlamaydi. Qachon: mijozga demo ko'rsatishdan, skrinshotlardan yoki pagination va /tezlik sinovidan oldin.
argument-hint: "[django | fastapi | sql] [kichik | orta | katta] [izoh]"
disable-model-invocation: true
allowed-tools: Read(~/.claude/umumiy/**) Bash(git status *) Bash(git diff *) Bash(git log *) Bash(git branch *) Bash(git switch *) Bash(git add *) Bash(git commit *) Bash(git rev-parse *) Bash(git ls-files *) Bash(git grep *)
---

# /demo-data — demo ma'lumot

Argumentlar: $ARGUMENTS

Qoidalar `~/.claude/umumiy/` da:
- `ish-tartibi.md`: branch, commit, hisobot;
- `ozbekiston.md`: telefon, so'm, sana, hududlar;
- `testlar.md`: testlar;
- `postgres.md`: backup.

Ro'yxatlar va hajmlar: [manbalar.md](manbalar.md). Django, FastAPI va SQL usullari: [usullar.md](usullar.md).

**Production'ga yozilmaydi.** Seed kodida himoya bo'ladi ([usullar.md](usullar.md), 2-bo'lim). Skill seed'ni faqat lokal bazada, ruxsat bilan ishga tushiradi.

## 1. Loyihani o'qish

- O'qiladi: `CLAUDE.md`, shablon, `docs/PROJECT_MAP.md`, `docs/TZ.md`, modellar va migratsiyalar.
- Mavjud seed, fixture va factory'lar (`factory_boy`, `conftest.py`) qidiriladi. Bor bo'lsa, ular kengaytiriladi, yangisi yozilmaydi.
- Usul argumentdan olinadi. Argument bo'lmasa, stekdan aniqlanadi: Django → management command, FastAPI → seed skript, `sayt` yoki migratsiya vositasisiz loyiha → SQL.
- Har modelning tabiiy kaliti (`UNIQUE` ustun) aniqlanadi. Kalit yo'q bo'lsa, bu rejada aytiladi.

## 2. Savollar

Argumentda yo'q narsalar bitta xabarda so'raladi:
- qaysi obyektlar to'ldiriladi;
- hajm ([manbalar.md](manbalar.md), 5-bo'lim);
- uz/ru nisbati;
- narx oralig'i;
- demo admin kerakmi.

Faker kutubxonasi faqat ruxsat bilan qo'shiladi. Standart usul — `manbalar.md` dagi ro'yxatlar, ular yangi bog'liqlik talab qilmaydi.

## 3. Reja

Reja tuziladi va tasdiq kutiladi. Rejada bo'ladi:
- obyektlar, soni va tabiiy kalitlari;
- fayl yo'li va ishga tushirish buyrug'i;
- yangi `.env.example` nomlari (`DEMO_PAROL`, `DEMO_BAZA`). Skelet baza nomlari (`app`, `bot`) `_dev/_local/_test` bilan tugamaydi: lokal `.env` da `DEMO_BAZA` bo'lmasa, seed doim rad etadi ([usullar.md](usullar.md), 2-bo'lim);
- `UNIQUE` yetishmasa, migratsiya ehtiyoji;
- demo belgisi: email'siz obyektlar uchun `is_demo` ustuni (yo'q bo'lsa, migratsiya bilan, `/migratsiya`) yoki `DEMO-` prefiksli tabiiy kalit (`sku`, `demo_kod`).

Tasdiqdan keyin branch ochiladi: `feat/demo-data` (`ish-tartibi.md`, 1-bo'lim).

## 4. Yozish

- Seed [usullar.md](usullar.md) dagi namunalar bo'yicha yoziladi: himoya, bitta tranzaksiya, qat'iy seed, `--hajm`, `--tozala`.
- Ma'lumot bog'lanishlar tartibida yaratiladi: foydalanuvchilar → katalog → buyurtmalar. Sanalar `Asia/Tashkent` bo'yicha, bazaga timezone bilan yoziladi.
- Formatlar: telefon, summa va manzillar `ozbekiston.md` va `manbalar.md` bo'yicha.
- Demo yozuvlar belgilanadi. Bot va SMS ularga xabar yubormasligi tekshiriladi.

## 5. Tekshirish

- [usullar.md](usullar.md), 6-bo'lim: lokal bazada ikki marta ishga tushiriladi va qatorlar soni solishtiriladi, testlar ham ishga tushiriladi.
- Lokal bazada qimmatli ma'lumot bo'lsa, avval backup olinadi (`postgres.md`, 1-bo'lim) yoki alohida baza ishlatiladi.
- Lint va testlar: `ish-tartibi.md`, 3-bo'lim.

## 6. Yakunlash

- `README.md` ga "Demo ma'lumot" bo'limi qo'shiladi: buyruq, hajmlar, `--tozala`, `DEMO_PAROL` va `DEMO_BAZA` (faqat lokal `.env`).
- `.env.example` ga yangi nomlar yoziladi.
- `docs/CHANGELOG.md` ga yozuv qo'shiladi.
- Commit ruxsat bilan: `feat(demo-data): demo ma'lumot seed'i`.

## Misol

```text
/demo-data django orta
/demo-data fastapi kichik do'kon: mahsulotlar va buyurtmalar
```

## Hisobot

`ish-tartibi.md`, 4-bo'lim. Qo'shimcha:
- yaratilgan yozuvlar soni;
- ikki marta ishga tushirish natijasi;
- lokal `.env` ga yoziladigan `DEMO_PAROL` va `DEMO_BAZA`;
- tozalash buyrug'i.
