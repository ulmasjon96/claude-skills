# OTP: kod yuborish va tekshirish

Asos: `~/.claude/umumiy/redis.md` (4–6-bo'limlar), `~/.claude/umumiy/xavfsizlik.md` (X-08, X-16), `~/.claude/umumiy/ozbekiston.md` (1-bo'lim).

## 1. Sozlamalar

Qiymatlar sozlamada turadi (`.env` orqali o'zgartirsa bo'ladi), standartlari:

| Nom | Standart | Ma'nosi |
| --- | --- | --- |
| Kod uzunligi | 6 | raqam |
| Muddat (TTL) | 300 s | kod amal qilish vaqti |
| Urinishlar | 5 | shundan keyin kod bekor qilinadi |
| Qayta yuborish | 60 s | bitta telefonga ketma-ket yuborish oralig'i |
| Telefon limiti | 5 / soat, 10 / kun | |
| IP limiti | 20 / soat | |
| Umumiy kunlik limit | mijoz bilan kelishiladi | SMS byudjetini hujumdan himoya qiladi |

## 2. Yuborish: `POST /auth/otp/yubor`

1. Telefon normallanadi (`ozbekiston.md`). Formatga mos kelmasa, `422`.
2. Barcha limitlar tekshiriladi (`redis.md`, 5-bo'lim). Oshsa, `429` va `Retry-After`. Telefon raqami uchun ham, IP uchun ham alohida hisoblagich bor.
3. Kod yaratiladi: `f"{secrets.randbelow(10**6):06d}"`. `random` ishlatilmaydi.
4. Saqlanadi: `HMAC-SHA256(OTP_KALIT, telefon + ":" + kod)`, urinishlar soni 0 va TTL bilan. Kodning o'zi saqlanmaydi. `OTP_KALIT` `.env` da turadi.
   - Redis kaliti: `<loyiha>:otp:<telefon HMAC'i>`.
   - Redis bo'lmasa, baza jadvali: telefon hash'i, kod hash'i, `expires_at`, urinishlar, `used_at`.
5. Yangi kod eskisini almashtiradi: bitta telefonda bir vaqtda faqat bitta faol kod bo'ladi.
6. SMS yuboriladi ([provayderlar.md](provayderlar.md), 3-bo'lim).
7. Javob har doim bir xil: "Kod yuborildi". Raqam bazada bor-yo'qligi bilinmaydi.

## 3. Tekshirish: `POST /auth/otp/tekshir`

0. Limitlar (`~/.claude/umumiy/xavfsizlik.md`, X-08; hisoblagichlar `redis.md`, 5-bo'lim), kod solishtirishdan oldin:
   - IP bo'yicha hisoblagich: bir IP'dan turli raqamlarga urinish cheklanadi;
   - telefon bo'yicha muvaffaqiyatsiz urinishlarning kunlik hisoblagichi. U yangi kod yuborilganda **nolga tushmaydi**: aks holda har yangi kodga 5 tadan urinib, cheksiz taxmin qilish mumkin;
   - chegaradan keyin telefon vaqtincha qulflanadi, kechikish har qulfda ortadi (chegara va muddat sozlamada). Oshsa `429` va `Retry-After`, javob matni bir xil;
   - muvaffaqiyatli kirishda telefon hisoblagichi tozalanadi, IP hisoblagichi o'z muddati bilan tugaydi.
1. Telefon normallanadi va yozuv o'qiladi. Yozuv yo'q yoki muddati o'tgan bo'lsa, umumiy xato: "Kod noto'g'ri yoki muddati o'tgan".
2. Urinish atomik oshiriladi (`INCR` yoki `UPDATE ... SET urinish = urinish + 1 ... RETURNING`). Chegaradan oshsa, yozuv o'chiriladi va "Yangi kod so'rang" javobi qaytadi.
3. Kiritilgan kodning HMAC'i saqlangani bilan `hmac.compare_digest` orqali solishtiriladi.
4. To'g'ri bo'lsa, yozuv **atomik o'chiriladi** (bir martalik) va sessiya yoki token faqat o'chirish haqiqatan bajarilgan so'rovga beriladi: Redis'da `DEL` 1 qaytarsa, bazada `UPDATE ... SET used_at = now() WHERE id = :id AND used_at IS NULL RETURNING id` qator qaytarsa. Shunda bir vaqtdagi ikki to'g'ri so'rovdan faqat bittasi sessiya oladi (`~/.claude/umumiy/redis.md`, 4-bo'lim).
5. Har natija loglanadi: telefon yashirilgan, kod yozilmaydi.

## 4. Redis ishlamasa

Fail-closed: kod yuborilmaydi va tekshirilmaydi, foydalanuvchiga "keyinroq urinib ko'ring" deyiladi. Xato monitoringga yuboriladi (`/monitoring`).

## 5. Test rejimi

- `SMS_PROVAYDER=test` bo'lsa, `TestProvider` ishlaydi: SMS yuborilmaydi. Test rejimini yoqadigan yagona o'zgaruvchi shu: production himoyasi faqat uni tekshiradi.
- Kod faqat `ENV=local` da logga chiqadi.
- Ilova ishga tushganda tekshiruv bor: `ENV=production` va test rejimi birga yoqilgan bo'lsa, ilova xato bilan to'xtaydi.
- Qat'iy "sehrli" kod (masalan, `000000`) qo'yilmaydi. Do'kon tekshiruvi (App Store) uchun kerak bo'lsa, bu alohida xavf sifatida foydalanuvchiga aytiladi va faqat ruxsat bilan, aniq raqamlar ro'yxati uchun qilinadi.

## 6. Bot uchun muqobil

Telegram botda telefon raqamini Bot API'ning kontakt so'rash tugmasi bilan olish mumkin. Tugma va maydon nomlari `core.telegram.org/bots/api` dan tekshiriladi.
- Bunda `contact.user_id` xabar yuborgan foydalanuvchining ID'siga teng bo'lishi shart: boshqa birovning kontaktini yuborish mumkin.
- Kontakt orqali olingan raqam uchun SMS kerak emas. Bu foydalanuvchiga taklif qilinadi.

## 7. Testlar

Provayder mock qilinadi, vaqt soxtalashtiriladi. Quyidagi testlar yoziladi:
- telefonni normallash (jadval ko'rinishida);
- qayta yuborish oralig'i, soatlik va kunlik limit, IP limiti;
- muddati o'tgan kod;
- urinishlar oshganda kod bekor bo'lishi;
- `tekshir` da IP limiti; yangi kod so'ralganda telefonning kunlik muvaffaqiyatsiz hisoblagichi saqlanishi; chegaradan keyin qulf va `Retry-After`;
- kod bir marta ishlatilishi;
- noto'g'ri kod va ro'yxatda yo'q raqamga bir xil javob;
- Redis ishlamaganda rad etish;
- production'da test rejimi ilovani to'xtatishi.
