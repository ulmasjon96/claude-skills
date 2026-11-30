# Sayt talablari andozasi

Foydalanuvchiga shu andozani ko'rsat va uni bitta xabarda to'ldirishni so'ra. Bilmagan bandini "bilmayman" deb qoldirishi mumkin.

```text
1. Sayt nima uchun (1–3 jumla) va kim foydalanadi:
2. Sahifalar va ularda nima bo'ladi:
3. Foydalanuvchilar, ro'yxatdan o'tish va rollar (kerak bo'lmasa "yo'q"):
4. Saqlanadigan ma'lumotlar (masalan: kurs, dars, buyurtma va ularning maydonlari):
5. Formalar va ular qayerga boradi (email, Telegram, baza):
6. Tillar (standart: uz, ru, en):
7. Dizayn: ranglar, shriftlar, logotip, namuna saytlar:
8. SEO: asosiy kalit so'zlar, domen, Google Search Console kerakmi:
9. To'lov va tashqi xizmatlar (Click, Payme, xarita, tashqi API ...):
10. Admin panel kerakmi va unda nima qilinadi:
11. Server va domen (Hetzner, FirstByte, GitHub Pages):
12. Birinchi navbatda kerak bo'lgan sahifalar yoki funksiyalar:
13. Bir nechta mijoz (tenant) bo'ladimi, ya'ni ma'lumoti bir-biridan ajratilgan guruhlar (har kompaniya o'z hisobi, xodimlari va ma'lumoti bilan, SaaS):
```

## Javobni rejaga aylantirish

| Band  | Rejadagi element                                                                         |
| ----- | ---------------------------------------------------------------------------------------- |
| 2, 12 | Sahifalar ro'yxati va qurilish tartibi                                                   |
| 3, 10 | Auth usuli, rollar, permission'lar, admin sahifalari (Django'da Django admin ham variant) |
| 4     | Modellar va migratsiyalar                                                                |
| 5     | Forma endpoint'i, server tomonidagi validatsiya, spamdan himoya (honeypot va rate limit) |
| 6     | i18n: `~/.claude/umumiy/i18n.md`                                                         |
| 7     | Tailwind mavzusi: ranglar va shriftlar `tailwind` sozlamasida yoki CSS o'zgaruvchilarida |
| 8     | Har sahifa uchun `title` va `description`, `sitemap.xml`, `robots.txt`, OG rasm          |
| 9     | Service'lar va kutubxonalar (har biri ruxsat bilan)                                      |
| 11    | Keyinroq `/deploy` bilan                                                                 |
| 13    | "Ha" bo'lsa: `CLAUDE.md` ga profil qatori `Multi-tenant: ha` (ruxsat bilan, `~/.claude/umumiy/ish-tartibi.md`, 5-bo'lim), tenant modeli, RLS va A/B testlari (`~/.claude/umumiy/multi-tenant.md`) |

- **Noaniq band** bitta AskUserQuestion bilan aniqlanadi.
- **`django-api` da** 2-band "endpoint'lar va ularni kim ishlatadi (mobil ilova, boshqa frontend)" deb so'raladi, 7- va 8-bandlar o'tkazib yuboriladi.
- **Talabdan tashqari funksiya** qo'shilmaydi. Foydali deb hisoblagan g'oyani rejada "taklif" deb alohida yoz.
