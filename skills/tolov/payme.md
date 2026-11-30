# Payme (Payme Business) Merchant API

Rasmiy hujjat: https://developer.help.paycom.uz/. Pastdagi faktlar shu hujjatdan o'qilgan. Kod yozishdan oldin ular yana bir bor tekshiriladi, "tekshirilmagan" bandlar esa albatta o'qiladi.

| Bo'lim | Sahifa |
| --- | --- |
| Protokol va so'rov formati | `/protokol-merchant-api/`, `/protokol-merchant-api/format-zaprosa` |
| Umumiy xatolar | `/protokol-merchant-api/obschie-oshibki` |
| Metodlar va ularning xatolari | `/metody-merchant-api/`, `/metody-merchant-api/oshibki-errors` |
| Ma'lumot turlari, holatlar, sabablar | `/metody-merchant-api/tipy-dannykh` |
| To'lov tugmasi va QR | `/initsializatsiya-platezhey/generatsiya-knopki-oplaty-i-qr-koda` |
| Sandbox | `/pesochnitsa/` |
| Kassa ID va kalit | `/poisk-klyucha-i-id-kassy-v-lichnom-kabinete/` |

## Protokol

- Payme merchant serveriga **JSON-RPC 2.0** so'rovlarini yuboradi: HTTPS orqali `POST`, faqat nomlangan parametrlar bilan. So'rov obyekti: `method`, `params`, `id`.
- Javob doim **HTTP 200** bilan qaytadi. Boshqa status kodini Payme `-32400` xatosi deb hisoblaydi.
- Auth `Authorization: Basic ...` header'i orqali tekshiriladi. **Tekshirilmagan:** login va parol nima ekani. Bu "Поиск ключа-пароля от кассы" sahifasidan o'qiladi. Kassa ikkita kalit beradi: `key` (production) va `TEST_KEY` (sandbox).

## Metodlar

`CheckPerformTransaction`, `CreateTransaction`, `PerformTransaction`, `CancelTransaction`, `CheckTransaction`, `GetStatement`, `SetFiscalData`. Har birining parametrlari va javob maydonlari o'z sahifasidan olinadi.

## Holatlar va sabablar

| `state` | Ma'nosi | Buyurtma holati (`oqim.md`) |
| --- | --- | --- |
| `1` | Yaratildi, tasdiq kutilmoqda | `pending` |
| `2` | Muvaffaqiyatli bajarildi | `paid` |
| `-1` | Bajarilmasdan bekor qilindi | `cancelled` |
| `-2` | Bajarilgandan keyin bekor qilindi | `refunded` |

- Bekor qilish sabablari (`reason`): `1`, `2`, `3`, `4` (timeout), `5` (pulni qaytarish), `10` (noma'lum). Ma'nosi `tipy-dannykh` sahifasida.
- **Timeout:** tranzaksiya yaratilgandan 12 soat (43 200 000 ms) o'tib bajarilmasa, `-1` holatiga o'tadi, sababi `4`.
- **Summa:** `amount` tiyinda, musbat butun son.

## Xatolar

| Kod | Ma'nosi |
| --- | --- |
| `-32300` | So'rov `POST` emas |
| `-32700` | JSON'ni o'qib bo'lmadi |
| `-32600` | Majburiy maydon yo'q yoki turi noto'g'ri |
| `-32601` | Metod topilmadi (nomi `data` da) |
| `-32504` | Huquq yetarli emas (auth) |
| `-32400` | Tizim xatosi |
| `-31001` | Noto'g'ri summa |
| `-31003` | Tranzaksiya topilmadi |
| `-31007` | Bekor qilib bo'lmaydi: xizmat to'liq berilgan |
| `-31008` | Amalni bajarib bo'lmaydi: holat ruxsat bermaydi |
| `-31050`…`-31099` | `account` dagi xato (buyurtma yoki foydalanuvchi topilmadi). `message` lokalizatsiya qilingan va majburiy, `data` da `account` maydoni nomi |

## Idempotentlik va sandbox

- **Takroriy chaqiruv:** `CreateTransaction`, `PerformTransaction` va `CancelTransaction` ga birinchi so'rovdagi javob qaytadi. Sandbox buni alohida tekshiradi.
- **Sandbox:** https://test.paycom.uz. Kassa kabinetida endpoint URL kiritiladi, sandbox'da kassa ID va `TEST_KEY` ishlatiladi.
- **Chek yuborish manzili:**
  - production: `https://checkout.paycom.uz`;
  - sandbox: `https://test.paycom.uz`.

## To'lov sahifasi

- To'lov tugmasi `https://checkout.paycom.uz/` ga `POST` qilinadigan forma orqali ishlaydi.
- Yashirin maydonlar: `merchant`, `account[order_id]`, `amount`, `lang` (`ru`, `uz`, `en`). Ixtiyoriy maydonlar: `callback`, `callback_timeout`, `description`, `detail`, `button`.
- JS vidjet va QR kod uchun skript va chaqiruv shakli hujjatdagidek olinadi.
- **Tekshirilmagan:** `GET` orqali havola shakli. U `/initsializatsiya-platezhey/` dagi tegishli sahifadan o'qiladi.

## `.env.example`

```text
# Payme: kassa ID. Test (sandbox) va production kalitlari alohida (integratsiya.md, 2-bo'lim)
PAYME_MERCHANT_ID=
# production kaliti (kabinetdan)
PAYME_KEY=
# sandbox kaliti (TEST_KEY)
PAYME_TEST_KEY=
# sandbox yoki production: standart qiymat yo'q
PAYME_ENV=
# https://test.paycom.uz (sandbox) yoki https://checkout.paycom.uz (production): standart qiymat yo'q
PAYME_CHECKOUT_URL=
```

- Kalit `PAYME_ENV` bo'yicha tanlanadi: `sandbox` da `PAYME_TEST_KEY`, `production` da `PAYME_KEY`. Bitta o'zgaruvchiga goh test, goh production kaliti yozilmaydi.
- **Ishga tushishda tekshiruv** (sozlama validatori). Quyidagi shartlardan birortasi bajarilsa, ilova xato bilan to'xtaydi. Aks holda nusxalangan sozlama bilan production to'lovlari sandbox'ga ketishi mumkin:
  1. `PAYME_ENV` bo'sh yoki `sandbox` va `production` dan boshqa qiymat;
  2. `PAYME_ENV=production`, lekin `PAYME_KEY` bo'sh yoki `PAYME_CHECKOUT_URL` hosti `test.` bilan boshlanadi;
  3. `PAYME_ENV=sandbox`, lekin `PAYME_TEST_KEY` bo'sh yoki `PAYME_CHECKOUT_URL` hosti `test.` bilan boshlanmaydi (sandbox'da production manzili).
  Host `urlsplit(url).hostname` bilan olinadi, butun satrdan `test.` qidirilmaydi. Testlar: har shart uchun alohida holat (sozlama yuklanmaydi) va to'g'ri `sandbox` hamda `production` sozlamalari (yuklanadi).
