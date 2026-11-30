---
name: tillar
description: uz/ru/en i18n bilan ishlaydi. Loyihadagi i18n tizimini aniqlaydi, kodga yozilgan matnlarni topadi, tillar orasidagi yetishmayotgan, ortiqcha, bo'sh va placeholder'i mos kelmaydigan kalitlarni ko'rsatadi. Ruxsat bilan matnlarni kalitlarga ko'chiradi va tarjimalarni to'ldiradi. Qachon: yangi til qo'shishda, matnlar bilan ishlagandan keyin yoki topshirishdan oldin.
argument-hint: "[tekshir | toldir] [tillar, standart: uz,ru,en]"
disable-model-invocation: true
allowed-tools: Read(~/.claude/umumiy/**) Bash(git status *) Bash(git diff *) Bash(git log *) Bash(git branch *) Bash(git switch *) Bash(git add *) Bash(git commit *) Bash(git rev-parse *) Bash(git ls-files *) Bash(git grep *)
---

# /tillar — uz/ru/en tarjimalar

Argumentlar: $ARGUMENTS

- **Rejim** birinchi argument bilan beriladi:
  - `tekshir` (standart): faqat o'qiydi va hisobot beradi;
  - `toldir`: hisobotdan keyin ruxsat bilan tuzatadi.
- **Tillar** ikkinchi argument bilan beriladi, standart: `uz,ru,en`.

Qoidalar:
- `~/.claude/umumiy/i18n.md`: tizimlar, kalit nomlash, Telegram cheklovlari;
- `~/.claude/umumiy/fayllararo.md`, 4-bo'lim: kalitlarni solishtirish;
- `~/.claude/umumiy/ish-tartibi.md`: branch, commit, vositalar, hisobot.

## 1. Tizimni aniqlash

- `i18n.md` ning 1-bo'limi bo'yicha i18n tizimini aniqla va til fayllarini ro'yxatga ol.
- **Tizim yo'q bo'lsa:**
  - `tekshir` rejimida "i18n tizimi yo'q" deb yoz va kodga yozilgan matnlar ro'yxatini ko'rsat;
  - `toldir` rejimida AskUserQuestion bilan variantni so'ra: kutubxonasiz lug'at yoki kutubxona (nomi, nega kerakligi va muqobili). Tizim tanlovdan keyin yaratiladi.

## 2. Kodga yozilgan matnlar

`i18n.md` ning 4-bo'limidagi naqshlar bilan qidir. Har bir topilma uchun `fayl:qator`, matnning o'zi va taklif qilinadigan kalit yoziladi. Test fayllari, log xabarlari va dasturchi uchun matnlar hisobga olinmaydi.

## 3. Kalitlarni solishtirish

| Holat                                                         | Daraja |
| ------------------------------------------------------------- | ------ |
| Kodda ishlatilgan kalit biror tilda yo'q                      | 🟡     |
| Kalit bir tilda bor, boshqasida yo'q                          | 🟡     |
| Placeholder'lar (`{name}`, `%s`) tillarda mos emas            | 🟡     |
| Qiymat bo'sh (foydalanuvchiga bo'sh joy chiqadi)              | 🟡     |
| Telegram cheklovidan uzun matn yoki `callback_data` da matn   | 🟡     |
| Qiymat boshqa tildagi bilan bir xil (tarjima qilinmagan bo'lishi mumkin) | 🟢 |
| Kalit hech qayerda ishlatilmaydi                              | 🟢     |

Dinamik kalitlar, masalan `` t(`menu.${x}`) ``, alohida ogohlantirish bilan ko'rsatiladi. Ularga mos keladigan kalitlar "ishlatilmagan" ro'yxatiga kirmaydi.

## 4. Hisobot

- Jadval: har bir til uchun kalitlar soni va yetishmayotgan kalitlar soni.
- Topilmalar `fayl:qator` bilan, avval 🟡, keyin 🟢.
- `tekshir` rejimida skill shu yerda tugaydi va hech qanday fayl yozilmaydi.

## 5. To'ldirish (`toldir`)

1. **Branch:** `ish-tartibi.md`, 1-bo'lim. Nomi: `feat/tillar`.
2. **Reja:** qaysi fayllar o'zgaradi, nechta matn kalitga ko'chadi va nechta tarjima qo'shiladi. AskUserQuestion bilan tasdiq olinadi.
3. **Kodga yozilgan matn** kalitga ko'chiriladi. Kalit nomi loyiha uslubiga mos bo'ladi. Matn standart tilda (`uz`) yoziladi, `ru` va `en` ga tarjima qilinadi.
4. **Yetishmayotgan tarjimalar** mavjud tildan tarjima qilinadi:
   - o'zbek tili lotin yozuvida;
   - atamalar loyihadagi mavjud tarjimalarga mos bo'ladi.
5. **Ishlatilmagan kalitlar** ruxsatsiz o'chirilmaydi.
6. **Tekshiruv:** lint va testlar ishga tushiriladi, til fayllari sintaksisi (JSON, YAML, `.po`, `.ftl`) tekshiriladi, keyin 3-qadam qayta bajariladi. Gettext'da ilova ish vaqtida `.po` ni emas, `.mo` ni o'qiydi, shuning uchun `.mo` kompilyatsiyasi ham tekshiriladi: Django `.venv/bin/python manage.py compilemessages`, Babel `.venv/bin/pybabel compile -d <papka>` (ikkalasiga GNU gettext'ning `msgfmt` kerak). `.mo` git'da kuzatilsa (`git ls-files '*.mo'`), yangilangan `.mo` shu commit'ga kiradi. Ignore bo'lsa, deploy'da kompilyatsiya qadami borligi tekshiriladi (Dockerfile yoki deploy skriptida `compilemessages`), yo'q bo'lsa hisobotda aytiladi.
7. **Commit** ruxsat bilan qilinadi: `feat(i18n): <qisqa tavsif>`. Matnlarni kalitga ko'chirish va tarjimalar alohida commit bo'lishi mumkin.

## Misol

```text
/tillar                 # tekshiruv, uz/ru/en
/tillar toldir uz,ru    # faqat uz va ru ni to'ldirish
```

## Hisobot

`ish-tartibi.md`, 4-bo'lim. Qo'shimcha: mashina tarjimasi qilingan kalitlar ro'yxati, "ona tilida so'zlovchi tekshirsin" izohi bilan.
