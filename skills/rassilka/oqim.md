# Rassilka: modellar, oqim va worker

## 1. Rasmiy manbalar

Har gal qayta o'qiladi. Limit raqamlari bu faylga yozilmaydi.

| Nima | Manba |
| --- | --- |
| Yuborish limitlari (bitta chat, guruh, ommaviy) va pullik broadcast | https://core.telegram.org/bots/faq, "My bot is hitting limits, how do I avoid this?" bo'limi |
| `sendMessage`, `sendPhoto`, `copyMessage`, `ResponseParameters.retry_after`, `allow_paid_broadcast` | https://core.telegram.org/bots/api |
| aiogram xatolari: `TelegramRetryAfter` (`retry_after`), `TelegramForbiddenError` | https://docs.aiogram.dev/en/latest/dispatcher/errors.html |

- `TelegramForbiddenError` hujjatda "bot is kicked from chat or etc." deb tavsiflangan. Foydalanuvchi botni bloklaganda ham shu xato kelishi va uning xabar matni ishlash paytida tekshiriladi. Natija loglardan tasdiqlanadi.
- `allow_paid_broadcast` Telegram Stars bilan to'lanadi. U faqat foydalanuvchi aniq qaror qilsa ishlatiladi.

## 2. Modellar

| Model | Maydonlar | Cheklov |
| --- | --- | --- |
| `Rassilka` | `id`, `admin_id`, `matn` (HTML), `media_file_id`, `media_turi`, `tugmalar` (JSON, ixtiyoriy), `holat`, `test_yuborildi_at`, `boshlangan_at`, `tugagan_at` | — |
| `RassilkaQabul` | `rassilka_id`, `user_id`, `holat`, `xato` (qisqa matn), `yuborilgan_at` | `UNIQUE(rassilka_id, user_id)`, indeks `(rassilka_id, holat)` |
| `User` (mavjud) | `is_blocked`, `blocked_at` | — |

- **Rassilka holatlari:** `qoralama` → `test` → `tasdiqlangan` → `jarayonda` ⇄ `pauza` → `tugadi`. Istalgan bosqichdan `bekor` ga o'tish mumkin.
- **Qabul qiluvchi holatlari:** `kutilmoqda` → `yuborilmoqda` → `yuborildi` | `bloklagan` | `xato` | `nomalum`.
- **Blokdan chiqish.** `is_blocked` faqat `true` bo'lib qolmaydi: foydalanuvchi botni blokdan chiqarsa, u yana rassilka oladi.
  - `my_chat_member` update'ida yangi holat `member` bo'lsa `is_blocked = false`, `kicked` bo'lsa `true` (aiogram'da `@router.my_chat_member()`). Polling yoki webhook'ning `allowed_updates` ida `my_chat_member` bo'lishi kerak: aiogram'da `dp.resolve_used_update_types()`.
  - Zaxira yo'l: foydalanuvchidan istalgan update (xabar, callback) kelganda middleware `is_blocked = true` ni `false` qiladi.
  - Test: `is_blocked=true` foydalanuvchidan `/start` yoki `my_chat_member` (`kicked` → `member`) kelgach, u keyingi rassilka ro'yxatiga kiradi.
- Migratsiya loyiha vositasi bilan yoziladi. Mavjud `users` jadvali o'zgarsa, `/migratsiya` taklif qilinadi.

## 3. Admin oqimi

1. `/rassilka` buyrug'i faqat admin router'ida ishlaydi (`~/.claude/skills/admin-panel/bot-admin.md`, "Kim admin").
2. FSM: matn yoki rasm (caption bilan) so'raladi. Ixtiyoriy ravishda URL tugmalar qo'shiladi. Holat `qoralama`.
3. Ko'rinish adminning o'ziga yuboriladi. Bunda haqiqiy yuborishda ishlatiladigan funksiyaning o'zi ishlatiladi.
4. **Test guruhi.** "Testga yuborish" tugmasi xabarni `TEST_CHAT_IDS` ga yuboradi va holat `test` ga o'tadi. Test yuborilmaguncha tasdiqlash tugmasi chiqmaydi.
5. **Tasdiq.** Qabul qiluvchilar soni ko'rsatiladi ("1 254 ta foydalanuvchiga yuboriladi") va ikkinchi marta tasdiqlash so'raladi. Holat `tasdiqlangan`.
6. **Ro'yxat suratga olinadi.** Faol foydalanuvchilar bitta `INSERT ... SELECT ... WHERE NOT is_blocked ... ON CONFLICT DO NOTHING` bilan `RassilkaQabul` ga yoziladi. Yuborish paytida qo'shilgan yangi foydalanuvchilar bu rassilkaga kirmaydi.
7. **Boshqaruv tugmalari:** "Pauza", "Davom" va "Bekor". `callback_data` da rassilka ID bo'ladi va admin filtri tekshiriladi.

## 4. Worker

- **Qayerda ishlaydi:** bot jarayonidagi fon `asyncio` vazifasi yoki compose'dagi alohida servis (`~/.claude/skills/cron/variantlar.md`, 4-bo'lim). Bir vaqtda **faqat bitta** worker ishlaydi: `redis.md` 4-bo'limdagi qulf yoki PostgreSQL advisory lock bilan.
  - **Redis qulfi** TTL'li, rassilka esa soatlab davom etishi mumkin. Shuning uchun har paketdan oldin qulf uzaytiriladi: token egasiniki ekani tekshiriladi va TTL yangilanadi, ikkalasi bitta atomik amalda (Lua skript: kalit qiymati token'ga teng bo'lsa `EXPIRE`). Token mos kelmasa, qulf boshqa worker'da: joriy worker to'xtaydi.
  - **Advisory lock** (`pg_try_advisory_lock`) sessiyaga bog'langan: u olingan ulanish worker ishlaguncha ushlab turiladi va pool'ga qaytarilmaydi. Aks holda qulf boshqa so'rov bilan birga "yo'qoladi".
  - Qulf yagona himoya emas: paket ham atomik band qilinadi (siklning 2-qadami). Shunda qulf muddati tugab, ikkinchi nusxa ishga tushsa ham, bitta qatorni ikki worker olmaydi.
- **Qayta ishga tushganda** `jarayonda` holatidagi rassilkalar davom ettiriladi.
- **Sikl:**
  1. Rassilka holati qayta o'qiladi. `pauza` yoki `bekor` bo'lsa, to'xtaladi.
  2. Paket (masalan, 50 ta) **bitta atomik so'rov** bilan band qilinadi va tranzaksiya darhol commit qilinadi:

     ```sql
     UPDATE rassilka_qabul SET holat = 'yuborilmoqda', yuborilgan_at = now()
     WHERE id IN (SELECT id FROM rassilka_qabul
                  WHERE rassilka_id = $1 AND holat = 'kutilmoqda'
                  ORDER BY id LIMIT 50 FOR UPDATE SKIP LOCKED)
     RETURNING id, user_id;
     ```

     Avval `SELECT`, keyin alohida `UPDATE` qilinmaydi: ikki so'rov orasida ikkinchi nusxa shu qatorlarni olib, xabarni ikki marta yuborishi mumkin.
  3. Faqat `RETURNING` qaytargan qatorlar yuboriladi.
  4. Natija:
     - muvaffaqiyat → `yuborildi`;
     - `TelegramRetryAfter` → `retry_after` soniya kutiladi va shu qator qayta yuboriladi;
     - `TelegramForbiddenError` → `bloklagan`, `users.is_blocked = true`;
     - chat topilmadi va shu kabi `TelegramBadRequest` → `xato`;
     - ulanish o'rnatilmagan tarmoq xatosi (DNS, `connection refused`, ulanish timeout'i) → so'rov Telegram'ga yetmagan, 2–3 marta qayta uriniladi, keyin `xato`;
     - so'rov yuborilgandan keyingi xato (javobni kutishdagi timeout, ulanish uzildi) → qayta yuborilmaydi, `nomalum`: Telegram xabarni yetkazgan bo'lishi mumkin. Bu ikki holatni ajratadigan istisno turlari o'rnatilgan aiogram va aiohttp versiyasidan tekshiriladi.
- **Tezlik.** Butun worker uchun bitta tezlik cheklagichi bor (token bucket). Uning qiymati rasmiy FAQ'dagi ommaviy limitdan pastroq qo'yiladi va sozlamada turadi. Bitta foydalanuvchiga ketma-ket xabar yuborilmaydi.
- **Takroriy yuborishning oldini olish.** Worker yuborishdan keyin, lekin holatni yozishdan oldin yiqilsa, qator `yuborilmoqda` holatida qoladi. Qayta ishga tushganda bunday qator **qayta yuborilmaydi**: u `nomalum` ga o'tkaziladi. Shu bilan har foydalanuvchiga ko'pi bilan bitta xabar boradi.
- **Progress.** Adminga progress xabari har N soniyada bir marta tahrirlanadi, har xabardan keyin emas. Aks holda botning o'zi limitga tushadi.

## 5. Xabar

- **Matn:** HTML `parse_mode`. Admin kiritgan matnda xato bo'lsa, u test bosqichida chiqadi.
- **Rasm:** `file_id` bilan qayta yuboriladi. Rasmiy hujjat buni tavsiya qiladi: fayl bir marta yuklanadi, keyin Telegram serveridagi nusxasi ishlatiladi. Caption uzunligi chegarasi Bot API'dan tekshiriladi.
- **Tugmalar:** faqat URL tugmalari. Callback tugmasi bo'lsa, uning handler'i va `PROJECT_MAP` kontrakti ham kerak.

## 6. Natija hisoboti

Rassilka tugagach, adminga quyidagilar yuboriladi:
- jami qabul qiluvchilar;
- holatlar bo'yicha son: `yuborildi`, `bloklagan`, `xato`, `nomalum`;
- davomiylik.

Xatolar ro'yxati kerak bo'lsa, CSV qilib yuboriladi (`~/.claude/skills/admin-panel/eksport.md`). Unda faqat ID va xato turi bo'ladi.

## 7. Testlar

Bot client'i mock qilinadi. Quyidagi testlar yoziladi:
- test yuborilmaguncha tasdiqlab bo'lmasligi;
- ro'yxat suratiga bloklaganlar kirmasligi;
- `retry_after` dan keyin qayta yuborish;
- `Forbidden` → `bloklagan` va `is_blocked`;
- pauza va davom ettirish;
- qayta ishga tushganda takroriy yuborish bo'lmasligi;
- admin bo'lmagan foydalanuvchi tugmani bosganda hech narsa bo'lmasligi;
- hisobot raqamlari.
