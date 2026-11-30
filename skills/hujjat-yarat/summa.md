# Summa so'z bilan: uz va ru

Funksiya bitta modulda yoziladi, masalan `utils/summa.py`, va hamma hujjatlarda ishlatiladi. Kutubxona (masalan, `num2words`) faqat ruxsat bilan qo'shiladi. Uning o'zbek tilini qo'llashi hujjatdan tekshiriladi.

## 1. Kirish va chiqish

- **Kirish:** butun so'm (`int`, manfiy emas), kerak bo'lsa tiyin ham (`0–99`). `float` qabul qilinmaydi.
- **Chegara:** 10¹² dan kichik. Undan katta yoki manfiy son kelsa, `ValueError`.
- **Chiqish:** birinchi harf katta. Tiyin raqam bilan yoziladi: `Bir million ikki yuz ellik ming so'm 00 tiyin`.
- **Algoritm:** son o'ng tomondan 3 xonali guruhlarga bo'linadi (birlik, ming, million, milliard). Nol guruh tashlab ketiladi, har guruh so'zlari va unvoni qo'shiladi.

## 2. O'zbekcha (lotin)

| | |
| --- | --- |
| 0–9 | nol, bir, ikki, uch, to'rt, besh, olti, yetti, sakkiz, to'qqiz |
| 10–90 | o'n, yigirma, o'ttiz, qirq, ellik, oltmish, yetmish, sakson, to'qson |
| 100 | yuz, oldida raqam bilan: `bir yuz`, `ikki yuz` |
| Unvonlar | ming, million, milliard |

- Unvon va valyuta turlanmaydi: `ikki ming so'm`, `besh million so'm`.
- `1 000` → `bir ming`, `125` → `bir yuz yigirma besh`. Hujjatda `bir` yozilishi shart bo'lmasa (`yuz yigirma besh`), mijozning namunasiga qaraladi.
- Apostrof loyihadagi belgi bilan yoziladi (`ozbekiston.md`, 5-bo'lim): `to'rt` yoki `toʻrt`.

## 3. Ruscha

| | |
| --- | --- |
| 0–19 | ноль, один/одна, два/две, три, четыре, пять, шесть, семь, восемь, девять, десять, одиннадцать, двенадцать, тринадцать, четырнадцать, пятнадцать, шестнадцать, семнадцать, восемнадцать, девятнадцать |
| 20–90 | двадцать, тридцать, сорок, пятьдесят, шестьдесят, семьдесят, восемьдесят, девяносто |
| 100–900 | сто, двести, триста, четыреста, пятьсот, шестьсот, семьсот, восемьсот, девятьсот |

- **Rod.** `тысяча` ayol jinsida: `одна тысяча`, `две тысячи`. `миллион`, `миллиард` va `сум` erkak jinsida: `один`, `два` (`два миллиарда`).
- **Kelishik** guruhning oxirgi ikki xonasiga qarab tanlanadi:

| Shart | Shakl | тысяча | миллион | миллиард | сум | тийин |
| --- | --- | --- | --- | --- | --- | --- |
| `n % 100` 11–14 | ko'p | тысяч | миллионов | миллиардов | сумов | тийинов |
| `n % 10 == 1` | bitta | тысяча | миллион | миллиард | сум | тийин |
| `n % 10` 2–4 | bir necha | тысячи | миллиона | миллиарда | сума | тийина |
| boshqa | ko'p | тысяч | миллионов | миллиардов | сумов | тийинов |

- Ba'zi buxgalteriya hujjatlarida `сум` turlanmaydi (`5 000 сум`). Qaysi shakl kerakligi mijoz namunasidan olinadi. Ikkala variant sozlama bilan tanlanadi.

## 4. Testlar

Jadval ko'rinishidagi (parametrlangan) test. Har qator uchun uz va ru natijasi yoziladi:

| Son | uz | ru |
| --- | --- | --- |
| 0 | Nol so'm | Ноль сумов |
| 1 | Bir so'm | Один сум |
| 2 | Ikki so'm | Два сума |
| 11 | O'n bir so'm | Одиннадцать сумов |
| 21 | Yigirma bir so'm | Двадцать один сум |
| 1 000 | Bir ming so'm | Одна тысяча сумов |
| 2 000 | Ikki ming so'm | Две тысячи сумов |
| 11 000 | O'n bir ming so'm | Одиннадцать тысяч сумов |
| 1 250 000 | Bir million ikki yuz ellik ming so'm | Один миллион двести пятьдесят тысяч сумов |
| 2 000 000 000 | Ikki milliard so'm | Два миллиарда сумов |

Bundan tashqari quyidagilar ham tekshiriladi:
- 101, 111, 1 001, 21 000 va 999 999 999 999;
- manfiy son va 10¹² da `ValueError`;
- tiyin bilan variant.
