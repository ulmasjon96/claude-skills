# Multibot: bitta jarayon, ko'p bot tokeni

Skill'lar shu qoidalarga tayanadi: `/yangi-bot`, `/mavjud-bot`, `/deploy`. Loyiha profilida `Bot: multibot` bo'lsa ([ish-tartibi.md](ish-tartibi.md), 5-bo'lim), bu qoidalar majburiy. Multibot deyarli doim multi-tenant bo'ladi, shuning uchun [multi-tenant.md](multi-tenant.md) ham qo'llanadi: tenant = bot egasi.

**Rasmiy manbalar.** Versiya, metod nomlari va parametrlar har gal shu sahifalardan tekshiriladi:
- aiogram webhook: https://docs.aiogram.dev/en/latest/dispatcher/webhook.html;
- aiogram multibot misoli: https://github.com/aiogram/aiogram/blob/dev-3.x/examples/multibot.py;
- FSM storage: https://docs.aiogram.dev/en/latest/dispatcher/finite_state_machine/storages.html;
- Telegram `setWebhook`: https://core.telegram.org/bots/api#setwebhook.

## 1. Arxitektura

- **Bitta jarayon:** bitta aiogram 3 jarayoni (bitta `Dispatcher`, umumiy router'lar) barcha botlarga webhook orqali xizmat qiladi. Polling ishlatilmaydi.
- **Marshrut:** `POST /tg/<bot_uuid>`. `bot_uuid` — bazadagi bot yozuvining tashqi ID'si (UUID), token emas.
- **aiogram'ning tayyor `TokenBasedRequestHandler` i ishlatilmaydi.** Uning misolida token URL yo'lida turadi (`/webhook/bot/{bot_token}`), aiogram hujjatining o'zi buni tavsiya qilmaydi: token nginx va proxy loglariga tushadi ([xavfsizlik.md](xavfsizlik.md), X-16). U har bot uchun alohida secret ham bermaydi.
- **O'z handler'imiz** quyidagi tartibda ishlaydi:
  1. `X-Telegram-Bot-Api-Secret-Token` header'i URL'dagi `bot_uuid` dan hisoblangan secret (pastda) bilan `hmac.compare_digest` orqali solishtiriladi. O'tish davrida eski kalitdan hisoblangani ham qabul qilinadi. Bu qadam bazaga murojaat qilmaydi, chunki secret faqat `bot_uuid` va kalitdan hisoblanadi. Noto'g'ri yoki yo'q bo'lsa — 401, tana o'qilmaydi, keshga va bazaga murojaat yo'q (X-24). Mavjud va noma'lum `bot_uuid` uchun javob bir xil, shuning uchun begona 404 bilan 401 farqidan UUID mavjudligini bilib ololmaydi.
  2. `bot_uuid` bo'yicha bot yozuvi keshdan yoki bazadan topiladi. Topilmasa yoki bot faol bo'lmasa — 404. Bu holat faqat to'g'ri secret bilan, ya'ni o'chirilgan botning eski webhook'ida yuz beradi.
  3. Token ochiladi (X-25) va `Bot` obyekti keshdan olinadi yoki yaratiladi.
  4. Update fonda qayta ishlanadi, Telegram'ga darhol 200 qaytadi. `dispatcher.feed_update(bot, update)` handler'lar tugashini kutadi. Uni `await` qilinsa, sekin handler javobni kechiktiradi, Telegram update'ni qayta yuboradi va u ikki marta qayta ishlanishi mumkin. Shuning uchun `t = asyncio.create_task(dispatcher.feed_update(bot, update))`. Task havolasi to'plamda saqlanadi (`tasks.add(t)`, `t.add_done_callback(tasks.discard)`), aks holda task tugamay yo'qolishi mumkin. aiogram `SimpleRequestHandler(handle_in_background=True)` ham shunday qiladi. Handler qaytargan `TelegramMethod` webhook javobiga sig'maydi, u `await bot(natija)` bilan yuboriladi. Usul va nomlar aiogram hujjatidan va `aiogram/webhook/aiohttp_server.py` dan tekshiriladi.
- **Har bot uchun alohida secret:** `secret_token = HMAC-SHA256(WEBHOOK_SECRET_KEY, bot_uuid)` (hex). Shunda secret bazada saqlanmaydi, kalit faqat `.env` da. Ruxsat etilgan belgilar va uzunlik `setWebhook` hujjatidan tekshiriladi.
- **Kalit almashtirish** (X-24: o'tish davrida eski va yangi secret birga qabul qilinadi): yangi kalit `WEBHOOK_SECRET_KEY` ga, eskisi vaqtincha `WEBHOOK_SECRET_KEY_ESKI` ga yoziladi. Handler header'ni ikkala kalitdan hisoblangan secret bilan solishtiradi. Keyin barcha botlar uchun `setWebhook` yangi secret bilan qayta chaqiriladi va hammasi o'tgach, `WEBHOOK_SECRET_KEY_ESKI` olib tashlanadi. Usiz `setWebhook` hali o'tmagan botlar 401 oladi va update'lar yo'qoladi.
- **`Bot` obyektlari:**
  - bitta umumiy HTTP sessiya bilan ishlaydi (multibot misolidagidek);
  - hajmi cheklangan keshda turadi; token almashsa yoki bot o'chsa, keshdan chiqariladi;
  - jarayon to'xtaganda sessiya yopiladi.
- **Platforma boti** (bo'lsa) alohida marshrutda (`/tg/main`), o'z secret'i bilan ishlaydi.

## 2. Tokenlarni saqlash

- Token bazada [xavfsizlik.md](xavfsizlik.md), X-25 bo'yicha shifrlangan. Bir token ikki marta qo'shilmasligi uchun alohida `token_hmac` ustuni bor.
- Ochiq token logga, API javobiga va admin paneliga chiqmaydi. Ko'rsatiladigan narsa faqat `@username` va Telegram bot ID.
- Telegram bot ID'si token boshidagi raqam. U `getMe` natijasidagi `id` bilan solishtiriladi.

## 3. Kirish rejimi: bot kim bilan muloqot qiladi

Har bot yozuvida `access_mode` bor. Uni faqat bot egasi o'zgartiradi.

| Rejim | Kim yoza oladi | Ma'lumot doirasi |
| --- | --- | --- |
| `owner` (standart) | bot egasi va u qo'shgan yordamchilar | shu botning tenant'i |
| `public` | har kim (mijozlar uchun ochiq bot) | faqat shu botning tenant'i, mijoz faqat o'ziga tegishli yozuvlarni ko'radi |

- **Filtr outer middleware'da:** `owner` rejimida ro'yxatda yo'q foydalanuvchining update'i handler'ga yetmaydi. Unga javob berilmaydi yoki bir marta "bu bot shaxsiy" deyiladi. Urinish foydalanuvchi ID'si bilan, matnsiz loglanadi.
- **Yordamchilar ro'yxati bazada** (`bot_members`: bot, Telegram foydalanuvchi ID, rol, kim qo'shgan, qachon) va dinamik o'zgaradi:
  - egasi yordamchini bot ichida yoki web panelda qo'shadi va olib tashlaydi;
  - qo'shish usuli: taklif havolasi (`secrets.token_urlsafe(32)`, muddatli, bir martalik) yoki foydalanuvchi kontaktini yuborish;
  - o'zgarish darhol kuchga kiradi: a'zolik keshi o'zgarishda tozalanadi yoki TTL'i qisqa.
- **Rollar:**
  - `owner`: hammasi, shu jumladan yordamchilar, rejim va token;
  - `helper`: kundalik ish, lekin sozlamalar, yordamchilar ro'yxati va tokenga tegmaydi.
- **`public` rejimida ham** boshqa tenant ma'lumoti ko'rinmaydi: tenant botdan olinadi (4-bo'lim), mijozlar `(bot_id, telegram_user_id)` bo'yicha ajratiladi.

## 4. Tenant konteksti, FSM va limitlar

- **Tenant:** update kelgan bot → bot egasining tenant'i. U outer middleware'da kontekstga yoziladi va RLS'ga beriladi ([multi-tenant.md](multi-tenant.md), 2 va 5-bo'limlar).
- **Foydalanuvchi:** bitta odam bir nechta botda bo'lishi mumkin, shuning uchun foydalanuvchi yozuvi `(bot_id, telegram_user_id)` bo'yicha unique.
- **FSM:** `RedisStorage` da `DefaultKeyBuilder(with_bot_id=True)` qo'yiladi. Standart holatda bot ID kalitga kirmaydi va bir foydalanuvchining turli botlardagi holati aralashadi. `MemoryStorage` faqat lokal sinov uchun.
- **Limitlar:** throttling va rate limit bot bo'yicha alohida, shunda bitta bot boshqalarni sekinlashtirmaydi. Telegram limitlari ham har bot uchun alohida: rasmiy Bot FAQ'dan o'qiladi.

## 5. Botni qo'shish, almashtirish va o'chirish

**Qo'shish:**
1. Egasi tokenni bot ichida yoki web'da yuboradi. Bot ichida yuborilgan bo'lsa, token xabari darhol o'chiriladi, chat tarixida qolmaydi.
2. Format tekshiriladi, keyin `getMe` chaqiriladi: token ishlaydimi, bot ID va username. So'rov faqat `api.telegram.org` ga ketadi.
3. `token_hmac` bo'yicha dublikat tekshiriladi: bitta token faqat bitta tenant'ga tegishli.
4. Token shifrlab saqlanadi, `bot_uuid` yaratiladi.
5. `setWebhook` chaqiriladi: `url=<WEBHOOK_BASE_URL>/tg/<bot_uuid>`, `secret_token`, `allowed_updates`. Parametrlar rasmiy hujjatdan olinadi.
6. Xato bo'lsa, yozuv `failed` holatiga o'tadi yoki o'chiriladi.
7. Egasiga username va holat ko'rsatiladi, token ko'rsatilmaydi.

**Almashtirish** (egasi BotFather'da eski tokenni bekor qilgandan keyin):
1. Yangi token bilan `getMe` chaqiriladi. Bot ID eskisi bilan bir xil bo'lishi kerak. Boshqa bot bo'lsa, rad etiladi: u yangi bot sifatida qo'shiladi.
2. Shifrlangan qiymat yangilanadi, kesh tozalanadi, `setWebhook` qayta chaqiriladi.
3. Bir nechta worker bo'lsa, ularning keshi ham tozalanadi (Redis pub/sub yoki qisqa TTL).

**O'chirish:** token hali ishlasa, `deleteWebhook` chaqiriladi. Keyin token o'chiriladi, yozuv `deleted` holatiga o'tadi va kesh tozalanadi. Ma'lumotni saqlash muddati: [multi-tenant.md](multi-tenant.md), 7-bo'lim.

**Token ishlamay qolsa** (Telegram 401 qaytaradi): bot `token_invalid` holatiga o'tadi, update'lar qabul qilinmaydi va egasiga platforma boti yoki web orqali xabar beriladi.

## 6. Admin tushunchalari

- **Platforma admini:** `.env` dagi `ADMIN_IDS`, platforma boti va superadmin paneli ([multi-tenant.md](multi-tenant.md), 7-bo'lim).
- **Bot egasi va yordamchilar:** bazada, faqat o'z botini boshqaradi.
- `/rassilka`, `/analitika` va `/admin-panel bot` multibot'da faqat shu bot doirasida ishlaydi. Rassilka har bot uchun alohida token va limitlar bilan yuboriladi.

## 7. Lokal ishlab chiqish

- Webhook HTTPS talab qiladi. Lokal ishda ikki yo'l bor:
  - tunnel (ngrok yoki cloudflared, ruxsat bilan);
  - bitta test bot bilan polling. Bu faqat lokal sozlama va production'da o'chiq.
- Production tokenlari va bazasi lokalda ishlatilmaydi.

## 8. Testlar

- Noto'g'ri yoki yo'q secret → 401: mavjud va noma'lum `bot_uuid` uchun bir xil, bazaga murojaat yo'q (mock bilan tekshiriladi), `feed_update` chaqirilmaydi. To'g'ri secret, lekin bot yo'q yoki faol emas → 404.
- Sekin handler (masalan `asyncio.sleep`) webhook javobini kechiktirmaydi: 200 handler tugashidan oldin qaytadi.
- `owner` rejimi: egasi va yordamchi uchun handler ishlaydi, begona foydalanuvchiga javob yo'q. Yordamchi olib tashlangach, kirish darhol yopiladi.
- `public` rejimi: A botning mijozi B botning ma'lumotini ko'rmaydi ([multi-tenant.md](multi-tenant.md), 8-bo'lim).
- Token logga tushmaydi: qo'shish va almashtirish oqimlari loglarida token yo'q.
- Bazadagi token ochiq matn emas. Almashtirishda boshqa bot ID'si rad etiladi, keyin kesh yangilanadi.
- FSM: bir foydalanuvchining ikki botdagi holati aralashmaydi.
- Telegram API chaqiruvlari mock qilinadi ([testlar.md](testlar.md), 5-bo'lim).

## 9. Deploy

- nginx'da bitta `location /tg/` ilova portiga yo'naltiriladi. Token URL'da bo'lmagani uchun standart access log xavfsiz.
- `.env.example`: `ENCRYPTION_KEYS`, `WEBHOOK_SECRET_KEY`, `WEBHOOK_SECRET_KEY_ESKI` (bo'sh, faqat kalit almashtirishda), `WEBHOOK_BASE_URL`, `ADMIN_IDS`, `REDIS_URL` (FSM), platforma boti bo'lsa `BOT_TOKEN`. Qiymatlarni foydalanuvchi yozadi.
- Ishga tushganda fon vazifasi faol botlarning webhook'ini `getWebhookInfo` bilan tekshiradi va kerak bo'lsa qayta o'rnatadi. Chastotasi Telegram limitlari doirasida.
- Bir nechta worker'da `Bot` keshi har worker'da alohida: token almashtirilganda 5-bo'limdagi kesh tozalash ishlaydi.
