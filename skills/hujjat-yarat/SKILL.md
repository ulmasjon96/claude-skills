---
name: hujjat-yarat
description: PDF va Excel hujjatlar yaratadi - chek (to'lov tasdig'i), faktura, hisobot, shartnoma. Shablon alohida faylda, kirill va o'zbek lotin harflari uchun shrift loyiha ichida, summa so'mda va so'z bilan (uz va ru), sana formati, takrorlanmas raqamlash va berilgan hujjatning o'zgarmasligi. Excel uchun formula injection'dan himoya. Shartnoma matnini to'qimaydi. Qachon: foydalanuvchi yoki admin hujjatni PDF yoki Excel'da yuklab olishi kerak bo'lganda.
argument-hint: "[pdf | excel] [chek | faktura | hisobot | shartnoma] [izoh]"
disable-model-invocation: true
allowed-tools: Read(~/.claude/umumiy/**) Read(~/.claude/skills/admin-panel/**) Bash(git status *) Bash(git diff *) Bash(git log *) Bash(git branch *) Bash(git switch *) Bash(git add *) Bash(git commit *) Bash(git rev-parse *) Bash(git grep *) WebFetch(domain:doc.courtbouillon.org) WebFetch(domain:docs.reportlab.com) WebFetch(domain:openpyxl.readthedocs.io) WebFetch(domain:playwright.dev)
---

# /hujjat-yarat — PDF va Excel hujjatlar

Argumentlar: $ARGUMENTS

Qoidalar `~/.claude/umumiy/` da:
- `ish-tartibi.md`: branch, commit, hisobot;
- `ozbekiston.md`: so'm, sana, kirill va lotin;
- `testlar.md`: pul bilan bog'liq testlar birinchi;
- `xavfsizlik.md` (X-06): hujjatga kirish huquqi;
- `i18n.md`: hujjat matnlari.

Batafsil: [pdf.md](pdf.md), [excel.md](excel.md) va [summa.md](summa.md) (summa so'z bilan). Excel eksport asoslari: `~/.claude/skills/admin-panel/eksport.md`.

## 1. Loyiha va talab

- O'qiladi: `CLAUDE.md`, shablon, `docs/PROJECT_MAP.md`, `docs/TZ.md`. Aniqlanadi:
  - hujjat ma'lumoti qayerdan keladi (buyurtma, to'lov, hisobot so'rovi);
  - kim yuklab oladi (foydalanuvchi, admin, bot orqali);
  - mavjud PDF yoki Excel kutubxonasi bormi.
- Argumentda yo'q narsalar bitta xabarda so'raladi:
  - format va hujjat turi;
  - til (uz, ru yoki ikkalasi);
  - mijozning namunasi (bor bo'lsa, ko'rinish unga moslanadi);
  - rekvizitlar manbasi;
  - shartnoma bo'lsa, uning matni.
- Yuridik chegara foydalanuvchiga aytiladi ([pdf.md](pdf.md), 1-bo'lim): bu PDF fiskal chek emas va rasmiy elektron hisob-faktura emas.

## 2. Rasmiy hujjat va vosita

- Vosita tanlanadi: [pdf.md](pdf.md), 2-bo'lim; Excel uchun `openpyxl` yoki CSV.
- Kutubxona ruxsat bilan qo'shiladi: nomi, nega kerakligi va muqobili aytiladi.
- Tanlangan vositaning hujjati WebFetch bilan o'qiladi: o'rnatish (tizim kutubxonalari, Docker), shrift ulash, sahifa sozlamasi, oqim rejimi.

## 3. Reja

Plan mode'da reja tuziladi. Rejada bo'ladi:
- shablon fayllari;
- kontekst maydonlari;
- servis funksiyasi (hisob-kitob);
- raqamlash va saqlash;
- endpoint yoki bot handler;
- shrift va litsenziyasi;
- testlar ro'yxati.

Tasdiqdan keyin branch: `feat/hujjat-<tur>`.

## 4. Qurish

1. Summa so'z bilan funksiyasi va uning testlari ([summa.md](summa.md)). Loyihada bor bo'lsa, o'shanisi ishlatiladi.
2. Hisob-kitob servisi va testlari.
3. Shablon va shrift ([pdf.md](pdf.md), 3–4-bo'limlar) yoki Excel yozuvchi ([excel.md](excel.md)).
4. Raqamlash va saqlash, kerak bo'lsa migratsiya bilan ([pdf.md](pdf.md), 5-bo'lim).
5. Yuklab olish: endpoint (`Content-Disposition`, fayl nomida sana) yoki bot orqali `BufferedInputFile`. Kirish huquqi tekshiriladi.
6. Testlar: [pdf.md](pdf.md), 6-bo'lim va [excel.md](excel.md), 5-bo'lim. Har qadamdan keyin lint va testlar ishga tushiriladi.

## 5. Sinov

- Shrift sinov hujjati yaratiladi ([pdf.md](pdf.md), 4-bo'lim) va foydalanuvchi uni ochib ko'radi.
- Namuna hujjatlar uz va ru tillarida yaratiladi, katta summa va uzun nom bilan.
- Excel fayli Excel yoki LibreOffice'da ochiladi: summa va sana ustunlarida saralash va yig'indi ishlashi kerak.

## 6. Yakunlash

- **`docs/PROJECT_MAP.md`:** endpoint va hujjat raqami formati kontraktga yoziladi.
- **`Dockerfile`:** tizim kutubxonalari kerak bo'lsa (WeasyPrint), qo'shiladi va `/deploy` ga eslatiladi.
- **`docs/CHANGELOG.md`:** yangi yozuv.
- Commit ruxsat bilan: `feat(hujjat): <tur> PDF/Excel`.

## Misol

```text
/hujjat-yarat pdf faktura uz va ru tillarida
/hujjat-yarat excel hisobot oylik sotuvlar
```

## Hisobot

`ish-tartibi.md`, 4-bo'lim. Qo'shimcha:
- tanlangan vosita va yangi bog'liqliklar;
- shrift va uning litsenziyasi;
- yuridik chegara (fiskal chek, elektron faktura);
- qo'lda tekshiriladigan namuna hujjatlar.
