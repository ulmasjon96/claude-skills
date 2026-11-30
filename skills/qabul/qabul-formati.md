# Qabul natijasi: `docs/QABUL.md` va mijozga xabar

## 1. `docs/QABUL.md`

- Fayl o'zbek tilida yoziladi. U `/tahlil`, `/davom` va keyingi vazifalar uchun boshlang'ich nuqta bo'ladi.
- Har bir fakt manbasi bilan yoziladi: `fayl:qator` yoki buyruq natijasi.
- Maxfiy qiymat yozilmaydi: faqat o'zgaruvchi nomi yoki `***`.
- Qayta qabulda (masalan, mijoz yangi versiya bersa) yangi bo'lim fayl tepasiga qo'shiladi, eskisi o'zgarmaydi.

```markdown
# Loyiha qabuli: <nom>

## YYYY-MM-DD — <birinchi qabul | yangi versiya>

- Manba: <repo URL yoki arxiv, mijozdan>, commit `<qisqa hash>`, commit'lar soni: <N>, oxirgi commit: YYYY-MM-DD
- Stek: <til, framework, baza> (manbalari: `pyproject.toml`, `package.json` ...)
- Xarita: [PROJECT_MAP.md](PROJECT_MAP.md)

### Lokal ishga tushirish

| # | Qadam | Buyruq | Natija |
| --- | --- | --- | --- |
| 1 | Bog'liqliklar | `npm ci` | ✅ |
| 2 | Testlar | `.venv/bin/pytest` | ❌ 3 ta yiqildi: `tests/test_order.py::test_total` ... |
| 3 | Ishga tushirish | `timeout 60 ... &`, `curl --retry` | ⏭️ `.env` qiymatlari kerak |

- Kerakli `.env` o'zgaruvchilari: `A`, `B` (qiymatlarini mijozdan so'rash kerak: `B`)

### Xavflar

| ID | Daraja | Topilma | Dalil | Taklif |
| --- | --- | --- | --- | --- |
| Q-02 | 🔴 | `.env` git tarixida | `abc1234` | `/git-yordam env`, kalitlarni almashtirish |
| Q-07 | 🟡 | Testlar yo'q | `git ls-files` | `/test-yoz` |

### Ochiq savollar

- <mijozga yoki o'zimizga savol>

### Keyingi qadamlar

1. `/tahlil` (plan mode'da)
2. <boshqa skill'lar>
```

## 2. Mijozga xabar: «состояние проекта»

`~/.claude/umumiy/mijoz-xabar.md` qoidalari bo'yicha yoziladi: rus tilida, "Вы" shaklida, texnik atamalarsiz. Xabarda quyidagilar bo'lmaydi: fayl nomlari, ichki yo'llar, kalitlar, server manzillari va dasturchi tilidagi atamalar (`commit`, `CI`, `dependency`).

Tuzilishi (har bo'lim 1–4 band):

```text
Здравствуйте, <ism>!

Я ознакомился с проектом и проверил, как он запускается. Коротко о состоянии:

Что работает:
- <natija, masalan: «сайт запускается, основные страницы открываются»>

Что требует внимания:
- <xavf oddiy so'z bilan: «в проекте нет автоматических проверок, поэтому изменения сложнее проверять»>
- <🔴 bo'lsa: «некоторые ключи доступа оказались в открытом виде — их нужно заменить, это безопасно и займёт <vaqt>»>

Что нужно от Вас:
- <доступы, ключи для тестовой среды, ответы на вопросы>

Дальше я предлагаю: <keyingi qadam: «провести полную проверку кода и прислать список исправлений»>.
```

- 🔴 xavf yashirilmaydi, lekin vahima ham qilinmaydi. Nima qilinishi va nega muhimligi aytiladi.
- Muddat va narx faqat `/baho` natijasidan yoki foydalanuvchi aytgan qiymatdan olinadi.
- Mijoz ismi bo'lmasa, `Здравствуйте!` bilan boshlanadi. Matnni yuborishdan oldin o'qib, tahrirlash kerakligi foydalanuvchiga eslatiladi.
