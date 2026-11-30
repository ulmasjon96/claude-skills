# O'zbekiston formatlari: telefon, so'm, sana, hududlar va yozuv

Skill'lar shu qoidalarga tayanadi: `/demo-data`, `/sms`, `/hujjat-yarat`, `/xarita`. Loyihada boshqa format kelishilgan bo'lsa, o'sha ustun turadi. Foydalanuvchiga chiqadigan matnlar i18n orqali beriladi: [i18n.md](i18n.md).

## 1. Telefon raqami

- **Saqlash:** bitta ko'rinishda, E.164: `+998XXXXXXXXX`, ya'ni `+998` va 9 ta raqam. Bazada `UNIQUE` bo'lsa, faqat shu ko'rinishda.
- **Normallash** (server tomonida, saqlash va solishtirishdan oldin):
  1. bo'sh joy, `-`, `(`, `)` olib tashlanadi;
  2. `998XXXXXXXXX` bo'lsa, boshiga `+` qo'shiladi;
  3. 9 ta raqam bo'lsa (`90 123 45 67`), boshiga `+998` qo'shiladi;
  4. natija `^\+998\d{9}$` ga mos kelmasa, raqam rad etiladi va foydalanuvchiga uning tilida xabar chiqadi.
- **Ko'rsatish:** `+998 90 123 45 67`.
- Operator kodlari ro'yxati kodga yozilmaydi: yangi kodlar qo'shilib turadi. Faqat format tekshiriladi.
- Telefon shaxsiy ma'lumot. Logda u to'liq yozilmaydi: `+998 90 *** ** 67`.
- Normallash funksiyasi bitta bo'ladi va hamma joyda ishlatiladi: forma, bot kontakti (`contact.phone_number` ba'zan `+` siz keladi), import. Unga jadval ko'rinishidagi test yoziladi.

## 2. Pul: so'm

- **Bazada butun son:** `float` ishlatilmaydi. Birlik loyihada bitta va maydon nomida ko'rinadi: `narx_som` yoki `summa_tiyin` (1 so'm = 100 tiyin). To'lov provayderi tiyinda ishlasa, almashtirish faqat bitta joyda bo'ladi.
- **Ko'rsatish:** minglar uz va ru da bo'sh joy bilan, en da vergul bilan ajratiladi, kasr qismi ko'rsatilmaydi:
  - uz: `1 250 000 so'm`;
  - ru: `1 250 000 сум`;
  - en: `1,250,000 UZS`.
- uz va ru matnida bo'linmaydigan bo'sh joy (U+00A0) ishlatiladi, shunda raqam qatorlar orasida bo'linib ketmaydi.
- Summa so'z bilan (chek, faktura, shartnoma): `~/.claude/skills/hujjat-yarat/summa.md`.

## 3. Sana va vaqt

- **Vaqt mintaqasi:** `Asia/Tashkent`, UTC+5, yozgi vaqt yo'q. Bazada vaqt timezone bilan (UTC) saqlanadi, foydalanuvchiga Toshkent vaqtida ko'rsatiladi.
- **Format:** sana `DD.MM.YYYY`, vaqt 24 soatlik `HH:MM`. Fayl nomi va API'da ISO 8601: `2026-03-15`.
- **Matnli sana:**
  - uz: `15-mart, 2026-yil`;
  - ru: `15 марта 2026 г.` (oy nomi qaratqich kelishigida: `января`, `февраля` ...).
- **Oylar (uz):** yanvar, fevral, mart, aprel, may, iyun, iyul, avgust, sentabr, oktabr, noyabr, dekabr.

## 4. Hududlar

Ma'muriy bo'linish: 12 ta viloyat, Qoraqalpog'iston Respublikasi va Toshkent shahri, jami 14 ta hudud.

| uz | ru |
| --- | --- |
| Qoraqalpog'iston Respublikasi | Республика Каракалпакстан |
| Andijon viloyati | Андижанская область |
| Buxoro viloyati | Бухарская область |
| Farg'ona viloyati | Ферганская область |
| Jizzax viloyati | Джизакская область |
| Xorazm viloyati | Хорезмская область |
| Namangan viloyati | Наманганская область |
| Navoiy viloyati | Навоийская область |
| Qashqadaryo viloyati | Кашкадарьинская область |
| Samarqand viloyati | Самаркандская область |
| Sirdaryo viloyati | Сырдарьинская область |
| Surxondaryo viloyati | Сурхандарьинская область |
| Toshkent viloyati | Ташкентская область |
| Toshkent shahri | город Ташкент |

- Hudud bazada kod yoki ID bilan saqlanadi, nomi esa i18n orqali chiqadi. Matn sifatida saqlanmaydi.
- Tuman va mahallalar ro'yxati kodga qo'lda yozilmaydi. Kerak bo'lsa, manbasi foydalanuvchi bilan kelishiladi.

## 5. Yozuv: lotin va kirill

- **O'zbek lotin alifbosi:** `oʻ` va `gʻ` da rasmiy belgi U+02BB (`ʻ`), tutuq belgisi U+02BC (`ʼ`). Amalda oddiy apostrof (`'`), `‘`, `’` va teskari apostrof ham ko'p uchraydi.
  - **Qidiruv va solishtirishda** bu belgilarning hammasi bitta belgiga keltiriladi.
  - **Saqlashda** foydalanuvchi kiritgan matn o'zgartirilmaydi.
  - **Interfeys matnlarida** loyihada qaysi belgi tanlangan bo'lsa, hamma joyda shu belgi ishlatiladi.
- **Kirill:** rus tili va o'zbek kirill yozuvi (`ў`, `қ`, `ғ`, `ҳ`). PDF, rasm va shriftlarda bu harflar borligi tekshiriladi: `~/.claude/skills/hujjat-yarat/pdf.md`.
- Ism va manzilni lotindan kirillga avtomatik o'girish ishlatilmaydi: natija ko'pincha noto'g'ri chiqadi.
