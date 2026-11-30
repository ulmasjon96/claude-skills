# SMS provayderlar: Eskiz va Playmobile

Endpoint, auth, maydon, status va xato kodlari **faqat rasmiy hujjatdan** olinadi (`~/.claude/umumiy/integratsiya.md`, 1-bo'lim). Bu faylda faqat qayerdan va nimani o'qish kerakligi yozilgan.

## 1. Eskiz

- Manbalar: https://eskiz.uz/, API hujjati Postman'da: https://documenter.getpostman.com/view/663428/RzfmES4z.
- **Avtomatik o'qib bo'lmaydi:** sayt WebFetch'ga 403 qaytaradi, Postman sahifasi esa faqat JavaScript bilan ochiladi. Shuning uchun har gal foydalanuvchidan so'raladi:
  - hujjatni brauzerda ochib, kerakli bo'limlarni chatga joylash;
  - yoki Postman'dan eksport qilingan collection JSON faylini berish;
  - yoki mijoz kabinetidagi API bo'limidan matn.
- **O'qilishi kerak:**
  - auth: login, token, token muddati va uni yangilash;
  - SMS yuborish: yo'l, maydonlar, telefon formati, yuboruvchi nomi;
  - status: callback yoki so'rov orqali;
  - xato kodlari va limitlar;
  - test rejimi;
  - matn shablonlari moderatsiyadan o'tishi kerakmi.
- Auth token bilan bo'lsa, token keshda saqlanadi va faqat muddati tugaganda yoki auth xatosida yangilanadi. Har SMS oldidan login qilinmaydi.

## 2. Playmobile

- Manba: https://wiki.playmobile.uz/doku.php/ru/start → "Интеграция с сервисом API" → "Интеграция по HTTP".
- Wiki sahifasi uzoq vaqt yangilanmagan bo'lishi mumkin. Mijozga shartnoma bilan berilgan spetsifikatsiya bo'lsa, u ustun turadi. Farq bo'lsa, foydalanuvchiga aytiladi.
- **O'qilishi kerak:**
  - yuborish manzili va auth usuli;
  - `messages` tuzilishi;
  - xabar ID (bizning ID'miz, takroriy yuborishni aniqlash uchun);
  - yuboruvchi (originator);
  - status callback: partner URL, statuslar ro'yxati;
  - xato javobi formati.
- **Test rejimi** wiki'da topilmadi. Har gal provayderdan yoki mijozdan so'raladi. Javob bo'lmasa, faqat bizning test rejimimiz ishlatiladi ([otp.md](otp.md), 5-bo'lim).
- Status callback kiruvchi webhook hisoblanadi: `integratsiya.md`, 4-bo'lim. Imzo yoki auth usuli hujjatda bo'lmasa, URL'ga yashirin token qo'shiladi va IP allowlist provayderdan so'raladi.

## 3. Kod tuzilishi

- **Interfeys:** `SmsProvider.send(telefon, matn, xabar_id) -> natija` (provayder ID, holat, xato). Implementatsiyalar:
  - `EskizProvider`;
  - `PlaymobileProvider`;
  - `TestProvider`: hech narsa yubormaydi.
- **Tanlash:** `SMS_PROVAYDER` (`eskiz | playmobile | test`).
- **Kalitlar:** login, parol, token va yuboruvchi nomi `.env` da turadi. O'zgaruvchi nomlari provayderning auth usuliga qarab hujjat o'qilgandan keyin belgilanadi. `.env.example` ga faqat nomlar yoziladi.
- **Chiquvchi so'rov:** timeout, retry faqat idempotent holatda va xabar ID bilan (`integratsiya.md`, 3-bo'lim).
- Har yuborish loglanadi:
  - yoziladi: provayder, xabar ID, holat, davomiylik;
  - yozilmaydi: kod va matn;
  - telefon qisman yashiriladi: `ozbekiston.md`, 1-bo'lim.
- Xabarlar tarixi kerak bo'lsa, bazada saqlanadi: xabar ID, telefon hash'i, holat, vaqtlar. Statuslar callback'dan yangilanadi.

## 4. Matn va uzunlik

- **Segmentlar.** Lotin harfli SMS GSM-7 kodlashda bitta segmentga 160 belgigacha sig'adi. Kirill yoki maxsus belgi bo'lsa (UCS-2), 70 belgigacha. Uzun matn bir nechta segmentga bo'linadi va qimmatroq turadi.
- **Apostrof.** O'zbek lotin matnidagi `ʻ` (U+02BB) GSM-7 da yo'q va butun xabarni UCS-2 ga o'tkazadi. SMS matnida oddiy apostrof (`'`) ishlatiladi.
- **OTP matni** qisqa bo'ladi: kod, maqsad va "kodni hech kimga aytmang" ogohlantirishi. Tili foydalanuvchi tilida. Provayder shablon moderatsiyasini talab qilsa, matn tasdiqlangan shablonga aynan mos bo'ladi. Shablonni mijoz kabinetda tasdiqlatadi.
