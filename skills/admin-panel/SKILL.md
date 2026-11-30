---
name: admin-panel
description: Admin panel qo'shadi yoki kengaytiradi - Django admin, sqladmin (FastAPI) yoki bot admin buyruqlari (ADMIN_IDS). Rollar, statistika, qidiruv, filtrlar va CSV yoki Excel eksport (formula injection'dan himoya bilan). Kutubxona parametrlarini rasmiy hujjatdan o'qiydi. Qachon: mijozga ma'lumotni ko'rish, boshqarish yoki yuklab olish uchun panel kerak bo'lganda.
argument-hint: "[django | sqladmin | bot] [izoh]"
disable-model-invocation: true
allowed-tools: Read(~/.claude/umumiy/**) Bash(git status *) Bash(git diff *) Bash(git log *) Bash(git branch *) Bash(git switch *) Bash(git add *) Bash(git commit *) Bash(git rev-parse *) WebFetch(domain:docs.djangoproject.com) WebFetch(domain:smithyhq.github.io) WebFetch(domain:docs.aiogram.dev) WebFetch(domain:core.telegram.org) WebFetch(domain:owasp.org)
---

# /admin-panel — Django admin, sqladmin yoki bot admin

Argumentlar: $ARGUMENTS

Qoidalar `~/.claude/umumiy/` da:
- `ish-tartibi.md`: branch, commit, hisobot;
- `xavfsizlik.md`: auth, IDOR, rate limit;
- `testlar.md`: testlar;
- `i18n.md`: admin matnlari.

Variantlar: [django-admin.md](django-admin.md), [sqladmin.md](sqladmin.md), [bot-admin.md](bot-admin.md). Eksport: [eksport.md](eksport.md).

## 1. Variant

- Stek `CLAUDE.md`, shablon va manifestlardan aniqlanadi:

  | Stek | Variant |
  | --- | --- |
  | Django | `django`: Django admin |
  | FastAPI + SQLAlchemy | `sqladmin` |
  | aiogram bot | `bot`: admin buyruqlari |

- Argument stek bilan mos kelmasa yoki bir nechta mos bo'lsa (masalan, bot + FastAPI), AskUserQuestion bilan so'raladi.
- Mavjud admin kodi bo'lsa, u o'qiladi va kengaytiriladi, qaytadan yozilmaydi.

## 2. Talablar

Bitta xabarda so'raladi (`docs/TZ.md` da bo'lsa, o'sha olinadi):

1. Rollar: kim kiradi va har biri nima qila oladi (ko'rish, o'zgartirish, o'chirish, eksport).
2. Qaysi modellar yoki ma'lumotlar ko'rinadi.
3. Statistika: qaysi ko'rsatkichlar, qaysi davr uchun.
4. Qidiruv maydonlari va filtrlar.
5. Eksport: CSV yoki Excel, qaysi maydonlar. Shaxsiy ma'lumot (telefon, pasport) faqat zarur bo'lsa kiradi.

## 3. Rasmiy hujjat va reja

- Variant faylidagi havolalar WebFetch bilan o'qiladi. Fayldagi "tekshirilmagan" bandlar albatta o'qiladi.
- Plan mode'da reja tuziladi: fayllar, rollar va ruxsatlar jadvali, eksport maydonlari, testlar.
- Yangi kutubxona faqat ruxsat bilan qo'shiladi: `sqladmin`, `itsdangerous`, Excel uchun `openpyxl`.
- Branch: `feat/admin-panel` (`ish-tartibi.md`, 1-bo'lim).

## 4. Qurish

Variant fayli bo'yicha, tartib bilan:

1. Kirish va rollar.
2. Ro'yxatlar: ustunlar, qidiruv, filtrlar, saralash.
3. Statistika.
4. Eksport ([eksport.md](eksport.md)).
5. Amallarni loglash: kim, qachon, nima qildi (eksport ham).

Har qadamdan keyin lint va testlar ishga tushiriladi.

## 5. Xavfsizlik

- Web admin standart `/admin/` yo'lida turmaydi: yo'l `.env` dan olinadi.
- Login'da rate limit (`xavfsizlik.md`).
- Admin'ga faqat ruxsat berilgan foydalanuvchi kiradi. Oddiy foydalanuvchi admin huquqini o'zi ololmaydi.
- Ommaviy amallar (o'chirish, eksport) ruxsat bilan cheklanadi va loglanadi.
- Eksportda formula injection'dan himoya bo'ladi (`eksport.md`).

## 6. Testlar

- Ruxsatsiz kirish: login'ga yo'naltirish, 403 yoki javob yo'q.
- Boshqa roldagi foydalanuvchi taqiqlangan amalni bajara olmaydi.
- Qidiruv va filtrlar to'g'ri natija beradi.
- Statistika ma'lum ma'lumotlar bo'yicha to'g'ri hisoblanadi.
- Eksport: ustunlar, kodlash (UTF-8) va formula himoyasi.
- Bot: admin bo'lmagan ID buyruqqa javob olmaydi.

## 7. Yakunlash

- **`.env.example`:** `ADMIN_IDS`, admin yo'li, sqladmin uchun maxfiy kalit va boshqalar, faqat nomlari.
- **`docs/PROJECT_MAP.md`:** admin yo'llari va bot admin buyruqlari "O'zgarmas kontrakt" ga yoziladi.
- **`docs/CHANGELOG.md`:** yangi yozuv.
- Commit ruxsat bilan: `feat(admin): <qisqa tavsif>`.

## Misol

```text
/admin-panel django buyurtmalar, statistika va Excel eksport
/admin-panel bot /stats va /export buyruqlari
```

## Hisobot

`ish-tartibi.md`, 4-bo'lim. Qo'shimcha:
- admin manzili yoki buyruqlar ro'yxati;
- rollar jadvali;
- `.env` ga yoziladigan o'zgaruvchilar nomlari;
- birinchi admin foydalanuvchini yaratish buyrug'i (masalan, `createsuperuser`).
