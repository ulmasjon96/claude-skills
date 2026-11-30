# Click

Rasmiy hujjat: https://docs.click.uz/. Kerakli bo'limlar:

| Bo'lim | Sahifa | Nima uchun |
| --- | --- | --- |
| Shop API | `/shop-api`, `/shop-api/requests`, `/shop-api/errors` | Click merchant serveriga yuboradigan `Prepare` va `Complete` so'rovlari, imzo, xato kodlari |
| Merchant API | `/merchant-api`, `/merchant-api/requests`, `/merchant-api/errors` | Merchant Click'ga yuboradigan so'rovlar (holatni tekshirish, bekor qilish) |
| To'lov havolasi | `/click-button` | Foydalanuvchini to'lov sahifasiga yuborish |
| Karta orqali to'lov | `/click-pay-by-card` | Saytda karta bilan to'lov |
| Telegram | `/additional/telegram-payments` | Telegram Payments orqali to'lov |

## Nima tasdiqlangan

- Bosh sahifaga ko'ra, to'lovni qabul qiluvchi tomon Shop API bo'limida yozilgan `Prepare` va `Complete` so'rovlarini amalga oshirishi kerak.

## Nima rasmiy hujjatdan o'qiladi (bu yerda yozilmagan)

- `Prepare` va `Complete` dagi maydonlar va ularning turlari;
- **summa birligi va formati:** so'mmi yoki tiyinmi, butun yoki kasr son, satr yoki raqam. Summa `Decimal(str(qiymat))` bilan o'qiladi, `float` ishlatilmaydi, so'ng tiyinga o'giriladi (`oqim.md`, 1-bo'lim) va kasr tiyin qolsa rad etiladi. Kodda o'zgaruvchi nomi birlikni ko'rsatadi: `amount_tiyin`. Buyurtma summasi bilan tiyinda solishtiriladi;
- imzo formulasi: qaysi maydonlar, qaysi tartibda va qaysi algoritm bilan;
- javob maydonlari va xato kodlari jadvali;
- `action` qiymatlari va takroriy so'rovdagi xulq;
- to'lov havolasi formati va parametrlari;
- sandbox yoki test rejimi.

## Agar hujjat o'qilmasa

`docs.click.uz` sahifalari avtomatik o'qishda umumiy bosh sahifani qaytarishi mumkin. Bunday holda:

1. Foydalanuvchidan Shop API sahifalarini brauzerda ochib, "Requests" va "Errors" bo'limlari matnini chatga joylash so'raladi. Click bergan spetsifikatsiya fayli ham bo'ladi.
2. Matn kelguncha webhook kodi yozilmaydi. Model, migratsiya va holatlar jadvalini (`oqim.md`) tayyorlab qo'yish mumkin.

## `.env.example`

Nomlar hujjatdagi parametrlarga mos tanlanadi, masalan:

```text
# Click: kabinetdagi servis ma'lumotlari
CLICK_SERVICE_ID=
CLICK_MERCHANT_ID=
CLICK_SECRET_KEY=
```
