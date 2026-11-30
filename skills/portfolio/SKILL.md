---
name: portfolio
description: Tugagan loyihadan shaxsiy portfolio saytingiz uchun case study tayyorlaydi - muammo, yechim, stek, natija va skrinshotlar ro'yxati, o'zbek va rus tillarida. Mijoz nomi va havola faqat ruxsat bilan ishlatiladi, maxfiy ma'lumot (kalit, server, narx) hech qachon, natija raqamlari to'qilmaydi. Ruxsat bilan docs/PORTFOLIO.md ga yozadi va uni .git/info/exclude ga qo'shadi (mijoz repo'siga commit qilinmaydi). Portfolio sayti uchun projects.ts yozuvi va 4 tildagi matnlar namunasini faqat chatda beradi. Qachon: loyiha topshirilgandan keyin.
argument-hint: "[loyiha nomi yoki qisqa izoh]"
disable-model-invocation: true
disallowed-tools: NotebookEdit
allowed-tools: Read(~/.claude/umumiy/**) Read(~/projects/portfolio/**) Bash(git status *) Bash(git log *) Bash(git rev-parse *) Bash(git check-ignore *) Bash(git ls-files *) Bash(python3 ~/.claude/hooks/maxfiy-tekshir.py *)
---

# /portfolio — case study

Argumentlar: $ARGUMENTS

Qoidalar:
- `~/.claude/umumiy/mijoz-xabar.md`: rus tilidagi matn, maxfiylik, mijoz nomi;
- `~/.claude/umumiy/ish-tartibi.md`: 4-bo'lim (hisobot). Branch ochilmaydi va commit qilinmaydi (pastda), shuning uchun uning 1–2-bo'limlari bu skill'ga tegishli emas;
- [portfolio-formati.md](portfolio-formati.md): `docs/PORTFOLIO.md` formati va portfolio sayti namunasi.

**Loyiha kodi va portfolio repo'si o'zgarmaydi.** Yoziladigan fayllar faqat `docs/PORTFOLIO.md` va `.git/info/exclude` dagi ikki qator (izoh va yo'l), ular ham ruxsat bilan. Commit qilinmaydi: loyiha topshirilgan, mijoz repo'siga yangi commit qo'shilmaydi.

## 1. Manbalar

- O'qiladi: `README`, `docs/TZ.md`, `docs/ARXITEKTURA.md`, `docs/PROJECT_MAP.md`, `docs/CHANGELOG.md` va manifestlar (stek uchun).
- Git'dan: birinchi va oxirgi commit sanasi (yil va davomiylik), commit'lar soni.
- Raqamli natijalar qidiriladi: `/tezlik` jadvallari, CHANGELOG'dagi raqamlar.

## 2. Ruxsatlar

Bitta AskUserQuestion oynasida so'raladi:

1. **Mijoz nomi:** "Anonim (soha va shahar)", "Mijoz nomi bilan (mijoz rozi)" yoki "Faqat soha".
2. **Havola** (sayt yoki bot): "Ko'rsatilsin" yoki "Yo'q".
3. **Natija raqamlari:** "Manbadagilar yetadi" yoki "O'zim yozaman" ("Other" orqali).

Mijoz ruxsati bo'lmasa, nom, logo va brend ishlatilmaydi. Ichki va maxfiy ma'lumot (3-bo'lim, "Yozilmaydi") ruxsat bilan ham yozilmaydi.

## 3. Case study

- `portfolio-formati.md`, 1-bo'lim bo'yicha **uz va ru** tillarida tuziladi: muammo, yechim, asosiy imkoniyatlar (4 ta), stek, natija.
- **Natija** faqat manbadagi yoki siz bergan raqamlar bilan yoziladi. Raqam bo'lmasa, sifat natija yoziladi (nima avtomatlashtirildi, kim uchun qulay bo'ldi), raqam to'qilmaydi.
- Yozilmaydi: ish narxi, kalitlar, server ma'lumoti, xavfsizlik tafsilotlari, ichki muammolar.
- **Skrinshotlar ro'yxati:** qaysi ekranlar, nima ko'rinadi, nima yashiriladi (telefon, ism, summa), fayl nomi.

## 4. `docs/PORTFOLIO.md`

- AskUserQuestion bilan so'ra: "`docs/PORTFOLIO.md` ga saqlaymi?" Variantlar: "Ha", "Yo'q, faqat chatda".
- "Ha" bo'lsa, tekshiruvlar **yozishdan oldin**:
  1. `git ls-files docs/PORTFOLIO.md`. Fayl git'da kuzatilayotgan bo'lsa, yozilmaydi va skill to'xtaydi: matn chatda beriladi. Sababi: `git rm --cached` faqat commit bilan kuchga kiradi, bu skill esa commit qilmaydi. Staged o'chirish keyingi istalgan commit'ga (masalan `/yakunla`) tushib qoladi. `rm --cached` siz esa kuzatilayotgan faylga yozilgan matn keyingi commit bilan mijoz repo'siga tushadi. Foydalanuvchiga holat aytiladi, u qanday hal qilishni o'zi tanlaydi.
  2. `git check-ignore -q docs/PORTFOLIO.md`. Fayl e'tiborga olinmayotgan bo'lmasa, `.git/info/exclude` oxiriga ikki qator qo'shiladi. U `.gitignore` kabi ishlaydi, lekin repo'ga tushmaydi va commit talab qilmaydi:

     ```text
     # Portfolio matni: mijozga topshiriladigan repo'ga tushmaydi
     docs/PORTFOLIO.md
     ```

  3. Fayl yoziladi va `python3 ~/.claude/hooks/maxfiy-tekshir.py docs/PORTFOLIO.md` bilan tekshiriladi.
  4. Hech narsa commit qilinmaydi. `git status --short` da `docs/PORTFOLIO.md` ko'rinmasligi tekshiriladi.

## 5. Portfolio sayti namunasi (faqat chatda)

- `~/projects/portfolio` dagi joriy format faqat o'qiladi (`portfolio-formati.md`, 2-bo'lim): `src/data/projects.ts` va `public/locales/*.json`.
- Mavjud `id` lar bilan to'qnashuv tekshiriladi.
- Chatda ko'rsatiladi:
  - `ProjectId` ga yangi `id`;
  - `PROJECTS` ga yangi yozuv;
  - `projects.<id>.*` kalitlari uz, ru, en va tj tillarida;
  - rasm fayllari nomlari, importlari va `ProjectsSection.tsx` dagi `PROJECT_IMAGES` yozuvi;
  - `resumeTranslations.ts` dagi `projects.<id>` (`name`, `text`) to'rt tilda. Ikkalasi `Record<ProjectId, …>`: ularsiz `npm run typecheck` yiqiladi.
- Portfolio repo'siga uni siz o'zingiz qo'shasiz. en va tj tarjimalarini tekshirib chiqish kerakligi eslatiladi.
- Papka topilmasa, umumiy namuna beriladi va bu aytiladi.

## Misol

```text
/portfolio
/portfolio salon uchun yozilish boti
```

## Hisobot

`ish-tartibi.md`, 4-bo'lim. Qo'shimcha:
- qaysi ruxsatlar bilan yozilgani (nom, havola, raqamlar);
- olinishi kerak bo'lgan skrinshotlar ro'yxati;
- Portfolio repo'sida siz qiladigan qadamlar.
