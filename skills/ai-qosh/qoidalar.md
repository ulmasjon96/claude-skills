# AI integratsiyasi: tuzilma va qoidalar

Provayderga xos nomlar (client, xato turlari, `usage` maydonlari) [claude.md](claude.md) va [openai.md](openai.md) da.

## 1. Tuzilma

Papka loyiha uslubiga moslanadi. Masalan, FastAPI'da `app/ai/`, botda `bot/services/ai/`:

```text
ai/
├── client.py    # SDK client: kalit, model, timeout, max_retries sozlamalardan
├── service.py   # vazifa funksiyalari: prompt yuklash, chaqiruv, javobni tekshirish
├── limits.py    # parallel chaqiruvlar, foydalanuvchi kvotasi, umumiy kunlik chegara, matn hajmi
└── costs.py     # token → xarajat; narxlar jadvali manba va sana bilan
prompts/
└── <vazifa>.md  # prompt matni, tepasida versiya va o'zgarish izohi
```

## 2. Promptlar

- Prompt kod ichida emas, `prompts/` dagi faylda turadi va ishga tushganda bir marta yuklanadi.
- Ko'rsatmalar `system` qismida turadi. Foydalanuvchi matni alohida ajratiladi (masalan, `<user_input>` teglari ichida) va unga ko'rsatma sifatida qaralmasligi promptda aytiladi.
- O'zgaruvchilar aniq almashtiriladi (`string.Template` yoki nomlangan maydon bilan). Foydalanuvchi matni format satri sifatida ishlatilmaydi.
- JSON kutilsa, javob sxema bilan tekshiriladi (Pydantic). Sxemaga mos kelmasa, xato deb qaraladi.
- **Model javobi ham ishonchsiz matn**, foydalanuvchi kiritgan matn kabi: prompt injection orqali unga HTML, skript yoki soxta havola tushishi mumkin.
  - Telegram'da `parse_mode=HTML` bo'lsa, javob `html.escape` dan o'tadi yoki `parse_mode` siz yuboriladi. Aks holda XSS bo'lmasa ham "can't parse entities" xatosi chiqadi.
  - Web'da javob matn sifatida chiqadi (avtoekranlash). Markdown HTML'ga aylantirilsa, natija allowlist sanitizer'dan o'tadi: ruxsat etilgan teglar ro'yxati, `javascript:` havolalar rad etiladi. Sanitizer kutubxonasi ruxsat bilan qo'shiladi.

## 3. Timeout va retry

- Client'da timeout aniq yoziladi. Odatda 30–60 soniya, vazifaga qarab. SDK'ning standart timeout'i uzun, shuning uchun unga tayanilmaydi.
- Retry SDK'ning o'zida (`max_retries`). Uning ustiga ikkinchi retry halqasi qo'shilmaydi.
- **`retry-after` header'i yo'q 429** limit yoki xarajat chegarasi tugaganini bildirishi mumkin. Bunday holda foydalanuvchiga "hozir band" xabari ko'rsatiladi va admin xabardor qilinadi.
- Uzun javoblar uchun streaming ishlatiladi.

## 4. Rate limit va parallel chaqiruvlar

- Global `asyncio.Semaphore` yoki navbat qo'yiladi, masalan bir vaqtda 5 ta chaqiruv. Qiymat `.env` dan olinadi.
- Bitta foydalanuvchining keyingi so'rovi oldingisi tugaguncha qabul qilinmaydi.
- **Kiruvchi matn** serverda cheklanadi (`AI_MAX_INPUT_CHARS`). Hisobga provayderga ketadigan butun matn kiradi, suhbat tarixi ham. Uzunroq matn provayderga yuborilmaydi, foydalanuvchiga uning tilida xabar chiqadi.
- **Javob hajmi:** har chaqiruvda javob tokenlari chegarasi `AI_MAX_OUTPUT_TOKENS` dan beriladi: Claude'da `max_tokens`, OpenAI'da ishlatilgan API'ning parametri (API reference'dan). Kodda qattiq yozilmaydi.

## 5. Foydalanuvchi limiti

- Kunlik limit so'rovlar soni va (yoki) token bo'yicha, `.env` dan (`AI_DAILY_LIMIT`). Kun `Asia/Tashkent` bo'yicha hisoblanadi.
- Hisob bazada saqlanadi: `ai_usage` jadvali (foydalanuvchi, sana, so'rovlar, input va output token, xarajat), `UNIQUE(foydalanuvchi, sana)`. Ko'p jarayonli ilovada Redis ham bo'ladi.
- Limit tugasa, foydalanuvchiga uning tilida xabar chiqadi va keyingi ochilish vaqti aytiladi.
- Admin uchun alohida limit yoki istisno faqat TZ'da bo'lsa qo'yiladi.
- **Umumiy kunlik chegara (majburiy):** `AI_GLOBAL_DAILY_BUDGET`, `costs.py` dagi narxlar valyutasida. Foydalanuvchi kvotasi ko'p akkaunt ochib aylanib o'tiladi, umumiy chegara esa jami xarajatni cheklaydi. Har chaqiruvdan oldin bugungi `ai_usage` xarajati yig'indisi solishtiriladi. Chegaraga yetilgan bo'lsa, chaqiruv qilinmaydi, foydalanuvchiga "hozir band" xabari chiqadi va admin kuniga bir marta xabardor qilinadi. Parallel chaqiruvlar chegarani biroz oshirishi mumkin, shuning uchun u zaxira bilan qo'yiladi.

## 6. Xarajatni loglash

- Har bir chaqiruvdan keyin bitta strukturali log yoziladi: vazifa, model, input va output token, xarajat, davomiylik (ms), provayder `request id`, foydalanuvchi ID.
- **Prompt va javob matni loglanmaydi**, faqat uzunligi.
- Narxlar `costs.py` da yoki config'da jadval sifatida turadi: model, 1M input token narxi, 1M output token narxi, manba URL va o'qilgan sana. Narx kodga xotiradan yozilmaydi, rasmiy narx sahifasidan olinadi.
- Kunlik xarajat yig'indisi (umumiy chegara uchun ham) `ai_usage` dan hisoblanadi.

## 7. Xato xabarlari

| Holat | Foydalanuvchiga |
| --- | --- |
| Timeout yoki ulanish xatosi | Xizmat javob bermadi, birozdan keyin qayta urinib ko'ring |
| 429 (limit) | Hozir so'rovlar ko'p, bir daqiqadan keyin urinib ko'ring |
| Foydalanuvchi kvotasi tugadi | Bugungi limit tugadi, ertaga soat 00:00 da yangilanadi |
| Umumiy kunlik chegara tugadi | Xizmat hozir band, keyinroq urinib ko'ring |
| Matn `AI_MAX_INPUT_CHARS` dan uzun | Matn juda uzun, uni <N> belgigacha qisqartiring |
| Boshqa xato | Xatolik yuz berdi, administrator xabardor qilindi |

Matnlar i18n kaliti orqali loyihaning barcha tillarida beriladi (standart uz/ru/en, `~/.claude/umumiy/i18n.md`). Texnik tafsilot faqat logga yoziladi.

## 8. Testlar

Client dependency qilib uzatiladi va testda mock bilan almashtiriladi. Haqiqiy API chaqirilmaydi. SDK'lar HTTP darajasidagi mock'larni ko'rmasligi mumkin, shuning uchun aynan client almashtiriladi.

Testlar ro'yxati:

1. Prompt fayli yuklanadi va o'zgaruvchilar to'g'ri qo'yiladi.
2. Muvaffaqiyatli javob: natija qaytadi, `ai_usage` va xarajat logi yoziladi.
3. JSON javob sxemaga mos kelmasa, xato bo'ladi.
4. Timeout, 429 va boshqa xatolar foydalanuvchi tilidagi to'g'ri xabarga o'giriladi.
5. Kvota tugaganda chaqiruv bo'lmaydi. Umumiy kunlik chegaraga yetilganda ham chaqiruv bo'lmaydi va admin xabardor qilinadi.
6. Chegaradan uzun matn provayderga yuborilmaydi. Chaqiruvdagi javob tokenlari chegarasi sozlamadagi qiymatga teng.
7. Xarajat hisobi: ma'lum token soni bo'yicha kutilgan summa chiqadi.
8. Javobda `<script>`, `<b` (yopilmagan teg) yoki `javascript:` havola bo'lsa, foydalanuvchiga xavfsiz matn boradi: web'da skript bajarilmaydi, Telegram'da xabar xatosiz yuboriladi.
