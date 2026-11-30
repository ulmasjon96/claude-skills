# Sekinlik sabablari va tuzatishlar

Har bir sabab uchun: qanday aniqlanadi, nima bilan tuzatiladi va regression test qanday bo'ladi.

## 1. N+1 so'rovlar

- **Belgisi:** so'rovlar soni ro'yxat uzunligi bilan birga o'sadi (10 ta yozuvda 11 ta so'rov, 100 tada 101 ta).
- **Qayerda:**
  - sikl ichida bog'langan obyektga murojaat (`order.user.name`);
  - ichma-ich serializer'lar;
  - admin ro'yxatidagi bog'langan ustunlar;
  - SQLAlchemy'da sikl ichidagi lazy load.
- **Tuzatish:**
  - Django: FK va OneToOne uchun `select_related`, M2M va teskari bog'lanish uchun `prefetch_related`, admin'da `list_select_related`;
  - SQLAlchemy: `selectinload` yoki `joinedload`.
- **Test:** `django_assert_max_num_queries` yoki SQLAlchemy hisoblagichi (`olchov.md`, 2-bo'lim). Chegara yozuvlar soniga bog'liq bo'lmaydi.

## 2. Indeks yo'q

- **Belgisi:** `EXPLAIN` da katta jadvalda `Seq Scan` va `WHERE`, `ORDER BY` yoki `JOIN` ustunida filter.
- **Eslatma:** PostgreSQL FK ustunlariga indeksni o'zi qo'ymaydi. Django FK uchun indeks yaratadi, SQLAlchemy'da `index=True` aniq yoziladi.
- **Tuzatish:** indeks migratsiya orqali qo'shiladi. Ko'p ustunli filtrda tartib muhim. Indeks yozishni sekinlashtiradi, shuning uchun faqat o'lchov ko'rsatgan joyga qo'yiladi.
- **Production:** katta jadvalda bloklanmaslik uchun `CREATE INDEX CONCURRENTLY` ishlatiladi. Buni `/migratsiya` hal qiladi (`postgres.md`).
- **Test:** `EXPLAIN` da `Index Scan` yoki `Bitmap Index Scan` ko'rinadi. Raqam OLDIN va KEYIN jadvalida beriladi.

## 3. Katta javoblar

- **Belgisi:** javob hajmi yuzlab KB yoki MB, ro'yxatda pagination yo'q, keraksiz maydonlar qaytadi.
- **Tuzatish:**
  - pagination (shablondagi qoida);
  - faqat kerakli maydonlar: serializer yoki `response_model`, Django'da `only()` yoki `values()`;
  - rasmlar uchun kichik o'lcham va havola, base64 emas;
  - siqish (gzip) nginx'da: `/deploy` orqali.
- **Test:** javobdagi elementlar soni `PAGE_SIZE` dan oshmaydi, maydonlar ro'yxati kutilgandek.

## 4. Async ichida sinxron chaqiruv

- **Belgisi:** bitta sekin so'rov paytida boshqa so'rovlar ham kutib qoladi; botda bitta foydalanuvchi hammani to'xtatadi.
- **Qayerda:** `async def` ichida `requests`, `time.sleep`, sinxron DB drayveri, og'ir hisob (rasm, PDF, katta JSON).
- **Tuzatish:**
  - `httpx.AsyncClient`;
  - `asyncio.sleep`;
  - async drayver;
  - og'ir hisob uchun `asyncio.to_thread` yoki fon vazifasi.
- **Test:** funksiya async client'ni chaqiradi, sinxron chaqiruv yo'q (mock orqali).

## 5. Kesh

- Faqat o'lchov ko'rsatsa va boshqa yo'l yordam bermasa qo'llanadi.
- Har kesh uchun yoziladi: kalit, muddat (TTL), qachon tozalanadi.
- Redis yoki boshqa yangi servis faqat ruxsat bilan qo'shiladi.
- Keshni qo'shish: `/kesh`, shu o'lchov natijasi bilan.

## 6. Frontend bundle

- **Belgisi:** bitta katta chunk (500 kB dan ortiq) yoki birinchi sahifada kerak bo'lmagan kod.
- **Tuzatish:**
  - marshrutlar dinamik `import()` bilan bo'linadi (masalan, `React.lazy` orqali). Vite dinamik importni alohida chunk qiladi;
  - katta kutubxonadan faqat kerakli qism import qilinadi (ikonkalar, sana va util kutubxonalari);
  - rasmlar webp yoki avif, aniq o'lcham va `loading="lazy"` bilan.
- **Test:** build chiqishidagi chunk hajmlari OLDIN va KEYIN jadvalida beriladi.

## 7. Bot

- **Handler ichida og'ir ish:** foydalanuvchiga darhol javob beriladi, ish esa fon vazifasiga o'tkaziladi.
- **Ommaviy xabar yuborish:** Telegram cheklovlariga rioya qilinadi (https://core.telegram.org/bots/faq):
  - bitta chatga sekundiga 1 xabardan ko'p yuborilmaydi;
  - guruhga daqiqasiga 20 xabargacha;
  - jami sekundiga taxminan 30 xabar.
  Yuborish navbat orqali, sekinlatib qilinadi.
