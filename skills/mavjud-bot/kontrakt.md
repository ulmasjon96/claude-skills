# Bot kontrakti: nimani buzmaslik kerak

Telegram'da bot o'zgarsa ham ba'zi narsalar eski holicha qoladi:
- foydalanuvchilar chatida eski xabarlar va ulardagi tugmalar;
- saqlangan FSM holatlari (Redis);
- tarqatilgan havolalar va boshqa tizimlar foydalanadigan webhook va API.

Shuning uchun quyidagilar faqat foydalanuvchi ruxsati bilan o'zgaradi.

| Nima                                         | Nega muhim                                                        | Xavfsiz o'zgartirish                                                                                       |
| -------------------------------------------- | ----------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------- |
| Komandalar (`/start`, `/help` ...) va menyu  | Foydalanuvchi odati, BotFather'dagi ro'yxat                       | Yangi komanda qo'shiladi. Eskisi qoladi yoki yangisiga yo'naltiradi. `set_my_commands` yangilanadi        |
| `callback_data` prefiksi va formati          | Eski xabarlardagi tugmalar shu formatda keladi                    | Yangi prefiksli yangi `CallbackData` klassi. Eski prefiks handler'i qoladi yoki "Bu tugma eskirgan" deb javob beradi va yangi menyuni ko'rsatadi |
| `CallbackData` maydonlari va ularning tartibi | Format o'zgaradi va eski tugmalar parse bo'lmaydi                | Maydon qo'shilmaydi va o'chirilmaydi, tartibi o'zgarmaydi: aiogram 3 qismlar soni maydonlar soniga teng bo'lmasa satrni parse qilmaydi, standart qiymatli maydon ham yordam bermaydi. Yangi maydon kerak bo'lsa, yangi prefiksli klass yoziladi, eski klass va handler qoladi |
| Deep link `start` parametri                  | Tarqatilgan havolalar (`t.me/<bot>?start=...`)                    | Eski parametrlar qo'llab-quvvatlanishda davom etadi                                                       |
| FSM holat nomlari (`StatesGroup` va uning atributlari) | Saqlangan holatlar shu nomlar bilan                     | Yangi holat qo'shiladi. Nomi o'zgarsa, eski holatdagi foydalanuvchi uchun handler yoki tozalash qo'shiladi |
| Baza ustunlari va jadvallar                  | Ma'lumot va boshqa servislar                                      | Qo'shuvchi migratsiya. O'chirish va nomini o'zgartirish alohida bosqichda (`~/.claude/umumiy/postgres.md`, 4-bo'lim) |
| Matn kalitlari                               | Boshqa joylarda ham ishlatilgan bo'lishi mumkin                   | Yangi kalit qo'shiladi. Eskisini o'chirishdan oldin `git grep` bilan tekshiriladi                         |
| Webhook yo'li va `secret_token`              | Telegram sozlamasi shu qiymatlarga bog'liq                        | O'zgarsa, `set_webhook` qayta chaqiriladi. Bu deploy qadami sifatida yoziladi                              |
| Multibot: bot marshruti (`/tg/<bot_uuid>`), secret hosil qilish usuli, kirish rejimi (`owner`, `public`) | Telegram'dagi barcha botlarning webhook'i shu qiymatlarga bog'liq | O'zgarsa, barcha faol botlar uchun `setWebhook` qayta chaqiriladi (`~/.claude/umumiy/multibot.md`, 1-bo'lim). Rejimning standart qiymati faqat ruxsat bilan o'zgaradi |
| Admin ro'yxati va rollar                     | Kirish huquqi                                                     | Faqat talab bo'yicha o'zgaradi                                                                             |
| Backend yoki Mini App API                    | Frontend va boshqa mijozlar shu API'ga tayanadi                   | `/mavjud-sayt` dagi API kontrakti qoidasi: `~/.claude/skills/mavjud-sayt/api-kontrakt.md`                  |

**Ruxsat olingandan keyin:** o'zgarish `docs/PROJECT_MAP.md` ning "O'zgarmas kontrakt" bo'limiga yoziladi. Deploy'da qo'shimcha qadam kerak bo'lsa (masalan, `set_my_commands` yoki `set_webhook`), u hisobotga yoziladi.
