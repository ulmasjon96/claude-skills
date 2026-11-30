# PDF: chek, faktura, hisobot, shartnoma

## 1. Yuridik chegara

- **Chek.** Skill yaratgan PDF fiskal chek emas. Qonun bo'yicha fiskal chek kerak bo'lsa, u ro'yxatdan o'tgan kassa yoki operator orqali beriladi. Bunday holatda PDF "to'lov tasdig'i" yoki "buyurtma kvitansiyasi" deb nomlanadi. Bu foydalanuvchiga aytiladi.
- **Faktura.** Soliq uchun rasmiy elektron hisob-faktura bu skill doirasida emas: buning uchun operator API'si kerak. PDF faktura faqat ma'lumot uchun.
- **Shartnoma.** Shartnoma matnini Claude to'qimaydi. Matnni foydalanuvchi yoki mijoz beradi, skill faqat shablonga joylaydi va o'zgaruvchilarni (ism, summa, sana) qo'yadi.
- **Rekvizitlar.** Kompaniya nomi, STIR, bank, hisob raqami sozlamada yoki bazada turadi va mijozdan olinadi. Kodga va shablonga yozilmaydi.

## 2. Vosita tanlash

Kutubxonalar faqat ruxsat bilan qo'shiladi. Har birining o'rnatish talablari rasmiy hujjatdan o'qiladi:

| Vosita | Qachon | Rasmiy hujjat |
| --- | --- | --- |
| WeasyPrint | HTML va CSS shablon kerak (chek, faktura ko'rinishi). Tizim kutubxonalari kerak, Dockerfile'ga ham qo'shiladi | https://doc.courtbouillon.org/weasyprint/stable/ |
| ReportLab | Tizim bog'liqligisiz, oddiy jadval va hisobotlar | https://docs.reportlab.com/ |
| Brauzer orqali PDF (Playwright, Puppeteer) | Loyihada allaqachon bo'lsa (Node) | https://playwright.dev/ |

Tanlov AskUserQuestion bilan so'raladi. Tavsiya: HTML shablon kerak va Docker bor bo'lsa WeasyPrint, aks holda ReportLab.

## 3. Shablon

- **Fayl:** shablon alohida turadi, masalan `templates/hujjatlar/<tur>.html` (Jinja2 yoki Django template) va `<tur>.css`. ReportLab'da u alohida modul bo'ladi, ma'lumot yig'adigan servisdan ajratiladi.
- **Kontekst:** shablon faqat tayyor kontekstni ko'rsatadi. Hisob-kitob (jami, QQS, chegirma) servisda bajariladi va test qilinadi.
- **Avtoekranlash yoqiq:** foydalanuvchi kiritgan matn HTML sifatida bajarilmaydi.
- **Tashqi resurslar yuklanmaydi** (SSRF va lokal fayl o'qish). Avtoekranlash `src`, `href` va CSS `url()` dagi manzilni to'xtatmaydi:
  - shrift, rasm va CSS faqat loyihadagi `assets/` papkadan olinadi. Foydalanuvchi kiritgan URL yoki yo'l shablonga qo'yilmaydi, foydalanuvchi rasmi kerak bo'lsa, u server tomonida o'qilib `data:` URI qilib beriladi;
  - WeasyPrint'da `base_url` `assets/` ga ko'rsatadi. Maxsus `url_fetcher` faqat `assets/` ichidagi fayllarni va `data:` ni qaytaradi, `http(s)://`, boshqa `file://` va papkadan tashqari yo'llarni rad etadi. Standart fetcher bularning hammasini o'qiydi. Rasmiy hujjatning "Security" bo'limi tekshiriladi;
  - Playwright'da sahifa `set_content` bilan ochiladi va tarmoq `page.route("**/*", ...)` orqali bloklanadi: faqat `data:` va `assets/` ruxsat;
  - test: shablonga `file:///etc/hostname` va `http://127.0.0.1/` manzilli rasm qo'yilsa, ular yuklanmaydi.
- **Sahifa:** A4. Maydonlar, sahifa raqami va sarlavha `@page` qoidalari bilan beriladi (WeasyPrint hujjatidan).
- **Formatlar:**
  - sana va summa: `~/.claude/umumiy/ozbekiston.md`, 2–3-bo'limlar;
  - summa so'z bilan: [summa.md](summa.md);
  - hujjat tili foydalanuvchi tilida, matnlar i18n orqali.

## 4. Shrift

- Kirill, o'zbek lotin (`oʻ`, `gʻ`, `ʼ`) va o'zbek kirill (`ў`, `қ`, `ғ`, `ҳ`) harflarini qo'llaydigan TTF yoki OTF shrift ishlatiladi. Nomzodlar: DejaVu Sans, Noto Sans, PT Sans.
- Shrift fayli loyihaga `assets/fonts/` ga litsenziya fayli bilan qo'yiladi. Litsenziya shriftning rasmiy sahifasidan tekshiriladi. Tizimdagi shriftga ishonilmaydi, chunki serverda u bo'lmasligi mumkin.
- PDF'ga shrift ichiga joylanadi (embed): WeasyPrint `@font-face` bilan, ReportLab'da TTF ro'yxatdan o'tkaziladi. Usuli hujjatdan olinadi.
- **Sinov hujjati:** barcha maxsus harflar bilan bitta PDF yaratiladi: `Oʻzbekiston, gʻalla, maʼno, Ўзбекистон, қ ғ ҳ, Ёё, №`. Foydalanuvchi uni ochib, kvadrat yoki bo'sh belgi yo'qligini tekshiradi.

## 5. Raqamlash va o'zgarmaslik

- **Faktura raqami.** Raqam takrorlanmaydi: bazada `UNIQUE`, tranzaksiya ichida ketma-ketlik (sequence) yoki yil bo'yicha hisoblagich bilan beriladi. Format: `YYYY-NNNNN`. Bekor qilingan hujjat raqamini saqlab qoladi va holati `bekor` bo'ladi.
- **O'zgarmaslik.** Berilgan hujjat qayta yaratilmaydi va o'zgartirilmaydi.
  - Fayl saqlanadi (`/fayl-yuklash`) va uning SHA-256 hash'i bazaga yoziladi.
  - Tuzatish kerak bo'lsa, yangi versiya yoki tuzatuvchi hujjat chiqariladi.
- **Kirish huquqi.** Hujjatni faqat uning egasi va admin yuklab oladi: `xavfsizlik.md`, X-06 (IDOR).

## 6. Testlar

- Servis: summalar, QQS, chegirma va yaxlitlash. Pul bilan bog'liq kod birinchi navbatda test qilinadi (`testlar.md`, 2-bo'lim).
- Shablon: HTML yoki kontekst natijasida summa, so'z bilan yozilgan summa, sana va rekvizitlar bor.
- PDF: natija `%PDF-` bilan boshlanadi va bo'sh emas. Matnni ajratib tekshirish kerak bo'lsa, kutubxona (`pypdf`) faqat ruxsat bilan qo'shiladi.
- Raqamlash: bir vaqtda ikkita hujjat yaratilganda raqamlar takrorlanmaydi.
