# Xarita provayderlari: Yandex, Google, Telegram, brauzer

Script manzili, parametrlar, javob maydonlari, limit va narxlar **har gal rasmiy hujjatdan** o'qiladi (`~/.claude/umumiy/integratsiya.md`, 1-bo'lim). Quyida qayerdan va nimani o'qish kerakligi yozilgan. Ba'zi joylar o'qilgan paytdagi holat sifatida keltirilgan va qayta tekshiriladi.

## 1. Yandex

| Nima | Manba | O'qiladi |
| --- | --- | --- |
| JavaScript API | https://yandex.com/maps-api/docs/js-api/common/quickstart.html, `.../common/connection/javascript.html` | script manzili (`apikey`, `lang` parametrlari), markaz koordinatasi qaysi tartibda berilishi |
| Geocoder | https://yandex.com/maps-api/docs/geocoder-api/request.html, `response.html` | so'rov manzili, majburiy parametrlar, `lang` qiymatlari, koordinata tartibi |
| Kalit cheklovlari | https://yandex.ru/maps-api/docs/js-api/limit.html, kabinet: https://developer.tech.yandex.ru/ | HTTP Referer va IP cheklovi |
| Shartlar va tariflar | kabinet va hujjatdagi havolalar | bepul chegara, narx, natijani saqlash qoidalari |

- **Kalit cheklovi.** Hujjatga ko'ra, JS API 3.0 faqat "HTTP Referer bo'yicha cheklov" to'ldirilgan kalit bilan ishlaydi va Referer tekshiruvi qat'iy. Kalit frontend'da ochiq turadi, shuning uchun himoya shu cheklovning o'zi.
- **Koordinata tartibi.** Geocoder hujjatida tartib aniq yozilgan: uzunlik, keyin kenglik (`longlat`). JS API misolida ham markaz `[uzunlik, kenglik]` ko'rinishida, lekin bu matnda aniq aytilmagan. Kod yozishdan oldin qayta tekshiriladi.
- **Til.** Geocoder ro'yxatida `uz_UZ` yo'q. Hujjatga ko'ra, ro'yxatda yo'q qiymat berilsa, servis eng yaqin tilni tanlaydi. Shuning uchun `ru_RU` yoki `en_US` ishlatiladi va natija foydalanuvchiga ko'rsatiladi.
- **Geocoder kaliti** server proksisida ishlatilsa, uning cheklov turi (Referer yoki IP) kabinet va hujjatdan aniqlanadi.

## 2. Google Maps Platform

| Nima | Manba | O'qiladi |
| --- | --- | --- |
| Maps JavaScript API | https://developers.google.com/maps/documentation/javascript/load-maps-js-api | bootstrap loader yoki script tegi, `key`, `v`, `language`, `region` |
| Geocoding API | https://developers.google.com/maps/documentation/geocoding/requests-geocoding | so'rov manzili, `address` yoki `components`, `language`, `region`, javobdagi `geometry.location` (`lat`, `lng`) |
| Kalit xavfsizligi | https://developers.google.com/maps/api-security-best-practices | frontend kaliti sayt bo'yicha, server kaliti IP bo'yicha cheklanadi |
| Siyosatlar | https://developers.google.com/maps/documentation/geocoding/policies | natijani saqlash (kesh) cheklovlari, attribution |
| Narx va billing | Google Maps Platform sahifalari | har gal o'qiladi |

- **Kesh.** Google kontentini saqlash va qayta tarqatish siyosatda cheklangan. Koordinatani qancha vaqt keshlash mumkinligi siyosat sahifasidan olinadi va `/kesh` dagi TTL shunga moslanadi.
- **Attribution.** Google kontenti ko'rsatilganda attribution talablari bajariladi.

## 3. Telegram

https://core.telegram.org/bots/api:
- `KeyboardButton.request_location`: tugma bosilganda foydalanuvchining joriy joylashuvi yuboriladi. Hujjatga ko'ra, bu faqat shaxsiy chatlarda ishlaydi.
- `Location` obyekti: `latitude`, `longitude` (Float), ixtiyoriy `horizontal_accuracy` (metr) va `live_period` (jonli joylashuv).
- Jonli joylashuv yangilanishlari tahrirlangan xabar sifatida keladi. Kerak bo'lsa, update turi hujjatdan tekshiriladi.

## 4. Brauzer

- https://developer.mozilla.org/en-US/docs/Web/API/Geolocation/getCurrentPosition: faqat xavfsiz kontekstda (HTTPS) ishlaydi va foydalanuvchining aniq ruxsatini talab qiladi.
- https://developer.mozilla.org/en-US/docs/Web/API/GeolocationPositionError: xato kodlari `1` (`PERMISSION_DENIED`), `2` (`POSITION_UNAVAILABLE`), `3` (`TIMEOUT`). Har biriga foydalanuvchi tilida xabar va muqobil yo'l beriladi.

## 5. Kalitlar

- **Frontend kaliti:** `VITE_YANDEX_MAPS_KEY` yoki `VITE_GOOGLE_MAPS_KEY`. U bundle'ga tushadi va ochiq turadi. Himoya provayder kabinetidagi sayt cheklovi bilan bo'ladi.
- **Server kaliti** (geocoding proksisi): `.env` da turadi va frontend'ga chiqmaydi.
- `.env.example` ga faqat nomlar yoziladi. Kabinetda kalit cheklovini foydalanuvchi o'zi qo'yadi: dev uchun `localhost`, production uchun domen.
