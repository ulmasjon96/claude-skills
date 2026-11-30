---
name: xavfsizlik
description: Deploydan oldin tezkor xavfsizlik tekshiruvi. Maxfiy ma'lumotlarni maxfiy-tekshir.py bilan qidiradi, keyin DEBUG, CORS, auth va himoyasiz endpoint'lar, IDOR, rate limit va brute force, JWT, cookie, SQLi, XSS (shu jumladan Telegram HTML), logdagi maxfiy ma'lumot, initData, SSRF, webhook imzolari, bazada ochiq saqlangan kalitlar, fayl yuklash, Docker va bog'liqliklardagi zaifliklarni tekshiradi. Faqat o'qiydi, natijani 🔴/🟡/🟢 bilan ko'rsatadi. Qachon: deploy yoki topshirishdan oldin, yoki auth va xavfsizlikka oid o'zgarishdan keyin.
argument-hint: "[papka yoki qism, ixtiyoriy] [--davr YYYY-MM-DD]"
disable-model-invocation: true
disallowed-tools: Edit Write NotebookEdit
allowed-tools: Read(~/.claude/umumiy/**) Bash(git status *) Bash(git log *) Bash(git rev-parse *) Bash(git ls-files *) Bash(git grep *) Bash(git check-ignore *) Bash(python3 ~/.claude/hooks/maxfiy-tekshir.py *)
---

# /xavfsizlik — deploydan oldin xavfsizlik tekshiruvi

Qamrov: $ARGUMENTS. Bo'sh bo'lsa, butun loyiha tekshiriladi.

**Bu skill faqat o'qiydi:**
- hech qanday fayl yozilmaydi va o'zgarmaydi, topilmalar tuzatilmaydi;
- `.env` o'qilmaydi;
- testlar ishga tushirilmaydi.

**Manbalar:**
- tekshiruvlar, qidiruv naqshlari va darajalar: `~/.claude/umumiy/xavfsizlik.md` dagi barcha X bandlari (har birining **Tekshiruv** qismi);
- vositalar: `~/.claude/umumiy/ish-tartibi.md`, 3-bo'lim (tekshirish rejimi);
- endpoint'lar ro'yxati: `~/.claude/umumiy/fayllararo.md`, 2-bo'lim.

## 1. Tayyorgarlik

- Loyiha ildizini `git rev-parse --show-toplevel` bilan aniqla. Git bo'lmasa, maxfiy ma'lumot Glob va Read bilan qidiriladi, git tarixiga oid bandlar `⏭️` bo'ladi.
- Stekni aniqla. Manbalar: `CLAUDE.md`, manifest fayllar va `docs/PROJECT_MAP.md` (undagi endpoint'lar ro'yxati X-05 da ishlatiladi).
- Profilni o'qi (`~/.claude/umumiy/ish-tartibi.md`, 5-bo'lim). `Multi-tenant: ha` bo'lsa yoki belgilari topilsa, X-26 (MT-01–MT-11) majburiy va `➖` bo'lmaydi.
- Loyihaga tegishli bo'lmagan tekshiruv `➖` bilan belgilanadi, masalan Telegram'siz saytda X-19 yoki Docker'siz loyihada X-22. Botda X-14 tegishli: Telegram HTML.

## 2. Tekshiruv

- **X-01:** `python3 ~/.claude/hooks/maxfiy-tekshir.py --hammasi`, `.env` ning git'da yoki git tarixida bor-yo'qligi.
- **X-02 va qolganlari:** `xavfsizlik.md` dagi naqshlar bilan `git grep -nIE`. Har bir nomzod qatorini o'qib tasdiqla, test va namuna qiymatlarni chiqarib tashla. "Qachon" sharti bor bandda (X-23, X-25) avval shart tekshiriladi: loyiha tashqi URL'ga so'rov yubormasa yoki kalit saqlamasa, band `➖`.
- **X-05 (auth):** barcha endpoint'lar jadvalini tuz: metod, yo'l, himoya (bor yoki yo'q) va handler `fayl:qator`. Himoyasiz endpoint'larni alohida ro'yxatda "Ochiq bo'lishi kerakmi?" savoli bilan ko'rsat.
- **X-27 (yaqinda qo'shilgan, AI yozgan kod):** davr, commit'lar va qo'shilgan kirish nuqtalari `xavfsizlik.md` dagi tartib bilan. Har biri uchun huquq, egasi va validatsiya alohida baholanadi. Davr argumentda `--davr <sana>` ko'rinishida berilishi mumkin.
- **X-20:** faqat o'rnatilgan audit vositasi ishlatiladi. Yo'q bo'lsa, `⏭️ o'rnatilmagan` deb yoz va o'rnatish buyrug'ini taklif sifatida ko'rsat. O'zing o'rnatma.

## 3. Natija

- `xavfsizlik.md` dagi har bir X band uchun bitta qator yoz: `✅`, 🔴, 🟡, 🟢, `⏭️` (sababi bilan) yoki `➖`.
- Keyin alohida bo'lim `### 🤖 Yaqinda qo'shilgan kirish nuqtalari` (X-27): davr, commit'lar soni (🤖 belgililari alohida) va jadval: kirish nuqtasi, `fayl:qator`, commit, 🤖, huquq, egasi, validatsiya.
- Keyin topilmalar: avval 🔴, keyin 🟡, keyin 🟢.

  ```text
  ### <🔴|🟡|🟢> X-NN · <qisqa sarlavha>
  - Joy: <fayl:qator>
  - Sabab: <1-2 jumla>
  - Yechim: <aniq taklif>
  ```

- Maxfiy qiymat hech qayerga ko'chirilmaydi: faqat `fayl:qator` va `***`.
- Oxirida bitta qator: `Jami: 🔴 N · 🟡 N · 🟢 N`.

## 4. Keyingi qadam

- **🔴 bo'lsa,** "Deploy'dan oldin tuzatish kerak" deb ayt va yo'lini ko'rsat. O'zing tuzatma.
  - bitta xato bo'lsa: `/xato`;
  - bir nechta bo'lsa: `/tahlil`, keyin `/tuzat`.
- **🔴 bo'lmasa,** `/deploy` yoki `/topshir` ni taklif qil.
- **Multi-tenant bo'lsa,** X-26 natijasidan qat'i nazar `/tenant-tekshir` ni taklif qil: u barcha kirish nuqtalari jadvalini tuzadi va A/B testlarini yozadi.

## Misol

```text
/xavfsizlik             # butun loyiha
/xavfsizlik backend/    # faqat backend
```

## Hisobot

1. **Nima o'zgardi:** hech narsa, loyiha faqat o'qildi.
2. **Nimani tekshirish kerak:**
   - himoyasiz endpoint'lar ro'yxatini tasdiqlang;
   - `⏭️` bandlar uchun kerakli vositalarni o'rnatib, tekshiruvni qayta ishga tushiring.
3. **Qanday xavflar bor:** 🔴 va 🟡 topilmalar, tekshirilmagan qismlar.
