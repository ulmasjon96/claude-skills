# Excel: hisobot va jadval

Asos: `~/.claude/skills/admin-panel/eksport.md`. Undagi mazmun qoidalari, CSV, `openpyxl` (faqat ruxsat bilan) va **formula injection'dan himoya** shu yerda ham to'liq amal qiladi. Bu fayl hisobot uchun qo'shimchalarni beradi.

Rasmiy hujjat: https://openpyxl.readthedocs.io/en/stable/. Sinf, parametr va format kodlari har gal shu yerdan o'qiladi.

## 1. Shablon

Ikki yo'l bor:
- **Kodda belgilangan:** ustunlar ro'yxati (sarlavha, kenglik, format) bitta konstantada turadi.
- **`.xlsx` shablon:** `templates/hujjatlar/<tur>.xlsx`, unda logotip, sarlavha va stil tayyor. Kod faqat ma'lumot qatorlarini yozadi. Shablon faylini foydalanuvchi yoki mijoz beradi.

Ma'lumot yig'ish va hisob-kitob servisda bajariladi, Excel yozuvchi faqat tayyor qatorlarni oladi.

## 2. Hujayralar

- **Summa:** son sifatida yoziladi, matn sifatida emas. Mingliklar ajratilgan format beriladi, valyuta sarlavhada: "Summa, so'm". Shunda Excel'da yig'indi va filtr ishlaydi.
- **Sana:** `datetime` qiymati, `DD.MM.YYYY` formatida. Vaqt `Asia/Tashkent` bo'yicha, Excel timezone'ni saqlamaydi.
- **Telefon va ID:** matn turida yoziladi, aks holda Excel boshidagi `+` ni yoki nollarni yo'qotadi. Boshiga `'` qo'shilmaydi: xlsx'da u qiymatning o'ziga qo'shilib ko'rinadi.
- **Matn:** foydalanuvchi kiritgan har qiymat `eksport.md` dagi xlsx yordamchi funksiyasidan o'tadi: `=` bilan boshlangani formula bo'lmasligi uchun `cell.data_type = "s"`, `'` qo'shilmaydi. `'` faqat CSV uchun.

## 3. Ko'rinish

- **Sarlavha qatori:** qalin, qotirilgan (freeze), avtofiltr bilan.
- **Ustun kengligi** mazmunga qarab beriladi.
- **Jami qatori:** qiymati Python'da hisoblanadi va testlanadi. Mijoz formulani o'zi ko'rishni xohlasa, formula ham qo'shiladi.
- **Varaq nomlari** qisqa bo'ladi (Excel varaq nomi uzunligini cheklaydi) va maxsus belgisiz.
- **Hisobot boshida:** davr, yaratilgan vaqt va kim yaratgani.

## 4. Hajm

- Katta hisobotda `openpyxl` ning yozishga mo'ljallangan oqim rejimi ishlatiladi. Rejim nomi va cheklovlari hujjatdan olinadi.
- Qatorlar soni yoki davr cheklanadi: `eksport.md`, "Ruxsat va hajm".
- Juda katta hajmda CSV taklif qilinadi.

## 5. Testlar

- Formula injection: `=`, `+`, `-`, `@`, tab (`\t`) va CR (`\r`) bilan boshlanadigan qiymatlar uchun test (`eksport.md`). Xlsx qayta o'qilganda har biri `data_type == "s"` va qiymat o'zgarmagan (`'` siz); telefon `+998...` ko'rinishida.
- Faylni `openpyxl` bilan qayta o'qib tekshiriladi:
  - sarlavhalar;
  - qatorlar soni;
  - summa hujayrasi son turida;
  - sana hujayrasi sana turida;
  - jami qatori.
