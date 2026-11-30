# Mijoz hisoboti: moslik jadvali va andoza

## 1. Moslik jadvali (foydalanuvchiga, o'zbekcha)

Hisobot matnidan oldin ko'rsatiladi. Foydalanuvchi uni tekshiradi:

```text
| Ish (commit yoki CHANGELOG)               | Bosqich / F   | Mijozga                                   |
| ----------------------------------------- | ------------- | ----------------------------------------- |
| feat(order): savatga chegirma (a1b2c3d)   | 2 / F-04      | Корзина: добавлены скидки по промокоду    |
| fix(bot): telefon yuborilmasa xato        | 2 / F-02      | Исправлена ошибка при оформлении заказа   |
| refactor, test, chore (5 ta commit)       | —             | Внутренние улучшения и проверки           |

Bosqichlar holati:
| Bosqich                 | Holat        |
| ----------------------- | ------------ |
| 1. Asos                 | bajarildi    |
| 2. Funksiyalar          | jarayonda    |
| 3. To'lov (Payme)       | boshlanmagan |
```

## 2. Hisobot andozasi (rus tilida)

Qoidalar: `~/.claude/umumiy/mijoz-xabar.md`. Hajmi 600–1500 belgi. Bo'sh bo'lim olib tashlanadi.

```text
Здравствуйте, <имя>!

Отчёт о работе за <период>.

Сделано:
- <результат простыми словами>
- <...>

В работе:
- <...>

Осталось по плану:
- <этап или функция>

Нужно от Вас:
- <доступ, тексты, ответ на вопрос>

Вопросы:
1. <...>
```

Davrda hodisa bo'lgan bo'lsa, qisqa qator qo'shiladi:

```text
<дата> был кратковременный перебой в работе <бота / сайта> (<N> минут), причина устранена.
```

## 3. Qoidalar

- **Bandlar:** har bir band mijoz ko'radigan natija bo'ladi, jarayon emas. "Сделана форма заказа" yoziladi, "написан endpoint" yozilmaydi.
- **Takror:** bitta funksiyaga oid bir nechta commit bitta bandga birlashtiriladi.
- **Kamchiliklar:** ma'lum muammo va kechikish yashirilmaydi, oddiy so'zlar bilan aytiladi.
- **Raqamlar:** foiz va muddat faqat manbadan olinadi.
