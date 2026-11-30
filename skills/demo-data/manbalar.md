# Demo ma'lumot manbalari

Ro'yxatlar seed kodiga konstanta sifatida ko'chiriladi. Ular faqat demo uchun: haqiqiy shaxs yoki kompaniyaga ishora qilmaydi. Formatlar `~/.claude/umumiy/ozbekiston.md` dan olinadi.

## 1. Ismlar

| Guruh | Ro'yxat |
| --- | --- |
| uz, erkak | Aziz, Jasur, Sardor, Bekzod, Doniyor, Otabek, Sherzod, Javohir, Ulug'bek, Rustam, Farrux, Akmal, Islom, Behruz, Shohruh |
| uz, ayol | Dilnoza, Madina, Nilufar, Gulnora, Zarina, Shahnoza, Malika, Sevara, Nodira, Mohira, Dildora, Feruza, Kamola, Iroda, Lola |
| uz, familiya (erkak) | Karimov, Rahimov, Tursunov, Abdullayev, Yusupov, Ismoilov, Nazarov, Xolmatov, Ergashev, Qodirov, Sobirov, Mirzayev, Usmonov, Aliyev, Normatov |
| ru, erkak | Александр, Дмитрий, Сергей, Андрей, Михаил, Артём, Иван, Никита |
| ru, ayol | Елена, Ольга, Анна, Наталья, Екатерина, Мария, Ирина, Татьяна |
| ru, familiya (erkak) | Иванов, Смирнов, Кузнецов, Попов, Петров, Соколов; jinsga bog'liq bo'lmaganlari: Ким, Пак |

- **Ayol familiyasi** erkak familiyasiga `-a` qo'shib yasaladi: Karimov → Karimova, Иванов → Иванова. Ким va Пак o'zgarmaydi.
- **Nisbat:** standart 70% uz va 30% ru. Foydalanuvchi boshqa nisbat aytsa, o'sha olinadi.
- **Otasining ismi** faqat modelda bunday maydon bo'lsa to'ldiriladi:
  - uz: `<ism> o'g'li` yoki `<ism> qizi`;
  - ru: `-ович` yoki `-овна`.

## 2. Manzillar

- **Hudud:** `ozbekiston.md`, 4-bo'lim. Hudud kod yoki ID bilan saqlanadi.
- **Shaharlar:** Toshkent, Samarqand, Buxoro, Namangan, Andijon, Farg'ona, Qarshi, Nukus, Urganch, Termiz, Navoiy, Jizzax, Guliston, Chirchiq, Qo'qon, Marg'ilon.
- **Toshkent tumanlari:** Yunusobod, Chilonzor, Mirzo Ulug'bek, Yakkasaroy, Shayxontohur, Olmazor, Mirobod, Sergeli, Uchtepa, Yashnobod.
- **Ko'chalar:** Amir Temur, Navoiy, Bobur, Mustaqillik, Beruniy, Oybek, Afrosiyob, Bunyodkor, Muqimiy, Shota Rustaveli.
- **Format:**
  - uz: `Toshkent sh., Yunusobod tumani, Amir Temur ko'chasi, 15-uy, 42-xonadon`;
  - ru: `г. Ташкент, Юнусабадский район, ул. Амира Темура, д. 15, кв. 42`.
- Uy raqami 1–120, xonadon 1–90. Ko'cha va uy birikmasi tasodifiy, ya'ni haqiqiy manzil emas.
- Koordinata kerak bo'lsa, shahar markazi atrofida kichik tasodifiy siljish beriladi. Markaz koordinatasi `/xarita` dagi geocoder orqali olinadi yoki foydalanuvchi beradi, xotiradan yozilmaydi.

## 3. Aloqa

- **Telefon:** `+998` + 2 xonali kod + 7 raqam, saqlash formati `ozbekiston.md` 1-bo'limdagidek.
  - Demo raqam haqiqiy odamniki bo'lib chiqishi mumkin. Shuning uchun demo yozuvlar belgilanadi (`is_demo` maydoni yoki email domeni). SMS va bildirishnomalar demo yozuvlarga yuborilmaydi: `/sms` test rejimi.
- **Email:** `demo<N>@example.com`. `example.com` hujjatlar va namunalar uchun ajratilgan domen, unga xat yetib bormaydi.
- **Telegram ID:** "haqiqiy bo'lmagan" xavfsiz diapazon yo'q. Bot API `Chat.id` ni signed 64-bit son deb ta'riflaydi, ya'ni manfiy son ham haqiqiy chat bo'lishi mumkin (https://core.telegram.org/bots/api, `User` va `Chat`). Ustun NULL qabul qilsa, `telegram_id = NULL` va `is_demo=True`. NULL qabul qilmasa, musbat ketma-ket qiymat (`1, 2, ...`) va `is_demo=True`: manfiy son `PositiveBigIntegerField` yoki `CHECK (telegram_id > 0)` da seed'ni yiqitadi. Himoya ID'da emas, belgida: bot `is_demo` yozuvlarga xabar yuborishga urinmaydi.

## 4. Narx va miqdor

- Summa butun son, birligi loyihadagidek (`ozbekiston.md`, 2-bo'lim).
- **Narx oralig'i** TZ'dan yoki foydalanuvchidan olinadi. Standart holatda 5 000–2 000 000 so'm, 1 000 ga yaxlitlanadi. Narxlar inflyatsiyaga qarab o'zgaradi, shuning uchun aniq mahsulot narxi xotiradan yozilmaydi.
- **Buyurtmalar:**
  - oxirgi 90 kun ichida (seed'ning `--sana` sanasidan orqaga, joriy vaqtdan emas: `usullar.md`, 1-bo'lim), ish vaqtiga ko'proq to'g'ri keladi;
  - holatlar real taqsimotda, masalan ko'pi `yetkazildi`, ozi `bekor`.
- **Mahsulot va kompaniya nomlari** neytral bo'ladi: "Demo Savdo MChJ", "Namuna mahsulot 12". Haqiqiy brend ishlatilmaydi.

## 5. Hajm

| Hajm | Foydalanuvchilar | Asosiy obyektlar (mahsulot, kurs) | Bog'liq yozuvlar (buyurtma, izoh) |
| --- | --- | --- | --- |
| `kichik` | 10 | 20 | 50 |
| `orta` | 100 | 200 | 1 000 |
| `katta` | 1 000 | 2 000 | 20 000 |

`katta` hajm pagination va `/tezlik` sinovlari uchun ishlatiladi. Yozuvlar bitta-bitta emas, `bulk_create` yoki bir nechta qatorli `INSERT` bilan qo'shiladi.
