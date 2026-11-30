# `docs/TZ.md` va `docs/TZ.ru.md` formati

Ikkala fayl bir xil funksiyalar ro'yxatidan tuziladi. Mijoz versiyasidagi har bir band raqami ishchi versiyadagi `F-` raqam bilan bir xil: `**1.**` = `F-01`. Band markdown raqamli ro'yxat emas, `- **4.** <...>` ko'rinishida yoziladi: raqamli ro'yxatni (`1.`, `2.`, `4.`) CommonMark render qilganda `1. 2. 3.` deb qayta raqamlaydi va mijozning "3-band" i aslida `F-04` bo'lib qoladi. «Что можно сделать позже» ro'yxati ham `**1.**` dan emas, F raqamidan boshlanadi: `**20.**` = `F-20`. `/baho` va `/mijoz-hisobot` shu raqamlardan foydalanadi.

## `docs/TZ.md` (o'zbekcha, ishchi)

```markdown
# Texnik topshiriq: <loyiha nomi>

**Sana:** YYYY-MM-DD · **Manba:** mijoz xabari (<uz | ru>) · **Holat:** qoralama | mijoz tasdiqladi (YYYY-MM-DD)

## 1. Maqsad

- Muammo: <...>
- Kim uchun: <...>
- Muvaffaqiyat mezoni: <...>

## 2. Rollar

| Rol | Kim | Nima qila oladi |
| --- | --- | --- |

## 3. Funksiyalar

### MVP (1-bosqich)

- **F-01** <funksiya>. Manba: «<iqtibos>» | taxmin

### Keyinroq

- **F-20** <funksiya>

## 4. Ekranlar yoki bot oqimi

- <ekran yoki holat> → <keyingisi>. Bot uchun: `/start` → menyu → ...

## 5. Ma'lumotlar

- <obyekt>: <asosiy maydonlar>

## 6. Integratsiyalar

| Xizmat | Nima uchun | Mijozdan nima kerak (shartnoma, kabinet, kalit) |
| --- | --- | --- |

## 7. Texnik talablar

- Platforma va qurilmalar, tillar (uz/ru/en), hosting va domen, kutilayotgan yuklama.
- Taxminiy stek: <shablon>. Yakuniy qaror `docs/QARORLAR.md` da.

## 8. Chegaralar: kirmaydi

- <...>

## 9. Ochiq savollar

| # | Savol | Kimga | Javob |
| --- | --- | --- | --- |

## 10. Xavflar

- <...>
```

## `docs/TZ.ru.md` (mijoz uchun)

Qoidalar: `~/.claude/umumiy/mijoz-xabar.md`. Texnik izohlar, manba belgilari va stek yozilmaydi.

```markdown
# Техническое задание: <название>

**Дата:** YYYY-MM-DD · **Статус:** черновик на согласование

## Цель проекта

<1–3 предложения>

## Кто будет пользоваться

- <роль>: <что может делать>

## Что будет сделано (первый этап)

- **1.** <функция простыми словами> (raqam = TZ.md dagi F raqami, o'chirilgani qayta ishlatilmaydi)

## Что можно сделать позже

- **20.** <...> (raqam = TZ.md dagi F raqami)

## Экраны / сценарий работы бота

- <...>

## Подключаемые сервисы

- <сервис>: <для чего>

## Что не входит в работу

- <...>

## Что нужно от Вас

- <доступы, тексты, логотип, договор с платёжной системой ...>

## Вопросы

1. <...>
```

## Qoidalar

- **Holat:** mijoz tasdiqlamaguncha "qoralama". Tasdiqlangach, sana bilan "mijoz tasdiqladi" deb yangilanadi.
- **O'zgarishlar:** `/tz` qayta ishga tushirilsa ("Yangilash"), mavjud `docs/TZ.md` o'qiladi va yangi ma'lumot unga birlashtiriladi: `F-` raqamlari saqlanadi, olib tashlangan funksiyaning raqami qayta ishlatilmaydi, tasdiqlangan TZ o'zgarsa holat yana "qoralama" bo'ladi.
- **CHANGELOG:** `/tz` `docs/CHANGELOG.md` ga yozmaydi: unda Edit yo'q, Write esa eski yozuvlarni o'chirib yuboradi. Tasdiqdan keyingi o'zgarish uchun CHANGELOG yozuvining matni hisobotda beriladi, uni foydalanuvchi o'zi qo'shadi yoki keyingi vazifada ruxsat bilan qo'shiladi. Narxga ta'sir qilsa, `/baho` qayta ishga tushiriladi.
