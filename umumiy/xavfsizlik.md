# Xavfsizlik tekshiruvlari

> G'oya manbasi: ship-gate skill'ining `references/checks.md` fayli (`claude-skills` repo'si, MIT, © Rajaraman Arumugam). Tekshiruvlar shu tizim steklariga (FastAPI, Django, aiogram, React, Node, PHP) moslab qayta yozilgan.

**Qanday ishlatiladi:**
- Qidiruv `git grep -nIE` bilan bajariladi. `node_modules`, `vendor`, `.venv`, `dist` va `build` o'tkazib yuboriladi. Test fayllaridagi topilmalar alohida belgilanadi.
- Har bir nomzod qatori o'qib tasdiqlanadi, aniq soxta yoki test qiymati hisobga olinmaydi.
- Maxfiy qiymat hech qayerga ko'chirilmaydi: faqat `fayl:qator` va `***`.
- **Talab** qismi yangi kod yozishda majburiy qoida: `/yangi-*`, `/mavjud-*` va integratsiya skill'lari unga amal qiladi. **Tekshiruv** qismi `/xavfsizlik`, `/tahlil` va `/topshir` uchun. Talab qismi yo'q bandlarda talab tekshiruvning teskarisi.
- Yangi band faqat fayl oxiriga, keyingi raqam bilan qo'shiladi: ID'lar boshqa skill'larda havola qilingan.

## X-01 · Maxfiy ma'lumot: 🔴

- `python3 ~/.claude/hooks/maxfiy-tekshir.py --hammasi`. Chiqish kodlari: 0 topilma yo'q, 1 nomzod bor, 2 tekshirib bo'lmadi (`⏭️`). 0 faqat tekshirilgan fayllar uchun: 2 MB dan katta, ikkilik va `node_modules`, `vendor`, `dist`, `build` ichidagi fayllar o'tkaziladi va stderr'da "tekshirilmadi: N ta fayl" deb sanaladi (`.env` ular ichida ham topiladi). Ro'yxatdagi matn fayllari `maxfiy-tekshir.py <fayl>` bilan, kattasi bo'laklab (`split -C 2M`) tekshiriladi.
- `.env` git'da: `git ls-files` da `.env`, `.env.*` yoki `*.env` (`.env.example` dan tashqari).
- `.env` git tarixida: `git log --all --format=%h --name-only -- .env '*/.env' '.env.*' '*/.env.*' '*.env' ':!*.env.example'`: oxirgi pathspec `.env.example` ni (ichki papkalarda ham) chiqaradi, aks holda deyarli har repoda yolg'on topilma chiqadi. Yechim sifatida kalitlarni almashtirish (rotate) taklif qilinadi.
- Frontend kodida maxfiy kalit: `VITE_` bilan boshlanadigan o'zgaruvchida token, secret yoki key.

## X-02 · `.env` `.gitignore` da emas: 🟡

- `git check-ignore -q --no-index .env` noldan farqli kod qaytaradi.

## X-03 · DEBUG production'da: 🔴

- FastAPI: `FastAPI(` ichida `debug=True`.
- Django: `DEBUG = True` qiymati env'dan o'qilmaydi yoki standart qiymati `True`.
- Production fayllarida (`Dockerfile`, `docker-compose.prod.yml`, systemd) `uvicorn ... --reload`.
- PHP: `display_errors` yoqilgan.

## X-04 · CORS: 🔴 yoki 🟡

- `allow_origins=["*"]`, `origin: '*'`, `CORS_ALLOW_ALL_ORIGINS = True`, `Access-Control-Allow-Origin: *`.
- Har qanday origin'ni qaytaradigan sozlamalar ham, ular `*` dan xavfliroq, chunki credentials bilan ishlaydi:
  - Node: `cors({ origin: true })`, `origin: (o, cb) => cb(null, true)`, `origin: /.*/`;
  - FastAPI/Starlette: `allow_origin_regex=".*"` yoki shunga o'xshash keng regex;
  - Django: `CORS_ALLOWED_ORIGIN_REGEXES` da `.*`, `^.*$` yoki nuqtasi ekranlanmagan domen (`r"^https://.*example.com$"`);
  - so'rovdagi `Origin` header'ini `Access-Control-Allow-Origin` ga ro'yxat bilan solishtirmasdan qaytaradigan kod (`req.headers.origin`, `request.headers.get("origin")`).
- `*` yoki har qanday origin credentials (`credentials: true`, `allow_credentials=True`, `CORS_ALLOW_CREDENTIALS = True`) bilan birga bo'lsa: 🔴. Credentials'siz: 🟡.

## X-05 · Autentifikatsiya: 🔴

- Barcha endpoint'lar ro'yxati olinadi ([fayllararo.md](fayllararo.md), 2-bo'lim). Har biri uchun himoya tekshiriladi:
  - FastAPI: `Depends(get_current_user)` yoki router darajasidagi `dependencies=[...]`;
  - DRF: `permission_classes` yoki `DEFAULT_PERMISSION_CLASSES`;
  - Express: auth middleware.
- Himoyasiz endpoint'lar ro'yxati foydalanuvchiga ko'rsatiladi va ochiq bo'lishi kerakmi, deb so'raladi.
- Ma'lumot o'zgartiradigan himoyasiz endpoint: 🔴.
- Bot: admin handler'larida `ADMIN_IDS` filtri bo'lishi kerak. Foydalanuvchi ID'si xabar matnidan emas, `from_user.id` dan olinadi.

## X-06 · IDOR: 🔴

- Yo'ldagi `{id}` bo'yicha obyekt olinadi, lekin uning egasi joriy foydalanuvchi bilan solishtirilmaydi.
- Multi-tenant loyihada egasi tekshiruvi tenant darajasida ham: X-26.

## X-07 · Kiruvchi ma'lumot tekshirilmaydi: 🟡

- FastAPI'da Pydantic sxemasiz `await request.json()`.
- DRF'da serializer'siz `request.data`.
- Express'da zod yoki joi'siz `req.body`.
- Botda matn uzunligi va formati tekshirilmaydi, callback ma'lumotiga tekshiruvsiz ishoniladi.

## X-08 · Rate limit: 🟡

- **Qidiriladigan vositalar:** `slowapi`, `fastapi-limiter`, `django-ratelimit`, DRF `throttle_classes`, `express-rate-limit`, aiogram throttling middleware, nginx `limit_req`.
- **Talab:** login, ro'yxatdan o'tish, parol tiklash va SMS yoki email yuboradigan endpoint'larda rate limit bo'lishi kerak.
- **Talab (brute force):** login, OTP, PIN va parol tiklashda:
  - hisob (login yoki telefon) va IP bo'yicha alohida hisoblagich. Har muvaffaqiyatsiz urinishdan keyin kechikish ortadi, chegaradan keyin hisob vaqtincha qulflanadi. Chegara va muddat sozlamada turadi;
  - javob foydalanuvchi bor-yo'qligini oshkor qilmaydi: "login yoki parol noto'g'ri", parol tiklashda "hisob bo'lsa, xabar yuborildi". Javob vaqti ham ikki holatda yaqin bo'ladi;
  - muvaffaqiyatli kirishda hisob hisoblagichi tozalanadi. Qulf va urinishlar parolsiz loglanadi;
  - hisoblagich Redis'da yoki bazada. Redis ishlamasa fail-closed ([redis.md](redis.md), 6-bo'lim);
  - testlar: chegaradan keyin qulf, qulf muddati tugagach kirish, mavjud va mavjud bo'lmagan login uchun bir xil javob.
- **Tekshiruv (brute force):** login, OTP yoki PIN tekshiradigan kodda urinishlar hisoblagichi yo'q: 🟡. Xato javobi foydalanuvchi bor-yo'qligiga qarab farq qiladi: 🟡.

## X-09 · Parol hash'i: 🔴

- **To'g'ri:** `argon2`, `bcrypt`, `passlib` yoki Django auth.
- **Xato:** parol `md5(`, `sha1(`, `sha256(` bilan yoki ochiq holda saqlanadi.

## X-10 · JWT: 🟡 yoki 🔴

- `exp`, `expires_delta` yoki `expiresIn` yo'q: 🟡.
- `algorithms=["none"]`, `verify=False` yoki `verify_signature: False`: 🔴.
- Secret kodga yozilgan yoki standart qiymatda (`secret`, `changeme`): 🔴.

## X-11 · Cookie va CSRF: 🟡

- `set_cookie(` yoki `res.cookie(` da `httponly`, `secure` yoki `samesite` yo'q.
- Django: `SESSION_COOKIE_SECURE` va `CSRF_COOKIE_SECURE` o'rnatilmagan.
- Cookie sessiyali forma yoki endpoint'da CSRF himoyasi yo'q, Django'da `@csrf_exempt`.

## X-12 · Xavfsizlik header'lari: 🟢

- Quyidagilardan birortasi bo'lishi kerak: `helmet`, Django `SecurityMiddleware` va `SECURE_*`, nginx `add_header`.
- Kerakli header'lar: CSP, `X-Content-Type-Options`, `Referrer-Policy`, HSTS.

## X-13 · SQL injection: 🔴

- SQL f-string, `+`, `%` yoki `.format` bilan yig'ilgan: `execute(f"...")`, `text(f"...")`, `raw(f"...")`, `"SELECT ..." + x`.
- JS: template literal bilan yig'ilgan SQL, masalan `` `SELECT ... ${x}` ``.

## X-14 · XSS va kod bajarish: 🔴 yoki 🟡

- **Qidiriladigan naqshlar:**
  - `dangerouslySetInnerHTML`, `.innerHTML =`, `document.write`, `v-html`;
  - Django `|safe`, `mark_safe`;
  - `eval(`, `new Function`;
  - `pickle.loads`, `SafeLoader` siz `yaml.load(`;
  - `shell=True`, `os.system`, `child_process.exec(`.
- **Daraja:** foydalanuvchi ma'lumoti yetib borsa 🔴, aks holda 🟡.
- **Talab:** foydalanuvchi matni ma'lumot sifatida chiqadi, HTML sifatida emas:
  - React'da oddiy `{matn}` (avtomatik escape). HTML kerak bo'lsa, allowlist sanitizer, kutubxona ruxsat bilan;
  - vanilla JS'da `textContent`, `innerHTML` emas;
  - Django va Jinja2'da avtomatik escape yoqiq. `|safe` va `mark_safe` faqat ilovaning o'zi yaratgan HTML uchun;
  - Telegram'da `parse_mode=HTML` (yoki `DefaultBotProperties` dagi standart rejim) bo'lsa, foydalanuvchi matni, ismi va bazadagi nomlar xabarga `html.escape(..., quote=False)` dan o'tib qo'shiladi. MarkdownV2'da maxsus belgilar escape qilinadi. Aks holda xabar yuborilmaydi yoki boshqa foydalanuvchiga soxta havola ko'rinadi;
  - PDF, Excel va email shablonlarida ham escape.
- **Tekshiruv (Telegram):** `parse_mode` HTML yoki MarkdownV2 bo'lgan joyda f-string yoki `.format` bilan `message.text`, `from_user.full_name`, `username` yoki bazadagi foydalanuvchi maydoni escape'siz qo'shilgan: 🟡. Matn boshqa foydalanuvchiga yoki adminga ko'rsatilsa: 🔴.

## X-15 · Fayl yuklash: 🟡

- `UploadFile`, `FileField` yoki `multer` bilan fayl qabul qilinadi.
- Tur va hajm cheklangan bo'lishi kerak.
- Fayl nomi tozalanishi yoki yangi nom berilishi kerak.
- Fayl statik ildizdan tashqarida saqlanishi kerak.

## X-16 · Maxfiy ma'lumot logda yoki URL'da: 🟡

- `password`, `token` yoki `secret` log chaqiruvlarida bor.
- Butun `request` obyekti logga yoziladi.
- Query parametrda `token=` yoki `password=`.
- **Talab:**
  - logga butun obyekt (`request`, `headers`, `update`, `settings`) emas, kerakli maydonlar yoziladi. Maxfiy qiymat log chaqiruviga berilmaydi;
  - ikkinchi qatlam — log sozlamasidagi maskalovchi filtr: Python'da `logging.Filter` yoki structlog processor, Node'da logger'ning redact sozlamasi. `password`, `token`, `secret`, `authorization`, `cookie`, `api_key`, `init_data` kalitlari va `~/.claude/hooks/maxfiy-tekshir.py` dagi `NAQSHLAR` ga mos qiymatlar `***` ga almashtiriladi;
  - bot tokeni Telegram API URL'ida turadi. So'rov URL'ini yozadigan HTTP kutubxona logi (masalan, `httpx` logger'i) `WARNING` darajasiga qo'yiladi. Kutubxona qaysi darajada nima yozishi uning hujjatidan tekshiriladi;
  - Sentry va boshqa xato xizmatlariga ketadigan ma'lumot `before_send` bilan tozalanadi (`/monitoring`);
  - filtr uchun test: token va parolli yozuv loglanganda chiqishda `***` turadi.
- **Tekshiruv:** log chaqiruvida `token`, `secret`, `password`, `authorization`, `init_data` nomli o'zgaruvchi yoki `request.headers`; log sozlamasida maskalovchi filtr yo'q; `httpx` kabi URL yozadigan kutubxona logi `INFO` yoki `DEBUG` da: 🟡.

## X-17 · Xato tafsiloti mijozga chiqadi: 🟡

- Traceback javobga yoziladi, `detail=str(e)`, Express'da `err.stack` javobda.

## X-18 · API hujjati production'da ochiq: 🟢

- FastAPI'da `docs_url` va `redoc_url` o'chirilmagan, DRF'da browsable API yoqilgan.

## X-19 · Telegram: 🔴

- Webhook'da `X-Telegram-Bot-Api-Secret-Token` tekshiriladi.
- Mini App `initData` server tomonida HMAC bilan tekshiriladi.
- Admin filtrlari `from_user.id` bo'yicha ishlaydi.
- **Talab (`initData`):**
  - imzo serverda tayyor funksiya bilan (aiogram `safe_parse_webapp_init_data`) yoki rasmiy algoritm bo'yicha tekshiriladi, solishtirish `hmac.compare_digest` bilan. Kriptografiya qo'lda o'ylab topilmaydi. Algoritm: https://core.telegram.org/bots/webapps#validating-data-received-via-the-mini-app;
  - `auth_date` muddati cheklanadi (sozlamada, masalan 24 soat), eskirgan ma'lumot rad etiladi;
  - foydalanuvchi ID'si faqat tekshirilgan ma'lumotdan olinadi. `initDataUnsafe` faqat interfeys uchun, serverga ID sifatida yuborilmaydi;
  - multibot'da imzo o'sha botning tokeni bilan tekshiriladi: bot marshrutdan aniqlanadi, token bazadan ochiladi (X-25);
  - `initData` logga yozilmaydi (X-16);
  - testlar: to'g'ri imzo, noto'g'ri imzo, eskirgan `auth_date`, boshqa botning tokeni bilan imzolangan ma'lumot.
- **Tekshiruv (`initData`):** foydalanuvchi ID'si `initDataUnsafe` dan yoki so'rov tanasidan olinadi: 🔴. `auth_date` tekshirilmaydi: 🟡. Solishtirish `==` bilan: 🟡.

## X-20 · Bog'liqliklardagi zaifliklar: 🔴 yoki 🟡

- Faqat o'rnatilgan vosita ishlatiladi:
  - `npm audit --omit=dev`, agar `package-lock.json` bo'lsa;
  - `.venv/bin/pip-audit`;
  - `composer audit`, agar `vendor/` bo'lsa;
  - `govulncheck ./...`, agar `go.mod` bo'lsa.
- Vosita yo'q bo'lsa: `⏭️ o'rnatilmagan`.
- `critical` va `high` darajadagi zaiflik: 🔴, `moderate`: 🟡.
- Daraja bermaydigan vosita (`pip-audit`, `govulncheck` faqat ID beradi: `PYSEC-`, `GHSA-`, `GO-`): standart 🟡, ID bilan. Daraja aniqlansa (advisory sahifasi), yuqoridagi qoida qo'llanadi.

## X-21 · Bog'liqlik manbalari: 🟡

- `package.json` da `git+`, `github:`, `http` yoki `file:` manbalar.
- `postinstall` va `preinstall` skriptlari.
- `*` yoki `latest` versiyalar.

## X-22 · Docker: 🔴 yoki 🟡

- `.env` image ichiga tushadi: `COPY . .` bor, lekin `.dockerignore` da `.env` yo'q. 🔴.
- Konteyner root foydalanuvchi bilan ishlaydi: 🟡.
- Baza porti `0.0.0.0` ga ochiq: 🟡.

## X-23 · SSRF: foydalanuvchi bergan URL'ga so'rov: 🔴

- **Qachon:** server foydalanuvchi yoki tenant bergan manzilga so'rov yuboradi: faylni URL'dan yuklash, havola ko'rinishi (preview), tenant sozlamasidagi webhook, RSS, URL mazmunini AI'ga berish, agent yoki integratsiya manzili.
- **Talab:**
  1. Sxema faqat `https` (loyiha ruxsat bersa `http` ham). `file:`, `ftp:`, `gopher:` va boshqalar rad etiladi. Port allowlist bo'yicha: odatda 443 va 80.
  2. Host DNS orqali aniqlanadi va natijadagi **har bir** IP tekshiriladi. Rad etiladi:
     - loopback: `127.0.0.0/8`, `::1`;
     - xususiy tarmoqlar: `10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`, `fc00::/7`;
     - link-local va bulut metadata manzili: `169.254.0.0/16` (`169.254.169.254`), `fe80::/10`;
     - `0.0.0.0/8`, CGNAT `100.64.0.0/10`, multicast, reserved;
     - IPv4-mapped IPv6 (`::ffff:127.0.0.1`), shuningdek o'nlik va o'n oltilik IP yozuvlari (`2130706433`, `0x7f000001`).

     Python'da `ipaddress` moduli (`is_private`, `is_loopback`, `is_link_local`, `is_reserved`, `is_multicast`, `is_unspecified`) va shu ro'yxat ishlatiladi.
  3. **DNS rebinding:** ulanish tekshirilgan IP'ga qilinadi yoki IP har ulanishda transport darajasida qayta tekshiriladi. Tekshiruvdan keyin host qayta resolve qilinmaydi.
  4. Redirect o'chiriladi yoki har qadam qayta tekshiriladi, ko'pi bilan 3 qadam.
  5. Ulanish va o'qish timeout'i, javob hajmi chegarasi, `Content-Type` allowlist ([integratsiya.md](integratsiya.md), 3-bo'lim).
  6. Ichki xato matni va javob tafsiloti foydalanuvchiga qaytarilmaydi.
  7. Imkon bo'lsa, domen allowlist yoki faqat tashqariga chiqadigan alohida proxy.
  8. Testlar: `http://127.0.0.1/`, `http://169.254.169.254/`, `http://[::1]/`, `http://0x7f000001/`, ichki IP'ga redirect, ichki IP qaytaradigan domen (soxta resolver bilan).
- **Tekshiruv:** `requests.`, `httpx.`, `aiohttp`, `urllib.request.urlopen`, `fetch(`, `axios`, Go'da `http.Get` yoki `client.Do` ga beriladigan URL so'rovdan, formadan, bot xabaridan yoki bazadagi tenant sozlamasidan keladi va tekshiruv funksiyasidan o'tmaydi: 🔴. Manzil kodda qattiq yozilgan provayder manzili bo'lsa: ➖.

## X-24 · Kiruvchi webhook imzosi: 🔴

- **Talab** ([integratsiya.md](integratsiya.md), 4-bo'lim tartibi bilan birga):
  - imzo yoki secret har qanday mantiqdan oldin tekshiriladi. Noto'g'ri bo'lsa, 401/403 yoki provayder protokolidagi xato qaytadi va bazada hech narsa o'zgarmaydi;
  - HMAC xom body baytlari ustida hisoblanadi, JSON parse qilinib qayta yig'ilgan matn ustida emas;
  - solishtirish doimiy vaqtli: Python `hmac.compare_digest`, Node `crypto.timingSafeEqual`, Go `hmac.Equal`;
  - provayder vaqt belgisi yuborsa, replay oynasi qo'llanadi (masalan 5 daqiqa), takroriy event ID idempotent qayta ishlanadi;
  - secret `.env` da yoki X-25 bo'yicha bazada shifrlangan. U har integratsiya uchun alohida: multibot'da har bot, multi-tenant'da har tenant. Rotatsiya paytida eski va yangi secret vaqtincha birga qabul qilinadi;
  - Telegram webhook: `X-Telegram-Bot-Api-Secret-Token` (X-19);
  - imzo usuli faqat provayderning rasmiy hujjatidan olinadi ([integratsiya.md](integratsiya.md), 1-bo'lim). Imzosi yo'q provayderda URL'dagi tasodifiy token va rasman e'lon qilingan IP ro'yxati ishlatiladi;
  - testlar: imzosiz so'rov, noto'g'ri imzo, eskirgan vaqt belgisi, takroriy event.
- **Tekshiruv:** webhook va callback endpoint'lari ro'yxati tuziladi (`webhook`, `callback`, `notify`, provayder nomlari). Imzo yoki secret tekshiruvi yo'q: 🔴. U mantiqdan keyin turadi yoki `==` bilan solishtiriladi: 🟡.

## X-25 · Maxfiy ma'lumot bazada ochiq saqlanadi: 🔴

- **Qachon:** ilova uchinchi tomon kalitini saqlaydi: tenant yoki foydalanuvchi bergan bot tokeni, API kaliti, OAuth refresh token, SMTP paroli, merchant kaliti, agent kaliti.
- **Talab:**
  - qiymat bazada autentifikatsiyali shifr bilan saqlanadi: AES-GCM yoki Fernet. Kutubxona (`cryptography`) ruxsat bilan qo'shiladi, kriptografiya qo'lda yozilmaydi. Rasmiy hujjat: https://cryptography.io/en/latest/fernet/;
  - **kalit bazadan alohida:** `.env` da yoki KMS/Vault'da. U bazada, backup'da va repo'da bo'lmaydi, shuning uchun o'g'irlangan dump'dan qiymatni ochib bo'lmaydi;
  - **kalit versiyasi:** shifrlangan qiymat yonida kalit ID saqlanadi yoki `MultiFernet` ishlatiladi. `.env` da kalitlar ro'yxati (masalan, `ENCRYPTION_KEYS`), birinchisi asosiy;
  - **almashtirish (rotatsiya):**
    1. yangi kalit ro'yxat boshiga qo'shiladi va deploy qilinadi;
    2. fon vazifasi barcha qiymatlarni yangi kalit bilan qayta shifrlaydi va jarayonni loglaydi;
    3. eski kalitli qatorlar soni 0 bo'lgach, eski kalit olib tashlanadi.

    Tartib `docs/DEPLOY.md` ga yoziladi;
  - ochilgan qiymat faqat ishlatish paytida xotirada turadi. U logga, API javobiga va frontend'ga chiqmaydi: API faqat "o'rnatilgan" va oxirgi 4 belgini qaytaradi;
  - qiymat bo'yicha qidirish kerak bo'lsa (masalan, bir token ikki marta qo'shilmasin), alohida HMAC ustuni ishlatiladi, shifr emas;
  - parol shifrlanmaydi, hash'lanadi (X-09);
  - testlar: bazadagi qiymat ochiq matn emas; boshqa kalit bilan ochilmaydi; rotatsiyadan keyin eski va yangi yozuvlar o'qiladi.
- **Tekshiruv:** modelda `token`, `api_key`, `secret`, `access_token`, `refresh_token`, `client_secret` kabi ustun oddiy `String`, `Text` yoki `CharField` va shifrlash qatlamisiz: 🔴. Shifrlash kaliti kodda yoki bazada: 🔴. Kalit versiyasi va rotatsiya tartibi yo'q: 🟡.

## X-26 · Multi-tenant izolyatsiyasi: 🔴

- **Qachon:** loyiha profilida `Multi-tenant: ha` ([ish-tartibi.md](ish-tartibi.md), 5-bo'lim) yoki [multi-tenant.md](multi-tenant.md) ning 1-bo'limidagi belgilar bor.
- **Talab:** `multi-tenant.md`, 2–8-bo'limlar: tenant konteksti, har kirish nuqtasida egasi tekshiruvi, ID'lar, RLS, kesh va fayllar, superadmin, A/B testlar.
- **Tekshiruv:** `multi-tenant.md`, 9-bo'lim (MT-01–MT-11). Har MT topilmasi shu band ostida, MT ID bilan yoziladi. Barcha kirish nuqtalari jadvali va A/B testlari: `/tenant-tekshir`.

## X-27 · Yaqinda qo'shilgan kirish nuqtalari (AI yozgan kod): 🔴 yoki 🟡

AI yordamida tez yozilgan kodda ko'pincha uchta narsa unutiladi: huquq tekshiruvi, egasini tekshirish va kiruvchi ma'lumot validatsiyasi. Shuning uchun yaqinda qo'shilgan endpoint va handler'lar alohida, birinchi navbatda tekshiriladi.

- **Talab:** har yangi kirish nuqtasi (endpoint, bot handler, callback, WebSocket, webhook, admin view) uchta tekshiruvdan o'tadi va ularning har biriga test bor:
  1. **huquq:** autentifikatsiya va rol (X-05);
  2. **egasi:** obyekt joriy foydalanuvchiga yoki tenant'ga tegishli (X-06; multi-tenant'da X-26);
  3. **validatsiya:** kiruvchi ma'lumot sxema bilan tekshiriladi (X-07): Pydantic, serializer, zod; botda uzunlik, format va `callback_data`.
- **Tekshiruv:**
  1. **Davr:** oxirgi `docs/AUDIT.md` sanasidan, u yo'q bo'lsa oxirgi 30 kun. Argumentda davr berilsa, o'sha.
  2. **Commit'lar:** `git log --since=<sana> --date=short --format='%h %ad %an %s | %(trailers:key=Co-authored-by,valueonly,separator=%x2C )'` (`|` dan keyin tanadagi `Co-Authored-By:` qiymatlari; kalit katta-kichik harfni farqlamaydi). Tanasida `Co-Authored-By:` qatorida AI vositasi (Claude va boshqalar) ko'rsatilgan commit'lar 🤖 bilan belgilanadi. Ular birinchi tekshiriladi. Tizimda bu qator o'chirilgan (`settings.tizim.json`, `attribution`), shuning uchun Claude'ning yangi commit'larida 🤖 chiqmaydi: davrdagi barcha commit'lar 🤖 siz ham to'liq tekshiriladi.
  3. **Qo'shilgan kirish nuqtalari:** `git log --since=<sana> -p --unified=0` dagi `+` qatorlardan endpoint va handler naqshlari bo'yicha topiladi (`~/.claude/skills/tenant-tekshir/inventar.md`, 1-bo'lim). Har birining hozirgi `fayl:qator` i `git grep` bilan aniqlanadi.
  4. **Har biri uchun** huquq, egasi va validatsiya kodni o'qib baholanadi: ✅, 🔴, 🟡 yoki ➖ (masalan, ochiq health endpoint'da egasi yo'q).
  5. **Daraja:** ma'lumotni o'qiydigan yoki o'zgartiradigan kirish nuqtasida huquq yoki egasi tekshiruvi yo'q: 🔴. Validatsiya yo'q yoki to'liq emas: 🟡. Test yo'q: 🟡.
- **Natija** hisobotda alohida bo'lim bo'ladi: "🤖 Yaqinda qo'shilgan kirish nuqtalari" jadvali (kirish nuqtasi, `fayl:qator`, commit, 🤖, huquq, egasi, validatsiya, topilma).

