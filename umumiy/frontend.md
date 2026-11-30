# Frontend sifat mezoni

> 7-bo'limdagi tekshiruvlar g'oyasi: ship-gate skill'ining `references/checks.md` fayli, FE va CODE bo'limlari (`claude-skills` repo'si, MIT, © Rajaraman Arumugam).

## 1. Mobile-first

- CSS avval 360px uchun yoziladi, kattaroq ekranlar `min-width` media query'lar bilan qo'shiladi. Tailwind'da prefikssiz klass mobil uchun, `md:` va `lg:` kattaroq ekranlar uchun.
- Tekshirish o'lchamlari: 360, 768 va 1440px.
- Gorizontal scroll bo'lmasligi kerak. Bosiladigan elementlar kamida 44×44px.

## 2. Holatlar

- **Ma'lumot yuklaydigan komponent** uchta holatni ko'rsatadi:
  - loading: skeleton yoki spinner;
  - error: tushunarli xabar va "Qayta urinish" tugmasi;
  - empty: bo'sh ro'yxat uchun matn.
- **Forma:**
  - yuborilayotganda tugma bloklanadi;
  - server xatolari tegishli maydon yonida chiqadi;
  - muvaffaqiyatdan keyin aniq xabar ko'rsatiladi.
- **React:** error boundary ildiz va sahifa darajasida bo'ladi, shunda bitta komponent xatosi butun ilovani yiqitmaydi.

## 3. i18n

[i18n.md](i18n.md) bo'yicha: foydalanuvchiga chiqadigan har bir matn kalit orqali, uz/ru/en.

## 4. SEO

- Har bir sahifada `<html lang>`, sahifaga xos `<title>` va `meta description`, OG teglari (`og:title`, `og:description`, `og:image`) va canonical havola bo'ladi.
- Loyihada `robots.txt`, `sitemap.xml`, favicon va 404 sahifasi bo'ladi.
- HTML semantik bo'ladi, har sahifada bitta `h1`.
- **SPA cheklovi:** Vite ilovada kontent JavaScript bilan chiziladi. SEO muhim bo'lgan sahifalar uchun ikki yo'l bor:
  - statik HTML (`sayt` turi);
  - prerender yoki SSR, kutubxona ruxsat bilan qo'shiladi.

## 5. Accessibility

- Forma maydonlarida `label` bor, rasmlarda `alt` bor.
- `:focus-visible` ko'rinadi, matn kontrasti kamida 4.5:1.
- Hamma narsani klaviatura bilan ishlatish mumkin. Amal uchun `div onClick` emas, `button` ishlatiladi.

## 6. Rasmlar va unumdorlik

- Rasmlar webp yoki avif formatida, `width` va `height` bilan. Birinchi ekrandan pastdagilarga `loading="lazy"`.
- Shriftlarda `font-display: swap`.
- `npm run build` natijasidagi bundle hajmi ko'rib chiqiladi. Katta kutubxonalar faqat ruxsat bilan qo'shiladi.

## 7. Tekshiruvlar

| ID    | Tekshiruv                                                     | Qanday aniqlanadi                                                    | Daraja |
| ----- | ------------------------------------------------------------- | -------------------------------------------------------------------- | ------ |
| FE-01 | `title`, `meta description` va OG teglari                     | `index.html`, layout yoki head komponenti                            | 🟢     |
| FE-02 | Favicon                                                        | `public/` yoki `index.html` da `rel="icon"`                          | 🟢     |
| FE-03 | 404 sahifasi                                                   | router'da `*` marshruti, `404.html` yoki `not-found` komponenti      | 🟢     |
| FE-04 | Rasmlarda `alt`                                                | `<img` teglari `alt` siz                                             | 🟡     |
| FE-05 | `robots.txt` va `sitemap.xml`                                  | `public/` da                                                         | 🟢     |
| FE-06 | Loading, error va empty holatlari                              | ma'lumot yuklaydigan komponentlar (`useQuery`, `fetch`, `useEffect`) | 🟡     |
| FE-07 | Error boundary                                                 | `ErrorBoundary` komponenti yoki `react-error-boundary`               | 🟡     |
| FE-08 | Formalarda xato xabarlari                                      | forma komponentlari                                                  | 🟡     |
| FE-09 | TypeScript `strict`                                            | `tsconfig.json`                                                      | 🟢     |
| FE-10 | Mobil ko'rinish (360px)                                        | qo'lda tekshiriladi                                                  | 🟡     |
| FE-11 | Klaviatura bilan ishlash                                       | qo'lda tekshiriladi                                                  | 🟡     |
