---
name: ui
description: Tayyor sahifalarni sayqallaydi - loyihadagi dizayn tizimini (ranglar, shriftlar, bo'shliqlar) aniqlab undan chetga chiqishlarni tuzatadi, 360px va 1440px ko'rinishni, loading, empty va error holatlarini hamda a11y'ni (kontrast, fokus, label, klaviatura) tekshiradi. Mavjud uslubga moslashadi, mantiq va API'ga tegmaydi, yangi UI kutubxona qo'shmaydi. Har sahifa alohida commit, OLDIN va KEYIN jadvali bilan. Qachon: funksiyalar tayyor bo'lib, mijozga ko'rsatish yoki topshirishdan oldin.
argument-hint: "[sahifa, marshrut yoki papka]"
disable-model-invocation: true
allowed-tools: Read(~/.claude/umumiy/**) Bash(git status *) Bash(git diff *) Bash(git log *) Bash(git branch *) Bash(git switch *) Bash(git add *) Bash(git commit *) Bash(git rev-parse *) Bash(git ls-files *) Bash(git grep *) WebFetch(domain:tailwindcss.com) WebFetch(domain:developer.mozilla.org) WebFetch(domain:www.w3.org) WebFetch(domain:playwright.dev)
---

# /ui — tayyor sahifalarni sayqallash

Argumentlar: $ARGUMENTS. Bo'sh bo'lsa, sahifalar ro'yxati ko'rsatiladi va tanlash so'raladi.

Qoidalar `~/.claude/umumiy/` da:
- `ish-tartibi.md`: branch, commit, vositalar, hisobot;
- `frontend.md`: mobile-first, holatlar, a11y, FE tekshiruvlari;
- `i18n.md`: yangi matnlar (empty va error) uchun;
- `telegram-webapp.md`: Telegram Mini App sahifalari uchun (mavzu ranglari, `MainButton` va `BackButton`, viewport va safe area, xavfli amallar tasdig'i).

Tekshiruvlar va chegaralar: [tekshiruv.md](tekshiruv.md).

**Faqat ko'rinish o'zgaradi:** mantiq, API, state va marshrutlarga tegilmaydi ([tekshiruv.md](tekshiruv.md), 6-bo'lim).

## 1. Qamrov va dizayn tizimi

- O'qiladi: `CLAUDE.md`, shablon, `docs/PROJECT_MAP.md` (Frontend bo'limi).
- **Telegram Mini App** bo'lsa (`telegram-web-app.js` ulangan), ranglar dizayn tizimidan emas, Telegram mavzu o'zgaruvchilaridan olinadi va 360px tekshiruviga viewport va safe area qo'shiladi (`telegram-webapp.md`, 3 va 5-bo'limlar).
- Qamrov aniqlanadi: sahifa komponentlari va ular ishlatadigan umumiy komponentlar.
- Dizayn tokenlari [tekshiruv.md](tekshiruv.md), 1-bo'lim bo'yicha yig'iladi va foydalanuvchiga jadval qilib ko'rsatiladi.
- Loyihada yagona tizim yo'q bo'lsa (har sahifa o'z ranglari bilan), eng ko'p ishlatilgan qiymatlardan tokenlar taklif qilinadi. Ular faqat ruxsat bilan va faqat 4-qadamda, 3-qadamdagi branch ochilgandan keyin config'ga yoziladi. Bu yerda faqat taklif jadvali ko'rsatiladi, aks holda o'zgarish `main` ishchi daraxtida qoladi.

## 2. Tekshiruv

- Qamrovdagi har sahifa [tekshiruv.md](tekshiruv.md) 2–5-bo'limlari bo'yicha tekshiriladi.
- Natija jadvalda beriladi: ID (`UI-01`…), sahifa, `fayl:qator`, toifa (bir xillik, 360, 1440, holat, a11y), daraja (🔴/🟡/🟢), taklif.
- 360 va 1440px ko'rinish [tekshiruv.md](tekshiruv.md), 3-bo'lim bo'yicha ko'riladi: Playwright skrinshoti yoki foydalanuvchi uchun DevTools qadamlari. Skrinshotdan oldin dev server ruxsat bilan ishga tushiriladi.

## 3. Reja

- Foydalanuvchi qaysi topilmalarni tuzatishni tanlaydi (AskUserQuestion, `multiSelect`).
- Branch: `feat/ui-<sahifa>` (`ish-tartibi.md`, 1-bo'lim).
- Oldindan OLDIN holati yozib qo'yiladi: skrinshot yoki tekshiruv jadvali, lint, `tsc` va build natijasi.

## 4. Tuzatish

- Ish sahifama-sahifa, kichik qadamlar bilan qilinadi. Har qadamdan keyin lint, `tsc --noEmit`, testlar va build ishga tushiriladi (`ish-tartibi.md`, 3-bo'lim).
- Faqat mavjud tokenlar va komponentlar ishlatiladi. Bir xil element sahifalarda turlicha bo'lsa, mavjud umumiy komponentga o'tkaziladi. Yangi umumiy komponent faqat ruxsat bilan yaratiladi.
- Yangi empty va error matnlari i18n kalitlari bilan, barcha tillarda qo'shiladi.
- Snapshot testi o'zgarsa, faqat ko'rinish o'zgargani tekshiriladi va bu hisobotda aytiladi.

## 5. Natija

- Har sahifa uchun alohida commit (ruxsat bilan): `fix(ui): <sahifa> sayqali`, yangi holat yoki komponent qo'shilsa `feat(ui): ...`. `style` turi ishlatilmaydi: u `git.md` ro'yxatida yo'q, faqat formatlash `chore` bilan commit qilinadi.
- OLDIN va KEYIN jadvali:

| Sahifa | Topilma | OLDIN | KEYIN |
| --- | --- | --- | --- |
| `/katalog` | 360px da gorizontal scroll | jadval ekrandan chiqadi | `overflow-x-auto`, scroll yo'q |

- 360 va 1440px qayta ko'riladi.
- `docs/CHANGELOG.md` ga yozuv qo'shiladi.

## Misol

```text
/ui /katalog
/ui src/pages/admin
```

## Hisobot

`ish-tartibi.md`, 4-bo'lim. Qo'shimcha:
- tokenlar jadvali;
- tuzatilgan va qoldirilgan topilmalar;
- foydalanuvchi qo'lda tekshiradigan qadamlar (360 va 1440px, klaviatura, holatlar).
