# API kontrakti

Mavjud API'ga frontend, bot, mobil ilova yoki boshqa servis tayanadi. Deploy paytida frontend va backend bir vaqtda yangilanmasligi mumkin: brauzer keshi eski JS'ni saqlaydi, foydalanuvchi sahifani yangilamagan bo'ladi. Shuning uchun API o'zgarishi orqaga mos (backward compatible) bo'lishi kerak.

## O'zgarishdan oldin

- **Tegiladigan endpoint'lar ro'yxati:** metod, yo'l, so'rov sxemasi, javob sxemasi, status kodlari va auth. Manba: `docs/PROJECT_MAP.md` ning "API" bo'limi va kod.
- **Har bir endpoint'ni kim chaqiradi:** frontend, bot va boshqa servislar `git grep` bilan qidiriladi (`~/.claude/umumiy/fayllararo.md`, 2-bo'lim).

## Ruxsatsiz mumkin: qo'shuvchi o'zgarishlar

- yangi endpoint;
- javobga yangi maydon;
- so'rovga standart qiymatli yangi **ixtiyoriy** maydon;
- yangi enum qiymati, agar frontend noma'lum qiymatni to'g'ri ko'rsata olsa;
- xato matnini yaxshilash, status kodi o'zgarmasa.

## Faqat ruxsat bilan: buzuvchi o'zgarishlar

| O'zgarish                                            | Xavfsiz yo'l                                                                          |
| ---------------------------------------------------- | ------------------------------------------------------------------------------------- |
| Endpoint yo'li yoki metodini o'zgartirish, o'chirish | Yangi yo'l qo'shiladi, eskisi ishlashda davom etadi va mijozlar o'tgach o'chiriladi   |
| Javobdagi maydonni o'chirish yoki nomini o'zgartirish | Yangi maydon qo'shiladi, eskisi ham qaytadi, keyin alohida o'zgarishda o'chiriladi   |
| Maydon turini o'zgartirish (son → satr, obyekt → ro'yxat) | Yangi nomli maydon qo'shiladi                                                    |
| So'rovga majburiy maydon qo'shish                    | Ixtiyoriy va standart qiymatli maydon yoki yangi versiya (`/api/v2/`)                 |
| Status kodlarini o'zgartirish                        | Frontend'dagi xatolarni qayta ishlash bilan birga, bitta o'zgarishda                  |
| Auth talabini kuchaytirish                           | Barcha mijozlar token yuborishi oldin tekshiriladi                                    |
| Ro'yxatga pagination qo'shish (massiv → obyekt)      | Yangi parametr bilan yoqiladi yoki yangi versiya                                      |

**Ruxsat olingandan keyin:**
- backend va barcha mijozlar (frontend tiplari, `src/api/`, bot) **bitta o'zgarishda** yangilanadi;
- deploy tartibi hisobotda yoziladi, odatda avval backend, keyin frontend;
- `docs/PROJECT_MAP.md` ning "API" va "O'zgarmas kontrakt" bo'limlari yangilanadi.

## Tekshiruv

- Backend testlari endpoint javobidagi maydonlar va ularning turlarini tekshiradi.
- FastAPI'da har bir endpoint'da `response_model` bor. Django'da serializer maydonlari aniq sanab o'tilgan, `fields = "__all__"` emas.
- Frontend tiplari backend sxemasiga mos: `tsc --noEmit` o'tadi va `fayllararo.md` ning 2-bo'limi bo'yicha topilma yo'q.
