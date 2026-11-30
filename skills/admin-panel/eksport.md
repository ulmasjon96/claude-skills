# Eksport: CSV va Excel

## Mazmun

- Ustunlar ro'yxati aniq yoziladi. Modelning hamma maydoni chiqarilmaydi.
- Parol hash'i, token va ichki ID'lar eksportga kirmaydi. Shaxsiy ma'lumot (telefon, pasport, manzil) faqat TZ'da kerak bo'lsa kiradi.
- Sarlavhalar foydalanuvchi tilida (loyiha tillaridan biri, standart uz/ru/en), qiymatlar o'qiladigan ko'rinishda:
  - sana `DD.MM.YYYY HH:MM`, `Asia/Tashkent` vaqtida;
  - summa so'mda.
- Fayl nomida sana bo'ladi: `buyurtmalar-2026-11-23.csv`.

## CSV

- Kodlash UTF-8. Excel kirillni to'g'ri ochishi uchun BOM (`utf-8-sig`) qo'shiladi.
- Ajratuvchi `,`. Faylni asosan rus tilli Excel ochadigan bo'lsa, `;` ishlatiladi. Bu foydalanuvchi bilan kelishiladi.
- Katta hajmda qatorlar oqim bilan yoziladi (streaming), hammasi xotiraga yuklanmaydi.

## Excel

- `openpyxl` faqat ruxsat bilan qo'shiladi. Muqobil: CSV, uni Excel ham ochadi.
- Birinchi qator qotiriladi, ustun kengligi moslanadi.

## Formula injection'dan himoya

Manba: https://owasp.org/www-community/attacks/CSV_Injection

- Foydalanuvchi kiritgan matn `=`, `+`, `-`, `@`, tab yoki CR (`\r`) bilan boshlansa, Excel uni CSV'dan ochganda formula deb bajarishi mumkin.
- **CSV:** bunday qiymatning boshiga `'` qo'shiladi.
- **Xlsx (openpyxl):** `'` qo'shilmaydi: u qiymatning bir qismi bo'lib yoziladi va Excel'da `'+998...` ko'rinadi. openpyxl faqat `=` bilan boshlangan, uzunligi 1 dan katta satrni formula qiladi (`data_type = "f"`), qolganlari oddiy matn (`openpyxl/cell/cell.py`, `_bind_value`; o'rnatilgan versiyada tekshiriladi). Shuning uchun `=` bilan boshlangan foydalanuvchi matni hujayraga yozilgach `cell.data_type = "s"` bilan matnga qaytariladi.
- **Telefon:** `ozbekiston.md` bo'yicha normallangan raqam (`^\+998\d{9}$`) formula emas, unga `'` qo'shilmaydi. Xlsx'da u matn turida yoziladi.
- Ikki holat bitta yordamchi modulda, ikki funksiya bilan: CSV qiymati uchun va xlsx hujayrasi uchun. Ikkalasiga alohida test yoziladi: CSV'da `'` qo'shilgani, xlsx faylni openpyxl bilan qayta o'qiganda qiymat o'zgarmagani (`'` siz) va `data_type == "s"`.

## Ruxsat va hajm

- Eksport alohida ruxsat bilan beriladi va har safar loglanadi: kim, qachon, nechta qator.
- Qatorlar soni chegaralanadi yoki davr bo'yicha filtr qo'yiladi.
