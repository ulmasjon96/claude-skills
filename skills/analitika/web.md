# Web analitika: Yandex Metrika va Google Analytics 4

Hisoblagich kodi, metodlar va sozlamalar **har gal rasmiy hujjatdan** o'qiladi. Hisoblagich kodini foydalanuvchi o'z kabinetidan nusxalab beradi.

## 1. Yandex Metrika

Manbalar: https://yandex.ru/support/metrica/code/counter-spa-setup.html, https://yandex.ru/support/metrica/objects/hit.html.

- **SPA:** hisoblagich `defer: true` bilan ishga tushiriladi. Hujjatga ko'ra, bu sahifa ko'rishlarini avtomatik yuborishni o'chiradi. Keyin har marshrut o'zgarganda `ym(<ID>, 'hit', url, { title, referer })` chaqiriladi. `hit` ning eski imzosi eskirgan deb belgilangan, u ishlatilmaydi.
- **URL o'zgarmaydigan hodisalar** (tugma, forma yuborish): `ym(<ID>, 'reachGoal', '<maqsad>')`. Maqsad nomlari kabinetdagi bilan bir xil bo'ladi.
- **SPA cheklovlari** (hujjatdan): Webvisor, bosishlar xaritasi va havolalar xaritasi ishlaydi; scroll xaritasi va formalar analitikasi qo'llab-quvvatlanmaydi.
- **Webvisor** foydalanuvchi ko'rgan kontentni yozib oladi. Hujjatda input maydonlarini yashirish usuli topilmadi. Shuning uchun Webvisor standart holatda **o'chiq**. Foydalanuvchi yoqmoqchi bo'lsa, yashirish usuli rasmiy hujjatdan topiladi. Topilmasa, xavf aytiladi: formalardagi shaxsiy ma'lumot yozilishi mumkin.
- **`userParams`** ga shaxsiy ma'lumot (ism, telefon, email) yuborilmaydi.

## 2. Google Analytics 4

Manbalar: https://developers.google.com/analytics/devguides/collection/ga4/single-page-applications, PII qoidalari: https://support.google.com/analytics/answer/6366371.

- **SPA (History API):** hujjat tavsiya qiladi: GA4 interfeysidagi enhanced measurement'da "Page loads" va "Page changes based on browser history events" yoqiladi. Kodda qo'shimcha `page_view` yuborilmaydi.
- **Google Tag Manager** ishlatilsa, GA4'da avtomatik history kuzatuvi yoqilmaydi. Hujjat ogohlantiradi: aks holda sahifa ko'rishlari ikki marta hisoblanadi.
- **PII:** Google siyosati shaxsni aniqlaydigan ma'lumotni yuborishni taqiqlaydi. Bu URL yo'li va parametrlari, sahifa sarlavhasi hamda foydalanuvchi kiritgan matnlarga ham tegishli.
- **Consent mode:** rozilik banneri kerak bo'lsa, rasmiy hujjat bo'yicha ulanadi (`gtag('consent', 'default' | 'update', ...)`).

## 3. Ilovada ulash

- **ID'lar ochiq qiymat:** `VITE_METRIKA_ID`, `VITE_GA_ID`. `.env.example` ga yoziladi. Maxfiy emas, lekin kodga qattiq yozilmaydi.
- **Yuklash sharti:** skript faqat production build'da (`import.meta.env.PROD`) va ID berilgan bo'lsa, dinamik ravishda yuklanadi. Dev va testda tashqi so'rov ketmaydi.
- **Marshrut kuzatuvi** bitta joyda bo'ladi: router darajasidagi hook (`useLocation` o'zgarganda Metrika `hit`). Sahifa komponentlariga tarqatilmaydi.
- **Hodisalar ro'yxati** bitta faylda turadi: nomi, qachon yuboriladi, parametrlari. Ikkala provayderga bir xil nomlar ishlatiladi. Asosiy konversiyalar: ro'yxatdan o'tish, buyurtma, to'lov.

## 4. Shaxsiy ma'lumot yuborilmaydi

- **URL tozalash.** URL `hit` ga yuborishdan oldin tozalanadi: `token`, `code`, `email`, `phone`, `tel`, `key` kabi parametrlar olib tashlanadi. Tozalash funksiyasi bitta bo'ladi va testlanadi.
- **GA4 enhanced measurement** URL'ni o'zi yuboradi. Shuning uchun ilova URL'ida shaxsiy ma'lumot bo'lmasligi kerak (email yoki telefon query'da emas). Boshqa iloji bo'lmasa, `page_view` qo'lda yuboriladi va URL tozalanadi. Usuli hujjatdan olinadi.
- **Hodisa parametrlari:** ism, telefon, email, manzil va aniq koordinata yuborilmaydi (`/xarita`). Buyurtma summasi yuborilishi mumkin, buyurtmachi esa yo'q.
- **Huquqiy talablar** (rozilik banneri, maxfiylik siyosati matni) foydalanuvchi va mijoz bilan aniqlanadi. Huquqiy matnni Claude to'qimaydi.

## 5. Testlar

- `window.ym` va `gtag` soxta funksiya bilan almashtiriladi.
- Tekshiriladi:
  - marshrut o'zgarganda bitta `hit` yuboriladi;
  - dev rejimda skript yuklanmaydi;
  - URL tozalash funksiyasi (jadval ko'rinishida);
  - hodisa yordamchisi shaxsiy maydonlarni o'tkazmaydi.
