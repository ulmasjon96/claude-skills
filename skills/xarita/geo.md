# Geo: saqlash, masofa, qidiruv, bot va web

## 1. Koordinatalarni saqlash

- **Ustunlar:** `lat` va `lon` alohida, `Numeric(9, 6)` (taxminan 10 sm aniqlik) yoki `double precision`. Ustun nomi tartibni aniq ko'rsatadi: `coords` kabi umumiy nom ishlatilmaydi.
- **Tekshiruv** (server tomonida): `-90 ≤ lat ≤ 90`, `-180 ≤ lon ≤ 180`. Nuqta O'zbekistondan juda uzoq bo'lsa (taxminan 37–46° shimoliy kenglik, 56–74° sharqiy uzunlik), faqat ogohlantirish beriladi va loglanadi. Bu odatda tartib xatosini bildiradi.
- **Provayder chegarasida konvertatsiya.** Provayderdan kelgan yoki unga ketadigan koordinata faqat bitta joyda `(lat, lon)` ga o'giriladi: Yandex'da tartib boshqacha bo'lishi mumkin ([provayderlar.md](provayderlar.md), 1-bo'lim). Kodning qolgan qismi faqat `(lat, lon)` bilan ishlaydi.
- **Tartib testi:** Toshkent markazi uchun natija taxminan `lat ≈ 41.3`, `lon ≈ 69.2` bo'lishi kerak.

## 2. Masofa

To'g'ri chiziq bo'yicha masofa haversine formulasi bilan hisoblanadi, `R = 6371.0088` km:

```python
from math import asin, cos, radians, sin, sqrt

R_KM = 6371.0088


def masofa_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    p1, p2 = radians(lat1), radians(lat2)
    dp, dl = p2 - p1, radians(lon2 - lon1)
    a = sin(dp / 2) ** 2 + cos(p1) * cos(p2) * sin(dl / 2) ** 2
    return 2 * R_KM * asin(sqrt(a))
```

- **Testlar:**
  - bir xil nuqta → `0`;
  - 1° kenglik farqi → `111.195` km (±0.01);
  - `A→B` masofasi `B→A` ga teng.
- **Ko'p nuqta** (eng yaqin filial yoki kuryer): avval SQL'da bounding box bilan filtrlanadi. Kenglik bo'yicha `d / 111.2` gradus, uzunlik bo'yicha `d / (111.2 · cos(lat))` gradus. `(lat, lon)` ga indeks qo'yiladi. Keyin aniq masofa Python'da hisoblanadi va tartiblanadi.
- **PostGIS** yoki `earthdistance` kengaytmasi faqat ruxsat bilan va migratsiya orqali qo'shiladi.
- **Yo'l bo'yicha masofa va vaqt** (marshrut) alohida pullik API. U faqat ruxsat bilan va rasmiy hujjat o'qilgandan keyin qo'shiladi.

## 3. Manzil qidirish

- **Geocoding** (manzil → koordinata) va **teskari geocoding** server proksisi orqali qilinadi: kalit yashirin qoladi, limit va kesh nazorat qilinadi (`/kesh`, provayder siyosatiga mos TTL bilan).
- **Avtoto'ldirish** (suggest, Places Autocomplete) provayderning alohida API'si: kaliti, limiti va narxi alohida. Hujjatdan o'qiladi va ruxsat bilan qo'shiladi.
  - So'rov 3 ta belgidan keyin yuboriladi, 300 ms debounce bilan. Eski javob yangisining ustidan yozilmasligi uchun so'rov bekor qilinadi.
- Kiruvchi matn server tomonida tekshiriladi: uzunlik va bo'sh qiymat. Natijalar soni cheklanadi.

## 4. Bot

- **Tugma:** "📍 Joylashuvni yuborish" (`request_location`). U faqat shaxsiy chatda ishlaydi, shuning uchun guruhda boshqa yo'l taklif qilinadi.
- **Muqobil:** foydalanuvchi manzilni matn bilan yozadi → geocoding → topilgan manzil tasdiqlash uchun ko'rsatiladi.
- **Handler:** `message.location` qabul qilinadi, koordinata 1-bo'lim bo'yicha tekshiriladi va FSM holatiga saqlanadi.
- **Jonli joylashuv** faqat TZ'da kerak bo'lsa qo'llanadi.

## 5. Web

- `navigator.geolocation.getCurrentPosition` `timeout` va `maximumAge` bilan chaqiriladi. U faqat foydalanuvchi tugmani bosganda ishga tushadi, sahifa ochilishi bilan so'ralmaydi.
- **Xatolar** (1, 2, 3): foydalanuvchi tilida xabar chiqadi va muqobil taklif qilinadi: manzilni qo'lda kiritish yoki xaritada nuqtani tanlash.
- **Xarita skripti** faqat xarita kerak bo'lgan sahifada, dinamik ravishda yuklanadi. Konteyner balandligi aniq beriladi. Ko'p markerda provayderning klasterlash vositasi ishlatiladi.
- **Brauzer chegarasi:** geolokatsiya faqat HTTPS'da ishlaydi. Lokal sinovda bu hisobga olinadi.

## 6. Maxfiylik

- Joylashuv shaxsiy ma'lumot. U faqat vazifa uchun kerak bo'lsa saqlanadi, saqlash muddati TZ'da belgilanadi.
- Logga koordinata yozilmaydi.
- Analitikaga (`/analitika`) aniq koordinata yuborilmaydi. Kerak bo'lsa, faqat hudud yoki shahar darajasida yuboriladi.
