<!-- Shablon: sayt va landing page (HTML/CSS/JS, PHP). Loyiha CLAUDE.md fayli uni import qiladi. Tizim tavsifi: qollanma/10-ish-tizimi.md -->

# Loyiha turi: sayt / landing page

Bu umumiy shablon. Loyiha `CLAUDE.md` faylidagi farqlar shu shablondan ustun turadi. Stekdagi har bir kutubxona loyihaga baribir faqat ruxsat bilan qo'shiladi.

## Stek

- HTML5, CSS3 va vanilla JS (ES modules). CSS framework va bundler (Vite) faqat ruxsat bilan.
- PHP (qo'llab-quvvatlanayotgan versiya: https://www.php.net/supported-versions.php dan tekshiriladi, xavfsizlik yangilanishlari tugagan yoki bir yil ichida tugaydigan versiya yangi loyihada tanlanmaydi) faqat server tomoni kerak bo'lganda: formani qabul qilish, xat yuborish, Telegram'ga yuborish.
- Baza kerak bo'lsa: PDO bilan MySQL/PostgreSQL, migratsiyalar `migrations/` papkasida raqamlangan SQL fayllar (`001_init.sql`, qaytarish `001_init.down.sql`) ko'rinishida. Qo'llanganlari `schema_migrations(version, applied_at)` jadvalida: runner (`/migratsiya`) faqat unda yo'q fayllarni raqam tartibida qo'llaydi, fayl va yozuv bitta tranzaksiyada. MySQL'da DDL tranzaksiyani o'zi yopadi: yozuv fayl xatosiz tugagach qo'shiladi, yarim qo'llangan fayl qo'lda tekshiriladi.

## Papka tuzilmasi

```text
.
├── public/              # veb-server ildizi: faqat shu papka ochiq
│   ├── index.html
│   ├── assets/{css,js,img,fonts}
│   └── api/             # yupqa PHP endpoint'lar (send.php), mantiq src/ da
├── src/                 # PHP mantiq: validatsiya, xat, sozlama (veb orqali ochiq emas)
├── migrations/          # baza bo'lsa
├── tests/               # PHPUnit (composer bo'lsa)
├── docs/
├── .env, .env.example   # public/ dan tashqarida
├── composer.json        # PHP bo'lsa
├── package.json         # faqat dev vositalar: prettier, eslint
└── eslint.config.mjs    # .prettierrc va (PHP bo'lsa) .php-cs-fixer.php ham shu yerda
```

Hosting faqat bitta papka bersa (repo ildizi veb-ildiz bo'ladi), ro'yxat bilan yopish (`.env`, `src/`) yetmaydi: `migrations/`, `tests/`, `composer.lock` va nuqtali fayllar ochiq qoladi. Ildizdagi `.htaccess` hamma so'rovni `public/` ga yo'naltiradi:

```apache
RewriteEngine On
RewriteCond %{REQUEST_URI} !^/public/
RewriteRule ^(.*)$ public/$1 [L]
<FilesMatch "^\.">
    Require all denied
</FilesMatch>
```

nginx hostingda `.htaccess` ishlamaydi: `root` `public/` ga qaratiladi. Deploy'dan keyin `/.env`, `/migrations/001_init.sql`, `/composer.lock` 403 yoki 404 berishi tekshiriladi.

## Buyruqlar

- Formatlash: `npx --no prettier --write .`, tekshirish: `npx --no prettier --check .`
- JS lint: `npx --no eslint public/assets/js`
- PHP: formatlash `vendor/bin/php-cs-fixer fix`, sintaksis `php -l <fayl>`, testlar `vendor/bin/phpunit`
- Lokal server: statik sayt uchun `python3 -m http.server 8000 -d public`, PHP bilan `php -S localhost:8000 -t public`
- Vosita `node_modules/.bin/` yoki `vendor/bin/` da bo'lmasa, `npx` bilan yuklab olma. O'rnatishni taklif qil: `npm i -D prettier eslint @eslint/js globals`, `composer require --dev friendsofphp/php-cs-fixer phpunit/phpunit`.

## Qoidalar

- Semantik HTML: `header`, `nav`, `main`, `section`, `footer`. Har sahifada bitta `h1`.
- `<html lang>`, `meta viewport`, `title` va `meta description` majburiy.
- Rasmlar: `alt`, `width` va `height` majburiy. Birinchi ekrandan pastdagilarga `loading="lazy"`. Format webp yoki avif.
- CSS mobile-first. Rang va o'lchamlar `:root`dagi CSS o'zgaruvchilarida turadi. `!important` ishlatma.
- JS `type="module"` yoki `defer` bilan ulanadi, global o'zgaruvchi yo'q. Foydalanuvchi matni `textContent` orqali qo'yiladi, `innerHTML` orqali emas.
- Accessibility: `label` bilan forma maydonlari, `:focus-visible`, yetarli kontrast, harakat uchun `button`.
- Tashqi skript va CDN (analytics, chat vidjet, shriftlar) faqat ruxsat bilan.

## Xavfsizlik

- Forma server tomonida tekshiriladi: majburiy maydonlar, uzunlik, email `filter_var($email, FILTER_VALIDATE_EMAIL)` bilan. `filter_var` da telefon filtri yo'q: telefon [`~/.claude/umumiy/ozbekiston.md`](../umumiy/ozbekiston.md), 1-bo'lim bo'yicha normallanadi va `preg_match('/^\+998\d{9}$/', $tel)` bilan tekshiriladi. Klient tomondagi tekshiruv faqat qulaylik uchun.
- Spamga qarshi honeypot maydon va IP bo'yicha rate limit. CAPTCHA faqat ruxsat bilan.
- Sessiya ishlatadigan formalarda CSRF token bo'lsin.
- Chiqishda `htmlspecialchars($s, ENT_QUOTES, 'UTF-8')` ishlat.
- Telegram'ga yuboriladigan forma matni `parse_mode` siz yuboriladi. `parse_mode=HTML` kerak bo'lsa, har maydon `htmlspecialchars($s, ENT_NOQUOTES, 'UTF-8')` dan o'tadi ([xavfsizlik.md](../umumiy/xavfsizlik.md), X-14).
- Xat yuborishda foydalanuvchi matnini header'ga qo'yma, `\r` va `\n` belgilarini rad et.
- Bot token, SMTP paroli va API kalitlar faqat `.env`da. Ular hech qachon klient JS ichida bo'lmasin.
- Fayl yuklashda tur va hajmni tekshir, faylni yangi nom bilan `public/`dan tashqarida saqla.
- Baza so'rovlari faqat PDO prepared statement bilan bajarilsin.
- Xavfsizlik header'lari: `Content-Security-Policy`, `X-Content-Type-Options: nosniff`, `Referrer-Policy`.
- Production'da `display_errors=Off`. Foydalanuvchiga texnik tafsilotsiz xato xabari ko'rsatilsin.

## Tayyor mezoni

- prettier, eslint va php-cs-fixer toza, `php -l` xatosiz, testlar o'tadi.
- Hisobotda sahifani mobil (360px) va desktop (1440px) o'lchamlarda qanday tekshirish kerakligi yozilgan.

## Deploy

- Veb-server ildizi (document root) `public/` ga qaratiladi. Hosting faqat bitta papka bersa, yuqoridagi `.htaccess` qoidasi ishlatiladi.
- Serverga `node_modules/`, `tests/`, `.git/` va dev config'lar yuklanmaydi.
- PHP bo'lsa, serverda `composer install --no-dev --optimize-autoloader` ishga tushiriladi.
- `.env` serverda `.env.example` asosida qo'lda yaratiladi va `public/` dan tashqarida turadi.
- Baza bo'lsa, `migrations/` dagi `schema_migrations` da yo'q SQL fayllar raqam tartibida runner bilan qo'llanadi.
- Production'da HTTPS yoqilgan va `display_errors=Off`.
