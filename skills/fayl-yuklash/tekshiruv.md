# Yuklanayotgan faylni tekshirish

Asos: `~/.claude/umumiy/xavfsizlik.md`, X-15 (tur va hajm cheklangan, nom tozalangan, statik ildizdan tashqarida) va X-06 (IDOR).

Rasmiy manbalar:
- nginx: https://nginx.org/en/docs/http/ngx_http_core_module.html (`client_max_body_size`, `internal`);
- Pillow: https://pillow.readthedocs.io/en/stable/reference/Image.html, https://pillow.readthedocs.io/en/stable/reference/ImageOps.html;
- framework hujjati: Django fayl yuklash sozlamalari, FastAPI `UploadFile`.

## 1. Hajm: ikki qatlam

1. **nginx.** `client_max_body_size` server yoki location blokida beriladi. Hujjatga ko'ra standart qiymati `1m`, oshsa mijozga `413` qaytadi. Qiymat ilovadagi limitdan biroz katta qo'yiladi.
2. **Ilova.** Fayl bo'laklab o'qiladi va hisoblagich bilan cheklanadi. Limitdan oshsa, o'qish to'xtaydi, vaqtinchalik fayl o'chiriladi va `413` qaytadi. Butun fayl xotiraga yuklanmaydi.
   - Django'da xotira va so'rov hajmi sozlamalari, FastAPI'da `UploadFile` ning o'qish usuli hujjatdan olinadi.
   - Botda Telegram fayl hajmi chegarasi Bot API hujjatidan olinadi.

## 2. Tur: allowlist va magic baytlar

- Fayl kengaytmasiga ham, `Content-Type` header'iga ham ishonilmaydi. Tur faylning birinchi baytlaridan aniqlanadi va allowlist bilan solishtiriladi:

| Tur | Imzo (boshidagi baytlar) |
| --- | --- |
| JPEG | `FF D8 FF` |
| PNG | `89 50 4E 47 0D 0A 1A 0A` |
| GIF | `GIF87a` yoki `GIF89a` |
| WEBP | 0–3: `RIFF`, 8–11: `WEBP` |
| PDF | `%PDF-` |

- Office fayllari (`.xlsx`, `.docx`) faqat TZ'da kerak bo'lsa qabul qilinadi. Ular ZIP ichida turadi (`PK\x03\x04`), lekin bu imzo istalgan ZIP, `.jar`, `.apk` va makrosli `.docm`, `.xlsm` da ham bir xil. Shuning uchun imzodan keyin fayl `zipfile` bilan ochiladi:
  - `[Content_Types].xml` dagi asosiy qism turi allowlist bilan solishtiriladi: `.docx` uchun `application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml`, `.xlsx` uchun `application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml`;
  - `vbaProject.bin` bor yoki tur `macroEnabled` bo'lsa, rad etiladi;
  - ZIP bomb'ga qarshi ichidagi fayllar soni (masalan, 1000) va ochilgan umumiy hajm (`ZipInfo.file_size` yig'indisi, masalan 50 MB) ochishdan oldin cheklanadi.
- **Taqiqlanadi:**
  - SVG (ichida skript bo'lishi mumkin);
  - HTML va JS;
  - bajariladigan fayllar va arxivlar (TZ'da aniq talab bo'lmasa).
- `python-magic`, `filetype` kabi kutubxonalar faqat ruxsat bilan qo'shiladi. Standart usul — yuqoridagi jadval asosidagi kichik funksiya va uning testlari.
- **Rasm** imzodan keyin Pillow bilan ochilib, qayta kodlanadi (3-bo'lim). Bu haqiqiy tekshiruv: Pillow ocholmagan fayl rad etiladi.

## 3. Rasm

- **Katta rasm.** Hujjatga ko'ra, Pillow piksellar soni `MAX_IMAGE_PIXELS` dan oshsa ogohlantiradi, ikki baravaridan oshsa xato beradi. Loyihada pastroq limit qo'yiladi va ogohlantirish ham xato sifatida ushlanadi.
- **Aylanish.** `ImageOps.exif_transpose` EXIF Orientation bo'yicha rasmni to'g'rilaydi va bu teg o'chadi.
- **Qayta kodlash.** Rasm WEBP yoki JPEG'ga saqlanadi, EXIF metama'lumoti yangi faylga uzatilmaydi. Natijada EXIF, jumladan GPS, yo'qligi test bilan tekshiriladi.
- **O'lcham.** Asosiy rasm uchun maksimal tomon beriladi, masalan 1600px. Kerak bo'lsa, preview ham yaratiladi, masalan 400px.
- `Image.verify()` ishlatilsa, rasm undan keyin qayta ochiladi: bu Pillow hujjatidan tekshiriladi.
- Qayta ishlash CPU'ni band qiladi. Async kodda u thread yoki process'da (`asyncio.to_thread`) yoki fon vazifasida bajariladi.

## 4. Fayl nomi va yo'l

- **Diskdagi nom:** `uuid4().hex` va aniqlangan turdan olingan kengaytma. Foydalanuvchi bergan nom yo'lda hech qachon ishlatilmaydi, shuning uchun path traversal (`../`) imkonsiz.
- **Papka:** `YYYY/MM/` bo'yicha bo'linadi, shunda bitta papkada juda ko'p fayl to'planmaydi.
- **Asl nom** bazada saqlanadi: uzunligi cheklangan, boshqaruv belgilarisiz. U faqat yuklab olishda `Content-Disposition` ga qo'yiladi, ekranlangan holda: unicode nom uchun `filename*` shakli ishlatiladi.
- **Bazadagi yozuv:** egasi, yo'l, tur, hajm, SHA-256, yaratilgan vaqt.

## 5. Kirish huquqi

- Shaxsiy fayl (hujjat, chek, pasport nusxasi) to'g'ridan-to'g'ri URL bilan berilmaydi. Ilova avval egasini tekshiradi (X-06), keyin faylni nginx orqali beradi ([saqlash.md](saqlash.md), 3-bo'lim) yoki muddatli havola qaytaradi (S3 presigned URL).
- Ommaviy fayllar (mahsulot rasmi) alohida papkada turadi.

## 6. Testlar

- **Hajm:** limitdan katta fayl → `413`, vaqtinchalik fayl qolmaydi.
- **Tur:** kengaytmasi `.jpg`, ichi PDF yoki HTML bo'lgan fayl rad etiladi. SVG rad etiladi. Bo'sh fayl rad etiladi. Office qabul qilinsa: `.docx` nomli oddiy ZIP, `vbaProject.bin` li `.docm` va ochilgan hajmi chegaradan katta ZIP rad etiladi.
- **Rasm:** EXIF va GPS olib tashlangan, o'lcham kichraytirilgan, juda katta rasm rad etiladi.
- **Nom:** `../../etc/passwd` va unicode nom bilan ham fayl uuid nom bilan saqlanadi.
- **Huquq:** boshqa foydalanuvchining fayli `404` yoki `403` qaytaradi.
