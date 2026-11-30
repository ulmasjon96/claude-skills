# Refaktor: qadamlar, taqiqlar va metrikalar

## 1. Xavfsiz qadamlar katalogi

| Qadam | Qachon | Ehtiyot bo'ling |
| --- | --- | --- |
| Funksiyani ajratish | Uzun funksiya, bir nechta vazifa | Yangi funksiya xususiy (`_` bilan) bo'ladi, agar tashqarida kerak bo'lmasa |
| Takrorni bitta joyga yig'ish | Bir xil mantiq 2+ joyda | Bloklar haqiqatan bir xil ishlashi kerak, faqat o'xshash ko'rinishi yetmaydi |
| Nomni o'zgartirish | Nom vazifani aytmaydi | Barcha murojaatlar `git grep` bilan topiladi: string ichidagilar, shablonlar va dinamik chaqiruvlar (`getattr`) ham |
| Shartni soddalashtirish | Chuqur `if` ichma-ichligi | Erta qaytish (guard clause); mantiq jadvali o'zgarmasligi kerak |
| Sehrli qiymatni konstantaga | Bir xil raqam yoki satr bir necha joyda | Qiymat aynan bir xil ma'noda ishlatilishi kerak |
| Dependency'ni parametrga chiqarish | Kodni testlab bo'lmaydi (vaqt, client, sessiya ichkarida yaratiladi) | Standart qiymat eski xulqni saqlaydi |
| Modulni ko'chirish | Fayl juda katta yoki noto'g'ri joyda | Tashqarida import qilinsa, eski yo'lda qayta eksport qoldiriladi |
| O'lik kodni o'chirish | Funksiya hech qayerda ishlatilmaydi | `git grep` bilan isbotlanadi. URL, shablon, signal, `getattr` va boshqa dinamik chaqiruvlar alohida tekshiriladi |

## 2. Taqiqlar

- Xulqni o'zgartirish, shu jumladan bug tuzatish. Bug alohida `/xato` bilan tuzatiladi.
- Kontraktdagi narsalar: API, bot buyruqlari, `callback_data`, FSM nomlari, baza sxemasi va migratsiyalar, muhit o'zgaruvchilari nomlari.
- Yangi kutubxona qo'shish.
- Qamrovdan tashqaridagi fayllarni formatlash yoki ko'chirish.
- Bitta qadamda bir necha turdagi o'zgarish, masalan ham nomni o'zgartirish, ham funksiyani ajratish.
- Test assert'larini o'zgartirib natijani "yashil" qilish.

## 3. Metrikalar

| Metrika | Qanday o'lchanadi |
| --- | --- |
| Qatorlar | `wc -l <qamrovdagi fayllar>` |
| Eng uzun funksiya | Fayllar o'qiladi. Python'da scratchpad'dagi `ast` skripti bilan |
| Murakkablik | ruff o'rnatilgan bo'lsa: `.venv/bin/ruff check --select C901 --exit-zero <fayllar>` dagi topilmalar soni |
| Takrorlanish | Qo'lda topilgan bir xil bloklar soni, joylari bilan |
| Lint | Loyiha linteri xatolari soni |
| Testlar | O'tdi, yiqildi, jami; qamrovdagi kodga tegishli testlar soni |

O'lchab bo'lmagan metrika `⏭️` bilan belgilanadi va sababi yoziladi.

## 4. OLDIN va KEYIN jadvali

```text
| Metrika                  | OLDIN | KEYIN | Farq |
| ------------------------ | ----- | ----- | ---- |
| Qatorlar                 |       |       |      |
| Eng uzun funksiya        |       |       |      |
| C901 topilmalari         |       |       |      |
| Takrorlangan bloklar     |       |       |      |
| Lint xatolari            |       |       |      |
| Testlar (o'tdi/jami)     |       |       |      |
```
