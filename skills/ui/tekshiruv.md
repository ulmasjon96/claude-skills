# UI sayqali: tekshiruvlar

Asos: `~/.claude/umumiy/frontend.md` (1, 2, 5, 6, 7-bo'limlar). Bu fayl ularni tayyor sahifaga qo'llash tartibini beradi.

Rasmiy manbalar: Tailwind (https://tailwindcss.com/docs), WCAG kontrast (https://www.w3.org/TR/WCAG22/#contrast-minimum), MDN (https://developer.mozilla.org/), Playwright (https://playwright.dev/).

## 1. Dizayn tizimini aniqlash

Loyihada allaqachon bor tizim topiladi. Yangisi o'ylab topilmaydi.

| Manba | Nima olinadi |
| --- | --- |
| `tailwind.config.*` yoki CSS'dagi Tailwind theme bloki (sintaksis o'rnatilgan versiya hujjatidan) | ranglar, shriftlar, o'lchamlar, bo'shliqlar, radius, soyalar |
| `:root { --... }` CSS o'zgaruvchilari, SCSS o'zgaruvchilari | xuddi shunday |
| UI komponentlar papkasi (`components/ui/`, `Button.tsx`) | tugma, input, karta, modal variantlari |
| Eng ko'p ishlatiladigan klasslar (buyruq jadval ostida) | amaldagi shkala |

```bash
git grep -ohE 'text-(xs|sm|base|lg|xl)' -- src | sort | uniq -c | sort -rn
```

Natija tokenlar jadvali bo'ladi. Keyingi barcha tuzatishlar faqat shu tokenlar bilan qilinadi.

## 2. Bir xillikdan chetga chiqishlar

Qamrovdagi fayllarda `git grep -nE` bilan qidiriladi. Token fayllari qidiruvga kirmaydi.

| Nima | Naqsh | Tuzatish |
| --- | --- | --- |
| Qattiq rang | `#[0-9a-fA-F]{3,8}\b`, `rgb\(`, `hsl\(` | Eng yaqin token. Token yo'q bo'lsa, qo'shish taklif qilinadi |
| Tailwind ixtiyoriy qiymati | `-\[[^]]+\]`, masalan `text-[13px]`, `mt-[7px]`, `bg-[#...]` | Shkaladagi qiymat |
| Inline stil | `style=\{\{`, `style="` | Klass yoki token |
| Px'dagi shrift o'lchami | `font-size:\s*[0-9]+px` | Shkala, `rem` |
| Bir xil elementning turli ko'rinishi | sahifalardagi tugma va inputlar klasslarini solishtirish | Mavjud umumiy komponent |
| Tasodifiy `z-index` | `z-\[`, `z-index:` | Loyihadagi qatlamlar shkalasi |

## 3. Ekran o'lchamlari: 360 va 1440px

**360px:**
- gorizontal scroll yo'q: qattiq kenglik (`w-[...px]`, `min-width`), keng jadvallar `overflow-x-auto` ichida;
- bosiladigan elementlar kamida 44×44px;
- input matni 16px dan kichik emas, aks holda mobil brauzer sahifani kattalashtiradi;
- uzun so'zlar va raqamlar (summa, telefon) qatorni buzmaydi;
- menyu va modal ekranga sig'adi.

**1440px:**
- kontent konteyner bilan cheklangan (`max-w-*`);
- matn qatori juda uzun emas;
- grid ustunlari va bo'shliqlar mutanosib.

**Qanday ko'riladi:**
- Loyihada Playwright o'rnatilgan bo'lsa, ikkala o'lchamda skrinshot olinadi. Dev server foydalanuvchi ruxsati bilan ishga tushiriladi. Skrinshot fayllari scratchpad'ga yoziladi:
  - Node: loyiha ildizidan CLI, masalan `node_modules/.bin/playwright screenshot --viewport-size "360, 740" <url> <scratchpad>/360.png`. Flag'lar `playwright screenshot --help` dan tekshiriladi. Scratchpad'dagi `import "playwright"` li skript ishlamaydi: Node modulni skript papkasidan qidiradi va loyiha `node_modules` ini ko'rmaydi;
  - Python paketi: scratchpad'dagi skript loyiha venv'i bilan ishga tushiriladi (`.venv/bin/python <skript>`).
- Playwright bo'lmasa, uni o'rnatish taklif qilinmaydi. Foydalanuvchiga DevTools qadamlari beriladi:
  1. `Ctrl+Shift+M` → Responsive;
  2. 360×740 va 1440×900 o'lchamlari;
  3. har o'lchamda tekshiriladigan ro'yxat.

## 4. Holatlar

Ma'lumot yuklaydigan har komponentda (`frontend.md`, 2-bo'lim, FE-06…FE-08):
- **loading:** skeleton yakuniy joylashuvga o'xshaydi, sahifa sakramaydi;
- **empty:** tushunarli matn va keyingi amal (masalan, "Birinchi mahsulotni qo'shing");
- **error:** oddiy tildagi xabar va "Qayta urinish" tugmasi;
- **forma:** yuborilayotganda tugma bloklanadi, server xatosi maydon yonida chiqadi.

Holatni ko'rish uchun API sekinlashtiriladi yoki xato qaytaradi: DevTools → Network → throttling yoki so'rovni bloklash. Matnlar i18n orqali, uz/ru/en tillarida (`i18n.md`).

## 5. A11y

- `frontend.md`, 5-bo'lim: `label`, `alt`, `:focus-visible`, klaviatura bilan boshqarish, amal uchun `button`.
- **Ikonka tugmalarida** `aria-label` bo'ladi.
- **Sarlavhalar** ketma-ket (`h1` → `h2`) va `<html lang>` to'g'ri.
- **Kontrast** tokenlar juftligi (matn va fon) bo'yicha WCAG formulasi bilan hisoblanadi: oddiy matn uchun kamida 4.5:1. Hisob scratchpad'dagi kichik Python skript bilan qilinadi, natija jadvalda beriladi.
- **Animatsiya** `prefers-reduced-motion` da o'chadi yoki kamayadi.

## 6. O'zgartirish chegarasi

- **O'zgaradi:** klasslar, CSS, markup va a11y atributlari, mavjud komponentdan foydalanish.
- **O'zgarmaydi:** biznes mantiq, mavjud state va API chaqiruvlari, marshrutlar, mavjud matn kalitlari.
- **Holatlar uchun (4-bo'lim) ruxsat:** komponentda bor `isLoading`, `error`, `refetch` kabi qiymatlardan foydalanish, forma yuborilayotganini bildiruvchi state va yangi matn kalitlari qo'shish (barcha tillarda).
- **Yangi UI kutubxona** (komponentlar, ikonkalar, animatsiya) qo'shilmaydi. Juda zarur bo'lsa, ruxsat so'raladi: nomi, nega kerakligi va muqobili aytiladi.
- **Yangi token** (rang, o'lcham) faqat ruxsat bilan qo'shiladi va config'ga yoziladi, komponent ichiga emas.
