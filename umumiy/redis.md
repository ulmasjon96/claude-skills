# Redis: kesh, limitlar, navbat va pub/sub

Skill'lar shu qoidalarga tayanadi: `/kesh`, `/sms`, `/realtime`, `/rassilka`. Loyiha `CLAUDE.md` faylidagi va shablondagi farqlar ustun turadi, lekin faqat format, buyruq va tilda: xavfsizlik va `.env` qoidalari bekor qilinmaydi.

Rasmiy manbalar:
- buyruqlar: https://redis.io/docs/latest/commands/ (`SET`, `INCR`, `EXPIRE`);
- redis-py (sinxron va `redis.asyncio`): https://redis.readthedocs.io/en/stable/;
- Django kesh backend'i: https://docs.djangoproject.com/en/stable/topics/cache/.

## 1. Qo'shishdan oldin

- Redis yangi servis. U ham, `redis` kutubxonasi ham faqat ruxsat bilan qo'shiladi: nima uchun kerakligi va muqobili aytiladi. Muqobillar: kesh uchun jarayon ichidagi lug'at (bitta worker), limit va navbat uchun PostgreSQL jadvali.
- Loyihada Redis bor bo'lsa, o'sha ulanish va yordamchi modul ishlatiladi. Ikkinchi client yaratilmaydi.

## 2. Ulanish va sozlama

- Manzil faqat `.env` da: `REDIS_URL`. `.env.example` ga nomi va namunaviy lokal qiymati yoziladi: `REDIS_URL=redis://localhost:6379/0`.
- Client bitta: ilova ishga tushganda yaratiladi va to'xtaganda yopiladi. Har so'rovda yangi ulanish ochilmaydi.
- Async kodda (aiogram, FastAPI) `redis.asyncio` ishlatiladi. Sinxron client event loop'ni bloklaydi.
- Har chaqiruvda timeout bor (`socket_timeout`, `socket_connect_timeout`). Parametr nomlari redis-py hujjatidan tekshiriladi.

## 3. Kalitlar

- Format: `<loyiha>:<qism>:<id>`, masalan `dokon:otp:<telefon_hmac>`, `dokon:kesh:v1:mahsulot:42`.
- Multi-tenant loyihada kalitga tenant kiradi: `<loyiha>:t:<tenant_id>:<qism>:<id>` ([multi-tenant.md](multi-tenant.md), 6-bo'lim).
- Kesh kalitida versiya bo'ladi (`v1`). Ma'lumot tuzilishi o'zgarsa, versiya oshiriladi va eski kalitlar TTL bilan o'zi o'chadi.
- **Har bir kalitda TTL bor.** TTL'siz kalit faqat aniq sabab bilan qo'yiladi va sababi kodda izoh bilan yoziladi.
- Kalitda maxfiy qiymat yoki ochiq shaxsiy ma'lumot bo'lmaydi. Telefon raqami kalitga kirsa, bu loglarda ko'rinadi. Kerak bo'lsa, uning HMAC'i ishlatiladi.
- `KEYS *` production kodida ishlatilmaydi: u butun bazani bloklaydi. Kerak bo'lsa `SCAN` ishlatiladi.

## 4. Atomik naqshlar

| Vazifa | Naqsh | Izoh |
| --- | --- | --- |
| Qulf (bir vaqtda bitta ish) | `SET <kalit> <token> NX EX <soniya>`. Bo'shatish Lua skriptda atomik: `if redis.call("GET", KEYS[1]) == ARGV[1] then return redis.call("DEL", KEYS[1]) else return 0 end` | Rasmiy hujjatdagi oddiy qulf. Qulfni faqat egasi bo'shatadi. `GET` keyin alohida `DEL` qilinmaydi: oradagi vaqtda muddat tugab, qulfni boshqa jarayon olsa, begona qulf o'chadi |
| Hisoblagich bilan limit | `INCR` va `EXPIRE <kalit> T NX` bitta `MULTI`/`EXEC` (pipeline `transaction=True`) ichida. `NX` (Redis 7+) TTL'ni faqat birinchi urinishda qo'yadi. Redis 7 dan eski bo'lsa: TTL faqat `INCR` 1 qaytarganda, Lua skriptda atomik | Oddiy `EXPIRE` har urinishda TTL'ni qayta T ga tiklaydi: oyna surilib boradi, hisoblagich nolga tushmaydi va foydalanuvchi muddatsiz bloklanadi. Rasmiy `INCR` sahifasidagi naqshda kalitda vaqt bo'lagi bor, shuning uchun u yerda oddiy `EXPIRE` yetadi. `GET` keyin `INCR` qilish poyga holatini (race condition) yaratadi |
| Bir martalik qiymat (OTP, tiket) | `SET ... EX`, o'qish va o'chirish bitta atomik amalda (`MULTI`/`EXEC` ichida `GET` + `DEL`, yoki serverda bo'lsa `GETDEL`: hujjatdan tekshiriladi) | Ikki marta ishlatib bo'lmasligi kerak |
| Pub/sub | `PUBLISH` / `SUBSCRIBE` | Xabar faqat shu payt ulanganlarga yetadi, saqlanmaydi. Yo'qolmasligi kerak bo'lsa, navbat (bazadagi jadval yoki Redis Streams) ishlatiladi |

## 5. Rate limit

- **Oyna:** "N urinish / T soniya" ko'rinishida. Kalit `<loyiha>:limit:<amal>:<subyekt>`, subyekt telefon, foydalanuvchi ID yoki IP bo'ladi. Oyna birinchi urinishdan boshlanadi, TTL 4-bo'limdagi naqsh bilan faqat bir marta qo'yiladi.
- **Bir nechta chegara birga ishlaydi:** masalan telefon bo'yicha soatlik va kunlik, IP bo'yicha soatlik. Birortasi oshsa, amal rad etiladi.
- **Javob:** HTTP'da `429`. Iloji bo'lsa `Retry-After` header'i qo'shiladi, botda foydalanuvchi tilida matn chiqadi.
- **Tayyor kutubxona** (`django-ratelimit`, `slowapi`, DRF throttling) loyihada bo'lsa, o'shanisi ishlatiladi. Yangisi faqat ruxsat bilan qo'shiladi.

## 6. Redis ishlamasa

| Vazifa | Xulq | Sababi |
| --- | --- | --- |
| Kesh | fail-open: to'g'ridan-to'g'ri bazadan o'qiladi, xato loglanadi | Kesh tezlik uchun, usiz ham to'g'ri ishlash kerak |
| OTP, login va SMS limiti | fail-closed: amal rad etiladi, foydalanuvchiga "keyinroq urinib ko'ring" | Limit o'chsa, SMS va parol tanlashga hujum ochiladi |
| Pub/sub, realtime | ulanish qayta tiklanadi, mijoz yetishmagan ma'lumotni REST orqali oladi | Xabar yo'qolishi mumkin |
| Navbat | ish to'xtaydi va holati bazada saqlanadi | Qayta ishga tushganda davom etadi |

## 7. Testlar

- Testlarda haqiqiy Redis serverga ulanilmaydi. Ikki yo'l bor:
  - Redis ishlatadigan kod kichik interfeys orqasida turadi (`get`, `set`, `incr`), testda xotiradagi soxta sinf qo'yiladi;
  - `fakeredis` kutubxonasi, faqat ruxsat bilan.
- TTL va limit testlarida vaqt soxtalashtiriladi, `sleep` ishlatilmaydi.
- Har test uchun kalitlar tozalanadi yoki alohida prefiks olinadi.

## 8. Lokal va production

- **Lokal:** `docker-compose.yml` da `redis` servisi turadi, port faqat `127.0.0.1` ga ochiladi. Ma'lumot saqlanishi kerak bo'lsa, volume qo'shiladi.
- **Production:** compose faylini `/deploy` tayyorlaydi.
  - Redis port tashqariga ochilmaydi, faqat ichki tarmoqda ishlaydi. Parol yoki ACL qo'yiladi, `REDIS_URL` ga kiradi va `.env` da turadi.
  - Faqat kesh uchun ishlatilsa, xotira chegarasi va chiqarib yuborish siyosati (`maxmemory`, `maxmemory-policy`) qo'yiladi. Qiymatlari rasmiy hujjatdan o'qiladi.
  - Serverda buyruqlarni foydalanuvchi o'zi bajaradi: [prod.md](prod.md).
