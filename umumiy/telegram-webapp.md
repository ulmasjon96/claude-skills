# Telegram Mini App (WebApp): interfeys va xavfli amallar

Skill'lar shu qoidalarga tayanadi: `/yangi-bot` (mini-app), `/mavjud-bot`, `/ui`, `/mavjud-sayt`. Umumiy frontend mezoni: [frontend.md](frontend.md). Matnlar: [i18n.md](i18n.md).

**Rasmiy manba:** https://core.telegram.org/bots/webapps. Metod, maydon va CSS o'zgaruvchilari nomlari kod yozishdan oldin shu sahifadan tekshiriladi ([integratsiya.md](integratsiya.md), 1-bo'lim).

## 1. Ulash va versiyalar

- Telegram'ning rasmiy skripti `index.html` da ulanadi: `https://telegram.org/js/telegram-web-app.js`. npm paketlari faqat ruxsat bilan.
- Ishga tushganda: `WebApp.ready()`, kerak bo'lsa `WebApp.expand()`.
- **API Telegram ilovasining versiyasiga bog'liq.** Yangi imkoniyat ishlatishdan oldin `WebApp.isVersionAtLeast('<versiya>')` bilan tekshiriladi. Eski versiyada oddiy muqobil ishlaydi va xato chiqmaydi. Masalan: `SecondaryButton` 7.10 dan, safe area 8.0 dan, `DeviceStorage` va `SecureStorage` 9.0 dan.
- Mini App oddiy brauzerda ochilsa (`initData` bo'sh), sahifa buni tushunarli xabar bilan aytadi.

## 2. `initData`: server tekshiruvi

- Talablar faqat [xavfsizlik.md](xavfsizlik.md), X-19 da: imzo serverda, `auth_date` muddati, foydalanuvchi ID'si faqat tekshirilgan ma'lumotdan, multibot'da o'sha botning tokeni. Bu yerda takrorlanmaydi.
- Amalga oshirish namunasi (aiogram va FastAPI): `~/.claude/skills/yangi-bot/mini-app.md`, 1-bo'lim.
- `initDataUnsafe` faqat interfeys uchun: ism ko'rsatish yoki standart tilni tanlash. U serverga ID sifatida yuborilmaydi va unga asoslanib ruxsat berilmaydi.

## 3. Mavzu ranglari

- Ranglar kodga qattiq yozilmaydi. Telegram beradigan CSS o'zgaruvchilari ishlatiladi: `--tg-theme-bg-color`, `--tg-theme-text-color`, `--tg-theme-hint-color`, `--tg-theme-link-color`, `--tg-theme-button-color`, `--tg-theme-button-text-color`, `--tg-theme-secondary-bg-color`, `--tg-theme-section-bg-color`, `--tg-theme-destructive-text-color` va boshqalar. Yorug' yoki qorong'i rejim: `WebApp.colorScheme` va `--tg-color-scheme`.
- Tailwind yoki dizayn tokenlari shu o'zgaruvchilarga bog'lanadi. Telegram'dan tashqarida ochilganda zaxira qiymatlar turadi.
- `themeChanged` hodisasida interfeys qayta chizilishi kerak emas: CSS o'zgaruvchilari o'zi yangilanadi. JS'da hisoblangan rang bo'lsa, shu hodisada yangilanadi.
- Kontrast ikkala rejimda tekshiriladi, kamida 4.5:1 ([frontend.md](frontend.md), 5-bo'lim). Xavfli amal tugmasi `destructive` rangida.

## 4. Tugmalar

- **MainButton** — sahifaning asosiy amali (Yuborish, To'lash, Saqlash):
  - matni i18n kaliti orqali (`setText`), so'rov paytida `showProgress()` va `disable()`, tugagach `hideProgress()` va `enable()`;
  - forma noto'g'ri bo'lsa, tugma o'chiq yoki bosilganda xatolar ko'rsatiladi;
  - `onClick` handler'i sahifadan chiqishda `offClick` bilan olib tashlanadi (React'da `useEffect` tozalovi). Aks holda handler'lar ko'payib, amal ikki marta bajariladi;
  - bir sahifada asosiy amal faqat bitta.
- **SecondaryButton** (7.10 dan) — ikkinchi darajali amal. Eski versiyada sahifa ichidagi oddiy tugma.
- **BackButton** — ichki sahifalarda ko'rsatiladi va router tarixiga qaytaradi. Bosh sahifada yashiriladi. Handler xuddi shunday tozalanadi.
- **Haptic:** `HapticFeedback.notificationOccurred('success' | 'error' | 'warning')` natija uchun, `selectionChanged()` tanlov uchun. Haddan tashqari ishlatilmaydi.

## 5. Mobil o'lchamlar

- Mobile-first, 360px dan boshlab, bosiladigan elementlar kamida 44×44px ([frontend.md](frontend.md), 1-bo'lim).
- **Balandlik:** joylashuv `viewportStableHeight` (`--tg-viewport-stable-height`) bo'yicha. `viewportHeight` animatsiya paytida o'zgaradi, rasmiy hujjat uni elementni pastga qotirish uchun tavsiya qilmaydi. `100vh` ishlatilmaydi.
- **Safe area** (8.0 dan): `safeAreaInset`, `contentSafeAreaInset` va mos CSS o'zgaruvchilari. Ular to'liq ekran rejimida va chetlari kesilgan ekranlarda kontent yopilib qolmasligi uchun kerak.
- Klaviatura ochilganda forma maydoni va xato matni ko'rinib turadi.
- `disableVerticalSwipes()` (7.7 dan) faqat sahifadagi vertikal imo-ishoralar Telegram'ning yopish harakati bilan to'qnashsa.
- Sinov: iOS, Android va Telegram Desktop, yorug' va qorong'i rejim, 360px va katta ekran.

## 6. Xavfli amallar: tasdiq va PIN

**Xavfli amal:** o'chirish, to'lov va pul o'tkazish, rol yoki egasini o'zgartirish, token yoki kalitni almashtirish, ommaviy rassilka, agentga buyruq.

**Tasdiq:**
- `showConfirm` yoki `showPopup` (`destructive` turdagi tugma bilan). Matn aniq nima bo'lishini va qaytarib bo'lmasligini aytadi, masalan: "3 ta buyurtma o'chiriladi. Qaytarib bo'lmaydi."
- Tasdiq faqat interfeysda. Server baribir huquqni ([xavfsizlik.md](xavfsizlik.md), X-05 va X-26) va takroriy so'rovni tekshiradi: har amal uchun idempotentlik kaliti, ikkinchi so'rov amalni qayta bajarmaydi.
- To'ldirilayotgan forma tasodifan yopilmasligi uchun `enableClosingConfirmation()`, saqlangach `disableClosingConfirmation()`.

**PIN** (yuqori xavfli amallar uchun, loyiha tanlasa):
- PIN serverda hash'lanadi (X-09: argon2 yoki bcrypt). U `initData`, `CloudStorage`, `DeviceStorage`, logga va analitikaga ochiq holda tushmaydi.
- **Urinishlar cheklanadi** ([xavfsizlik.md](xavfsizlik.md), X-08): chegaradan keyin progressiv kechikish va vaqtincha qulf.
- To'g'ri PIN'dan keyin server qisqa muddatli (masalan, 5 daqiqa) tasdiq tokeni beradi. U faqat shu foydalanuvchi va shu amal turi uchun, bir martalik.
- PIN maydoni: `inputmode="numeric"`, `autocomplete="off"`, raqamlar ko'rsatilmaydi.
- PIN unutilsa, uni bot orqali (egasining Telegram akkaunti) va kutish muddati bilan tiklash mumkin.
- **Biometriya** (`BiometricManager`, 7.2 dan) faqat qulaylik: u qurilmada tasdiqlaydi, server esa o'z tasdiq tokenini baribir talab qiladi. Ishlatilsa, rasmiy hujjat bo'yicha va loyiha bilan kelishilgan holda.
- **`SecureStorage`** (9.0 dan) qurilmada qisqa maxfiy qiymat saqlash uchun. U server tomonidagi PIN hash'i va tasdiq tokeni o'rnini bosmaydi.

## 7. Testlar va qo'lda sinov

- **Avtomatik:**
  - tugma handler'lari qayta render'da ko'paymaydi;
  - xavfli amal endpoint'i tasdiq tokenisiz yoki eskirgan token bilan rad etiladi;
  - takroriy so'rov amalni ikki marta bajarmaydi;
  - PIN urinishlari chegaradan keyin qulflanadi;
  - `initData` testlari: X-19.
- **Qo'lda:** 5-bo'limdagi qurilmalar va rejimlar; Telegram'ning eski versiyasida yangi API'siz sahifa ishlashi; sahifa oddiy brauzerda ochilganda xabar.
