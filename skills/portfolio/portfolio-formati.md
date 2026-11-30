# Portfolio: `docs/PORTFOLIO.md` va portfolio sayti namunasi

## 1. `docs/PORTFOLIO.md`

Fayl `.git/info/exclude` da turadi (commit'siz) va mijozga topshiriladigan repo'ga tushmaydi.

```markdown
# Portfolio: <loyiha nomi yoki anonim nom>

**Ruxsat:** mijoz nomi <ko'rsatiladi | yashiriladi>, havola <bor | yo'q>, natija raqamlari <manbadan | foydalanuvchidan | yo'q>
**Yil:** YYYY · **Muddat:** <N hafta> · **Turi:** <Telegram bot · Mini App · admin panel · sayt>

## O'zbekcha

### Muammo
<mijoz qanday muammo bilan kelgan, 2–3 jumla>

### Yechim
<nima qilindi, 2–4 jumla>

### Asosiy imkoniyatlar
1. <...>
2. <...>
3. <...>
4. <...>

### Stek
<Python, aiogram, PostgreSQL, React ...>

### Natija
<manbadagi yoki foydalanuvchi bergan raqam yoki sifat natija>

## Русский

### Задача
### Решение
### Основные возможности
### Технологии
### Результат

## Skrinshotlar

| # | Ekran | Nima ko'rinadi | Yashiriladi | Fayl |
| --- | --- | --- | --- | --- |
| 1 | <ekran> | <...> | telefonlar, ismlar | `<id>-1.webp` |
| 2 | <ekran> | <...> | summalar | `<id>-2.webp` |
```

**Qoidalar:**
- Matn mijoz natijasi haqida, texnologiya haqida emas: stek faqat "Stek" bo'limida.
- Ruscha qism `~/.claude/umumiy/mijoz-xabar.md` qoidalari bo'yicha yoziladi. O'zbekcha qism unga mazmunan mos keladi.
- Skrinshotda haqiqiy shaxsiy ma'lumot bo'lsa, u xiralashtiriladi yoki test ma'lumot bilan almashtiriladi.

## 2. Portfolio sayti namunasi

Format ishlash paytida `~/projects/portfolio` dagi haqiqiy fayllardan tekshiriladi. Quyidagi tuzilma namuna: uni o'z saytingiz tuzilmasiga moslang. Quyida uni qayerdan topish ko'rsatilgan:

| Nima | Qayerda |
| --- | --- |
| Loyihalar ro'yxati, `ProjectId`, `Project` (`id`, `year`, `stack`, `links`) | `src/data/projects.ts` |
| Havola turlari (`labelKey`, `kind`) | `src/data/projects.ts` dagi `ProjectLink` izohi |
| Matnlar: `projects.<id>.title`, `.type`, `.description`, `.f1`…`.f4`, `.shot1`, `.shot2` | `public/locales/{uz,ru,en,tj}.json` (tekis kalitlar) |
| Rasmlar va ularni ulash: importlar va `PROJECT_IMAGES: Record<ProjectId, …>` (yangi `id` uchun majburiy) | `src/assets/projects/<id>-1.webp`, `<id>-2.webp`, `src/components/sections/ProjectsSection.tsx` |
| Rezyume matni: `projects: Record<ProjectId, { name, text }>` uz, ru, en, tj bo'limlarining har birida (yangi `id` uchun majburiy) | `src/components/resume/resumeTranslations.ts` |

Chatda ko'rsatiladigan namuna:

```ts
// src/data/projects.ts
export type ProjectId = /* mavjudlari */ | '<id>';

{
  id: '<id>',
  year: <YYYY>,
  stack: ['<...>'],
  links: [/* ruxsat bo'lsa: { href: '<url>', labelKey: 'projects.<visitSite | openBot | liveDemo>', kind: '<live | telegram>' } */],
},
```

```json
"projects.<id>.title": "<...>",
"projects.<id>.type": "<...>",
"projects.<id>.description": "<...>",
"projects.<id>.f1": "<...>",
"projects.<id>.f2": "<...>",
"projects.<id>.f3": "<...>",
"projects.<id>.f4": "<...>",
"projects.<id>.shot1": "<...>",
"projects.<id>.shot2": "<...>"
```

- JSON bloki har til uchun alohida beriladi: uz, ru, en, tj.
- `ProjectId` ga yangi `id` qo'shilsa, `Record<ProjectId, …>` bo'lgan ikki joy ham to'ldiriladi, aks holda `npm run typecheck` yiqiladi:

```ts
// src/components/sections/ProjectsSection.tsx: rasm importlari (<id>1, <id>1Small ...) va
const PROJECT_IMAGES = {
  '<id>': [
    { src: <id>1, small: <id>1Small, width: 1600, device: '<desktop | phone>' },
    { src: <id>2, small: <id>2Small, width: 1600, device: '<desktop | phone>' },
  ],
};

// src/components/resume/resumeTranslations.ts: uz, ru, en, tj bo'limlarining har birida
projects: {
  '<id>': { name: '<NOM>', text: '<bir jumla, shu tilda>' },
},
```
- `id` qisqa, lotin harflarida, mavjudlaridan farqli bo'ladi.
- Havola faqat ruxsat bo'lsa qo'shiladi. Aks holda `links: []`.
