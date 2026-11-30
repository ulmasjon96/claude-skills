# Bot uchun ichki statistika

Ma'lumot loyihaning o'z bazasida qoladi, tashqi analitikaga yuborilmaydi. Ko'rsatish adminning `/stats` buyrug'i orqali bo'ladi: `~/.claude/skills/admin-panel/bot-admin.md`.

## 1. Ma'lumot

| Jadval yoki maydon | Tarkibi | Indeks |
| --- | --- | --- |
| `users.created_at`, `users.last_seen`, `users.is_blocked` | Mavjud jadvalga qo'shiladi (yo'q bo'lsa) | `created_at`, `last_seen` |
| `bot_events` | `id`, `user_id`, `nom` (masalan `start`, `telefon`, `savat`, `buyurtma`, `tolov`), `vaqt` (`timestamptz`), `xossalar` (kichik JSON) | `(vaqt)`, `(nom, vaqt)`, `(user_id, vaqt)` |
| `user_activity` | `user_id`, `kun` (`date`, `Asia/Tashkent` bo'yicha): foydalanuvchi shu kuni botdan foydalangan | `UNIQUE(user_id, kun)`, `(kun)` |

- **Yozilmaydi:** xabar matni, telefon, ism, manzil va to'lov rekvizitlari. `xossalar` da faqat texnik qiymatlar: til, manba (`start` parametri), mahsulot ID.
- **Hodisa nomlari ro'yxati** bitta konstantada turadi va `docs/PROJECT_MAP.md` ga yoziladi.
- **Nega ikki jadval:** `bot_events` ga faqat voronka nuqtalari yoziladi, `last_seen` esa faqat oxirgi qiymatni saqlaydi. Voronkaga yetmagan faol foydalanuvchilar faqat `user_activity` da ko'rinadi, shuning uchun DAU, WAU, MAU va retention undan hisoblanadi.
- **Saqlash muddati:** eski hodisalar (masalan, 180 kundan eski) kunlik agregat jadvalga o'tkaziladi yoki o'chiriladi. `user_activity` dan retention uchun kerakli davrdan eski qatorlar o'chiriladi. Bu ish `/cron` orqali, avval dry-run bilan qilinadi.

## 2. Yozish

- **`last_seen`:** aiogram middleware'ida yangilanadi. Bazaga har update'da emas, faqat oxirgi yangilanishdan N daqiqa o'tgan bo'lsa yoziladi. Tekshiruv xotira yoki Redis'dagi vaqt belgisi bilan qilinadi.
- **Faollik:** shu middleware foydalanuvchining har qanday update'ida (xabar, tugma, komanda) kuniga bir marta `user_activity` ga yozadi: `INSERT ... ON CONFLICT (user_id, kun) DO NOTHING`. Shu kunda yozilgani xotira yoki Redis'dagi belgi bilan tekshiriladi, shuning uchun bazaga foydalanuvchi boshiga kuniga bitta so'rov ketadi.
- **Hodisalar:** voronka nuqtalarida `track(user_id, nom, **xossalar)` chaqiriladi.
- **Xatoga chidamlilik:** yozish xatosi handler'ni to'xtatmaydi. Xato loglanadi va foydalanuvchi bilan ish davom etadi.
- **Yuklama:** yuklama katta bo'lsa, hodisalar navbatga yig'iladi va paket bilan yoziladi.
- **`start` parametri** (`/start <manba>`) birinchi hodisaga manba sifatida yoziladi. Shu bilan reklama kanallari solishtiriladi.

## 3. Ko'rsatkichlar (PostgreSQL)

Kunlar `Asia/Tashkent` bo'yicha hisoblanadi. Davr parametr bilan beriladi, SQL qatorga yopishtirilmaydi.

```sql
-- Kunlik yangi foydalanuvchilar
SELECT date_trunc('day', created_at AT TIME ZONE 'Asia/Tashkent') AS kun, count(*)
FROM users
WHERE created_at >= :boshi
GROUP BY 1 ORDER BY 1;

-- DAU: kun bo'yicha faol foydalanuvchilar (voronkaga yetmaganlar ham)
SELECT kun, count(*)
FROM user_activity
WHERE kun >= :boshi_kun
GROUP BY 1 ORDER BY 1;
```

- **WAU, MAU:** `user_activity` dagi oxirgi 7 va 30 kunning noyob `user_id` lari.
- **Retention D1/D7:** ro'yxatdan o'tgan kun bo'yicha kogorta tuziladi. Hisoblanadi: shu kogortadan 1- va 7-kuni `user_activity` da yozuvi borlar ulushi.
- **Voronka:** davrda har qadamni bajargan noyob foydalanuvchilar va oldingi qadamga nisbatan foiz: `start → telefon → savat → buyurtma → to'lov`.
- **Bloklaganlar ulushi:** `is_blocked` (`/rassilka` belgilaydi).

## 4. Ko'rsatish

- `/stats`: bugun, 7 kun va 30 kun. Agregatlar bazada hisoblanadi.
- Voronka va retention alohida buyruqda yoki tugma bilan ko'rsatiladi, matnlar i18n orqali.
- Katta hisobot CSV bilan beriladi (`~/.claude/skills/admin-panel/eksport.md`).
- Og'ir so'rovlar keshlanadi (`/kesh`), masalan 10 daqiqaga.

## 5. Testlar

- Fixture ma'lumotida aniq raqamlar bo'yicha: 3 foydalanuvchi, ma'lum kunlardagi hodisalar → kutilgan DAU, retention va voronka.
- **Vaqt mintaqasi chegarasi:** Toshkent vaqti bilan 23:30 dagi hodisa to'g'ri kunga tushadi.
- `last_seen` belgilangan oraliqdan tez-tez yozilmaydi.
- Voronkaga yetmagan, faqat xabar yozgan foydalanuvchi DAU ga kiradi. Bir kunda ko'p update bo'lsa ham `user_activity` da bitta qator bo'ladi.
- `track` xatosi handler'ni to'xtatmaydi.
- `/stats` admin bo'lmagan foydalanuvchiga javob bermaydi.
