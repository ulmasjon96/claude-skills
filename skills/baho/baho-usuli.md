# Baho usuli

Bu yerdagi raqamlar boshlang'ich mo'ljal. Foydalanuvchi ularni o'z tajribasiga qarab tuzatadi. Avvalgi loyihalardagi haqiqiy soat ma'lum bo'lsa (`docs/BAHO.md`, `git log` sanalari), u mo'ljaldan ustun turadi.

## 1. Bosqichlar

| # | Bosqich | Nima kiradi |
| --- | --- | --- |
| 0 | Tayyorgarlik | TZ'ni aniqlashtirish, skelet (`/yangi-loyiha`), muhit, repo |
| 1 | Asos | Modellar va migratsiyalar, auth, rollar, umumiy tuzilma |
| 2 | Funksiyalar | `F-` funksiyalar, mantiqiy guruhlarga bo'lingan |
| 3 | Integratsiyalar | Har bir tashqi xizmat alohida qator: to'lov, AI, SMS, xarita |
| 4 | Admin va hisobotlar | Admin panel yoki bot admin buyruqlari, statistika, eksport |
| 5 | Matnlar va tillar | uz/ru/en, mijoz bergan matnlarni joylash |
| 6 | Test va tuzatish | Avtomatik testlar, qo'lda sinov, mijoz izohlari bo'yicha tuzatish |
| 7 | Deploy va topshirish | `/xavfsizlik`, `/deploy`, `/topshir`, hujjatlar |

Kerak bo'lmagan bosqich olib tashlanadi. Bitta qator 16 soatdan oshsa, u kichikroq qatorlarga bo'linadi.

## 2. Soat oralig'i

- Har qatorda min va max soat bo'ladi. Asos qisqa yoziladi: "o'xshash ish bor", "yangi integratsiya", "hujjat yo'q".
- **Qo'shimcha vaqt** (alohida qator bo'lmasa):
  - aloqa va tuzatish raundlari: +10–15%;
  - test: +15–20%.
- Mijozning ishi soatga kirmaydi, lekin muddatga kiradi: kontent berish, shartnoma, kabinetlar.

## 3. Risklar

Har bir risk uchun: tavsif, ehtimol (past, o'rta, yuqori), ta'sir (soat) va kamaytirish yo'li.

Max soatga qo'shiladigan koeffitsient:

| Holat | Qo'shimcha |
| --- | --- |
| TZ tasdiqlangan, ochiq savol yo'q | 0–10% |
| 1–3 ta ochiq savol yoki bitta yangi integratsiya | 15–25% |
| Ko'p noaniqlik, tashqi API hujjati yo'q yoki mijoz kontenti yo'q | 30–50% |

## 4. Muddat

- Ish kunlari: `soat / kunlik ish soati`, yuqoriga yaxlitlanadi. Min va max alohida hisoblanadi.
- Kalendar kunlar: `ish kunlari × 7 / 5` va kutish buferi (mijoz javobi, provayder shartnomasi), odatda 2–5 kun.
- Mijozga kalendar muddat oralig'i aytiladi.

## 5. Narx

- `min soat × stavka` dan `max soat × stavka` gacha.
- Yaxlitlash: so'mda 50 000 gacha, rublda 500 gacha, USD'da 10 gacha.
- Shoshilinch ish (kunlik soat odatdagidan ko'p yoki boshqa ishlar to'xtatiladi): ×1.3–1.5. Bu faqat foydalanuvchi tasdiqlasa qo'llanadi.

## 6. Kwork taklifi andozasi

Qoidalar: `~/.claude/umumiy/mijoz-xabar.md`. Hajmi 600–1200 belgi. Soat va stavka yozilmaydi.

```text
Здравствуйте!

Ознакомился с задачей. Предлагаю выполнить работу поэтапно:
1. <этап простыми словами> — <срок>
2. <...>

Срок: от <мин> до <макс> календарных дней.
Стоимость: от <мин> до <макс> <валюта>. Точнее назову после ответов на вопросы ниже.

Что входит: <кратко>.
Что не входит: <кратко>.

Вопросы:
1. <...>

Готов начать <когда>.
```

## 7. `docs/BAHO.md` formati

Fayl o'zbekcha, `.gitignore` da turadi. Yangi baho fayl tepasiga qo'shiladi, eskisi o'chirilmaydi. `/mijoz-hisobot` eng yangi baho bo'limidagi bosqichlar jadvalidan foydalanadi.

```markdown
# Ichki baho: <loyiha nomi>

## YYYY-MM-DD — <qisqa izoh: birinchi baho | TZ o'zgardi>

- Manba: `docs/TZ.md` (<holati>), stavka: <stavka> <valyuta>/soat, kunlik ish: <N> soat
- Holat: yuborildi | qabul qilindi | rad etildi

| # | Bosqich | F-raqamlar | Soat (min–max) | Asos |
| --- | --- | --- | --- | --- |

| Risk | Ehtimol | Ta'sir (soat) | Kamaytirish |
| --- | --- | --- | --- |

- Jami: <min>–<max> soat (koeffitsient <N>% bilan)
- Muddat: <min>–<max> ish kuni, kalendar bo'yicha <min>–<max> kun
- Narx: <min>–<max> <valyuta>

### Kwork taklifi

<yuborilgan matn>
```
