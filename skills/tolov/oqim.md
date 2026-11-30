# To'lov oqimi: modellar, holatlar, idempotentlik va testlar

Provayderga xos maydon va kodlar provayder faylida va uning rasmiy hujjatida. Bu fayldagi qoidalar hamma provayderga umumiy.

## 1. Modellar

Nomlar loyiha uslubiga moslanadi. Mavjud buyurtma modeli bo'lsa, u ishlatiladi.

| Model | Asosiy maydonlar | Cheklovlar |
| --- | --- | --- |
| Buyurtma (`Order`) | `id`, foydalanuvchi, `amount` (tiyinda, butun son), `status`, vaqtlar | `amount > 0` |
| To'lov tranzaksiyasi (`PaymentTransaction`) | `provider`, `provider_txn_id`, buyurtma, `amount`, provayder holati, provayder vaqtlari (yaratish, bajarish, bekor qilish), bekor qilish sababi, `created_at`, `updated_at` | `UNIQUE(provider, provider_txn_id)` |

- **Summa:** faqat butun son, tiyinda (`so'm × 100`). `float` ishlatilmaydi. Ko'rsatishda so'mga aylantiriladi.
- **Kiruvchi so'rov:** maxfiy maydonlarsiz audit uchun saqlanadi yoki loglanadi (`integratsiya.md`, 4-bo'lim).

## 2. Buyurtma holatlari

| Holat | Ma'nosi | Kimdan o'tadi |
| --- | --- | --- |
| `created` | Buyurtma yaratildi | — |
| `pending` | To'lov boshlandi (tranzaksiya yaratildi) | `created` |
| `paid` | Pul tushdi | `pending` |
| `cancelled` | To'lovsiz bekor qilindi | `created`, `pending` |
| `refunded` | To'langandan keyin qaytarildi | `paid` |

- Provayder holati bu holatga provayder faylidagi jadval bo'yicha o'giriladi.
- Ruxsat etilmagan o'tish rad etiladi va provayderga uning protokolidagi xato qaytadi.
- O'tish bitta DB tranzaksiyasida, buyurtma qatori bloklangan holda bajariladi.

## 3. Idempotentlik va xizmatni berish

- Provayder bir xil so'rovni bir necha marta yuborishi mumkin. Takroriy so'rovga birinchi so'rovdagi javob qaytadi, holat o'zgarmaydi.
- Buyurtma `paid` bo'lganda bajariladigan ishlar (mahsulotni berish, xabar, chek) **bir marta** bajariladi:
  - ular holat o'zgargan tranzaksiya ichida navbatga yoziladi (outbox) yoki "bajarildi" belgisi bilan tekshiriladi;
  - fon vazifasi ularni bajaradi.
- Bitta buyurtmaga bir vaqtning o'zida bir nechta faol tranzaksiya bo'lishi mumkinmi, bu provayder hujjatidan aniqlanadi va testga yoziladi.

## 4. Xavfsizlik

- Auth yoki imzo tekshiruvi har qanday mantiqdan oldin bajariladi.
- Summa bazadagi buyurtma summasi bilan solishtiriladi.
- Buyurtma ID'si orqali boshqa foydalanuvchining buyurtmasini to'lab bo'lmaydi.
- Endpoint faqat HTTPS orqali ishlaydi. Production kaliti faqat serverdagi `.env` da turadi.

## 5. Testlar

Har bir provayder metodi uchun kamida quyidagilar:

1. Auth yoki imzo noto'g'ri: provayder xatosi qaytadi, bazada hech narsa o'zgarmaydi.
2. Noma'lum metod yoki noto'g'ri so'rov formati.
3. Mavjud bo'lmagan buyurtma va noto'g'ri summa.
4. To'liq muvaffaqiyatli oqim: tekshiruv, yaratish, bajarish, buyurtma `paid`.
5. Har bir metodni takroriy chaqirish: javob birinchisi bilan bir xil, holat ikkinchi marta o'zgarmaydi.
6. Bekor qilish: bajarilmagan va bajarilgan tranzaksiya, buyurtma holati.
7. Ruxsat etilmagan holat o'tishi.
8. Xizmat bir marta berilishi: `paid` dan keyin takroriy so'rov ikkinchi marta mahsulot bermaydi.

## 6. Telegram Payments (bot uchun)

Rasmiy hujjat: https://core.telegram.org/bots/payments va https://core.telegram.org/bots/api (`sendInvoice`, `answerPreCheckoutQuery`, `LabeledPrice`).

- Provider token BotFather'dan olinadi va `.env` da turadi.
- To'lov `sendInvoice` bilan boshlanadi: shu paytda buyurtma `created → pending` (2-bo'lim jadvali).
- `pre_checkout_query` ga 10 soniya ichida `answerPreCheckoutQuery` bilan javob berilishi kerak, aks holda tranzaksiya bekor bo'ladi. Shu yerda buyurtma va summa tekshiriladi: buyurtma `pending` va summa mos bo'lsa `ok=True`, aks holda `ok=False` va sabab. `pre_checkout_query` buyurtma holatini o'zgartirmaydi.
- Xizmat faqat `successful_payment` xabari kelgandan keyin beriladi: `pending → paid`, bitta DB tranzaksiyasida (2-bo'lim). Uning to'lov ID'si `provider_txn_id` sifatida saqlanadi va idempotentlik shu bilan ta'minlanadi: shu ID bilan takror kelgan xabar holatni o'zgartirmaydi va xizmatni ikkinchi marta bermaydi.
- Summa birligi (`LabeledPrice.amount`) va o'zbek provayderlari ro'yxati rasmiy hujjatdan va BotFather'dan aniqlanadi. Click hujjatida ham alohida bo'lim bor: https://docs.click.uz/ ("Оплата через Telegram").
