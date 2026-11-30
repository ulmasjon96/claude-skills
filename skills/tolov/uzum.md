# Uzum Bank

Rasmiy hujjat portali: https://developer.uzumbank.uz/ (inglizcha: `/en/`). Unda ikki yo'nalish bor:

| Yo'nalish | Sahifa | Tavsif (portaldagi) |
| --- | --- | --- |
| Merchant | `/merchant/` | Uzum Bank ilovasidan to'lov qabul qilish: mijoz servisni tanlaydi, maydonlarni to'ldiradi, merchant serveri to'lov bo'yicha webhook'larni qayta ishlaydi |
| Checkout | `/checkout` | Sayt, ilova yoki bot uchun to'lov formasi: karta bilan to'lov, kartani bog'lash, qaytarish, holatlar, fiskalizatsiya (OpenAPI) |

## Qaysi yo'nalish

- Foydalanuvchi to'lovni **Uzum Bank ilovasi ichida** qiladi va merchant faqat webhook'larni qabul qiladi: **Merchant**.
- To'lov **sayt yoki botdan** boshlanadi va merchant to'lov sessiyasini o'zi yaratadi: **Checkout**.

Tanlov AskUserQuestion bilan tasdiqlatiladi.

## Nima rasmiy hujjatdan o'qiladi (bu yerda yozilmagan)

- auth usuli va kalitlar;
- webhook yoki API metodlari, maydonlari va javob formati;
- **summa birligi va formati:** so'mmi yoki tiyinmi, butun yoki kasr son, satr yoki raqam. Summa `Decimal(str(qiymat))` bilan o'qiladi, `float` ishlatilmaydi, so'ng tiyinga o'giriladi (`oqim.md`, 1-bo'lim) va kasr tiyin qolsa rad etiladi. Kodda o'zgaruvchi nomi birlikni ko'rsatadi: `amount_tiyin`. Buyurtma summasi bilan tiyinda solishtiriladi;
- tranzaksiya holatlari va ularning buyurtma holatiga mosligi (`oqim.md`, 2-bo'lim);
- xato kodlari, takroriy so'rovdagi xulq, test muhiti.

## Agar hujjat o'qilmasa

Portal sahifalari brauzerda JS bilan yuklanadi, shuning uchun avtomatik o'qishda bo'sh chiqishi mumkin. Bunday holda:

1. Foydalanuvchidan tanlangan yo'nalish sahifasini brauzerda ochib, kerakli bo'limlarni chatga joylash so'raladi. Uzum bergan spetsifikatsiya yoki OpenAPI fayli ham bo'ladi.
2. Matn kelguncha integratsiya kodi yozilmaydi.

## `.env.example`

Nomlar hujjatdagi parametrlarga mos tanlanadi, masalan:

```text
# Uzum Bank: kabinetdan olinadigan ma'lumotlar
UZUM_MERCHANT_ID=
UZUM_SECRET_KEY=
```
