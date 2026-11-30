# Bot admin buyruqlari (aiogram 3)

Rasmiy hujjat:
- filtrlar: https://docs.aiogram.dev/en/latest/dispatcher/filters/index.html
- magic filter: https://docs.aiogram.dev/en/latest/dispatcher/filters/magic_filters.html
- fayl yuborish: https://docs.aiogram.dev/en/latest/api/upload_file.html

## Kim admin

- `ADMIN_IDS` `.env` da turadi: vergul bilan ajratilgan Telegram ID'lar. Sozlamada ular `set[int]` ga aylantiriladi.
- Admin handler'lari alohida router'da turadi. Filtr router darajasida qo'yiladi, har handler'ga alohida emas. aiogram 3 da router filtri har bir hodisa turiga (observer) alohida beriladi: router'da qaysi turdagi handler bo'lsa, hammasiga (`router.message.filter(...)`, `router.callback_query.filter(...)`, kerak bo'lsa `inline_query` va boshqalar). Faqat `message` filtrlansa, admin router'idagi callback tugmalari (tasdiqlash, o'chirish, rassilka pauzasi) har qanday foydalanuvchida ishlaydi. Usul aiogram hujjatidan tekshiriladi.
- Huquq service qatlamida ham qayta tekshiriladi: admin amalini bajaradigan service foydalanuvchi ID'sini `ADMIN_IDS` bilan solishtiradi.
- **Filtr:** `F.from_user.id.in_(settings.admin_ids)` yoki `Filter` dan meros olgan sinf (`async __call__`, `bool` qaytaradi). `Message` va `CallbackQuery` ikkalasida ham `from_user` bor, bitta filtr ikkala tur uchun ishlaydi.
- Test: admin bo'lmagan ID admin buyrug'ini yuborganda ham, admin callback'ini bosganda ham hech narsa bo'lmaydi (service chaqirilmaydi).
- Admin bo'lmagan foydalanuvchiga admin buyrug'i mavjudligi bilinmaydi: javob berilmaydi yoki oddiy "noma'lum buyruq" chiqadi.

## Buyruqlar

| Buyruq | Vazifasi |
| --- | --- |
| `/stats` | Asosiy ko'rsatkichlar: bugun, 7 kun, 30 kun. Agregatlar bazada hisoblanadi |
| `/find <matn>` | Foydalanuvchi yoki buyurtmani qidirish (ID, telefon, ism). Natijalar soni cheklanadi |
| `/export [davr]` | CSV fayl ([eksport.md](eksport.md)) |

- Buyruqlar ro'yxati TZ'ga qarab o'zgaradi. Yangi buyruq `docs/PROJECT_MAP.md` kontraktiga yoziladi.
- Admin buyruqlari foydalanuvchi menyusiga (`set_my_commands`) qo'shilmaydi. Kerak bo'lsa, ular faqat admin chatlari uchun alohida scope bilan beriladi.
- Matnlar loyihaning barcha tillarida (standart uz/ru/en, `~/.claude/umumiy/i18n.md`), i18n orqali.

## Fayl yuborish

- CSV xotirada tayyorlanadi va `BufferedInputFile(data, filename="...")` bilan `answer_document` orqali yuboriladi. Diskka vaqtinchalik fayl yozilmaydi.
- Katta hajmda davr bo'yicha bo'linadi. Telegram'ning fayl hajmi chegarasi rasmiy Bot API hujjatidan tekshiriladi.

## Loglash

Har bir admin amali loglanadi: admin ID, buyruq, parametrlar (shaxsiy ma'lumotsiz), natija soni.
