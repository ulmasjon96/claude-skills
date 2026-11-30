# Bot talablari andozasi

Foydalanuvchiga shu andozani ko'rsat va uni bitta xabarda to'ldirishni so'ra. Bilmagan bandini "bilmayman" deb qoldirishi mumkin.

```text
1. Bot nima qiladi (1–3 jumla):
2. Foydalanuvchilar va rollar (masalan: mijoz, admin, kuryer):
3. Komandalar va asosiy menyu tugmalari:
4. Asosiy jarayonlar, qadam-baqadam (masalan, buyurtma: mahsulot → soni → manzil → tasdiq):
5. Saqlanadigan ma'lumotlar (masalan: foydalanuvchi, mahsulot, buyurtma va ularning maydonlari):
6. Admin imkoniyatlari (masalan: mahsulot qo'shish, buyurtmalar ro'yxati, xabar tarqatish):
7. Tillar (standart: uz, ru, en):
8. To'lov va tashqi xizmatlar (Click, Payme, Telegram Payments, tashqi API, Google Sheets ...):
9. Bildirishnomalar va rejali vazifalar (masalan: adminga yangi buyurtma xabari, kunlik hisobot):
10. Mini App bo'lsa: sahifalar va ularda nima bo'ladi:
11. Ishga tushirish: polling, webhook yoki multibot (foydalanuvchilar o'z bot tokenini qo'shadi, bitta jarayon hammasiga xizmat qiladi), server (Hetzner, FirstByte), domen:
12. Birinchi navbatda kerak bo'lgan funksiyalar:
13. Bir nechta mijoz (tenant) bo'ladimi, ya'ni ma'lumoti bir-biridan ajratilgan guruhlar (har do'kon o'z ma'lumoti va admini bilan):
```

## Javobni rejaga aylantirish

| Band | Rejadagi element                                                                     |
| ---- | ------------------------------------------------------------------------------------ |
| 2, 6 | Rollar, `ADMIN_IDS` filtri, admin router                                             |
| 3, 4 | Handler'lar, keyboard'lar, FSM holatlari                                             |
| 5    | Modellar va migratsiyalar                                                            |
| 7    | i18n tizimi va til fayllari (`~/.claude/umumiy/i18n.md`)                             |
| 8    | Service'lar va kutubxonalar (har biri ruxsat bilan)                                  |
| 9    | Fon vazifalari yoki rejalashtiruvchi (masalan, APScheduler, ruxsat bilan)            |
| 10   | [mini-app.md](mini-app.md)                                                           |
| 11   | Config'dagi polling yoki webhook rejimi. Multibot bo'lsa: `~/.claude/umumiy/multibot.md`, botlarning kirish rejimi (`owner` yoki `public`), profil `Bot: multibot`. Server fayllari keyinroq `/deploy` bilan |
| 12   | Qurilish tartibi                                                                     |
| 13   | "Ha" bo'lsa: `CLAUDE.md` ga profil qatori `Multi-tenant: ha` (ruxsat bilan, `~/.claude/umumiy/ish-tartibi.md`, 5-bo'lim), tenant modeli, RLS va A/B testlari (`~/.claude/umumiy/multi-tenant.md`) |

- **Noaniq band** bitta AskUserQuestion bilan aniqlanadi. Masalan, "to'lov bo'ladi" deyilgan, lekin qaysi tizim ekani aytilmagan.
- **Talabdan tashqari funksiya** qo'shilmaydi. Foydali deb hisoblagan g'oyani rejada "taklif" deb alohida yoz.
