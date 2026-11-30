# Dars materiallari: format va sifat

## 1. Kerakli ma'lumot

| Savol | Variantlar | Standart |
| --- | --- | --- |
| Mavzu | erkin matn | — (albatta so'raladi) |
| Sinf | 1–11 | — (albatta so'raladi) |
| Davomiylik | 45 daqiqa, 80–90 daqiqa (juftlik) | 45 daqiqa |
| Dastur yoki muhit | Python, Scratch, Word/Excel, HTML, qog'ozda | mavzuga qarab taklif qilinadi |
| Kompyuter | har o'quvchiga, guruhga bitta, yo'q | har o'quvchiga |
| Sinf darajasi | kuchli, aralash, zaif | aralash |
| Darslik yoki DTS | foydalanuvchi matnini beradi | moslanmaydi |

Mavzu va sinf oddiy matnli savol bilan, qolgan to'rt qator bitta AskUserQuestion chaqiruvida (ko'pi bilan 4 savol, har birida 2–4 variant) so'raladi: `SKILL.md`, 1-bo'lim.

Darslik yoki davlat ta'lim standartiga moslash kerak bo'lsa, tegishli sahifa yoki bo'lim matnini foydalanuvchi beradi. Dastur raqamlari, soatlar va mavzular ro'yxati xotiradan to'qilmaydi.

## 2. Fayllar

- **Papka:** `~/darslar/<sinf>-sinf/`.
- **Nom (slug):** mavzudan, lotin kichik harflar va tire bilan, masalan `python-sikllar`.
- **Fayllar:**
  - `<slug>.md` — o'qituvchi va o'quvchi uchun;
  - `<slug>-javoblar.md` — faqat o'qituvchiga.
- **Fayl allaqachon bo'lsa,** ustidan yozilmaydi. AskUserQuestion bilan so'raladi: "Yangi versiya (`-2`)" yoki "Almashtirish".

### `<slug>.md`

```markdown
# <Mavzu> — <sinf>-sinf, <N> daqiqa

## 1. O'qituvchi rejasi

- Maqsadlar: ta'limiy (nimani biladi), rivojlantiruvchi (nimani qila oladi), tarbiyaviy
- Dars turi va usullari; jihozlar
- Bosqichlar:

| Bosqich | Daqiqa | O'qituvchi | O'quvchi |
| --- | --- | --- | --- |
| Tashkiliy qism | 2 | ... | ... |
| ... | ... | ... | ... |
| Jami | <N> | | |

- Differensiatsiya: tez tugatganlar uchun qo'shimcha, qiynalganlar uchun yordam
- Baholash mezonlari; ehtimoliy qiyinchiliklar va ularga javob

## 2. O'quvchi uchun metodichka

- Qisqa nazariya, misollar, "Eslab qoling" bloki
- Atamalar lug'ati: uz | ru | en

## 3. Amaliy mashqlar

- A (oson), B (o'rta), C (qiyin): har birida aniq topshiriq va kutilgan natija ko'rinishi, javobsiz

## 4. Uyga vazifa

- 1–3 topshiriq, taxminiy vaqt, kompyutersiz bajariladigan variant bilan
```

### `<slug>-javoblar.md`

Har mashq va uyga vazifa uchun:
- javob;
- baholash bo'yicha izoh;
- o'quvchilar ko'p qiladigan xatolar.

## 3. Sinf darajasi

| Sinflar | Til va hajm | Mashqlar |
| --- | --- | --- |
| 1–4 | Juda sodda gaplar, ko'p misol va rasm tavsifi, o'yin elementlari | Ko'proq qo'l bilan, qisqa, ko'pi bilan 3 ta |
| 5–6 | Sodda gaplar, bitta yangi tushuncha | Qadam-baqadam ko'rsatma bilan |
| 7–9 | Ta'riflar va misollar, 2–3 tushuncha | Mustaqil yechim, bitta ijodiy topshiriq |
| 10–11 | To'liq ta'riflar, bog'lanishlar, amaliy masalalar | Loyiha shaklidagi topshiriq bo'lishi mumkin |

## 4. Sifat tekshiruvi

- **Vaqt:** bosqichlar daqiqalarining yig'indisi davomiylikka teng bo'ladi.
- **Kod:** har bir Python misoli va javobi scratchpad'da `python3 -I` bilan ishga tushiriladi, natija javoblar fayliga yoziladi. Kutilmagan xato bilan tugagan kod faylga yozilmaydi. Istisnolar:
  - `input()` li dastur namunaviy kirish bilan ishga tushiriladi (`printf '5\n3\n' | python3 -I misol.py`), kirish ham natija bilan birga yoziladi;
  - ataylab xato misol (xatoni topish mashqi) kutilgan xato bilan tugashi tekshiriladi, xato turi va matni javoblar fayliga yoziladi;
  - `turtle`, `tkinter` va boshqa oynali dasturlar faqat sintaksis bo'yicha tekshiriladi (`python3 -I -m py_compile misol.py`) va materialda "o'qituvchi kompyuterda ishga tushirib ko'radi" deb belgilanadi;
  - HTML misollar ham shunday belgilanadi: "brauzerda ochib ko'ring".
- **Scratch va ofis dasturlari:** menyu nomlari dastur versiyasiga qarab farq qiladi. Shuning uchun qadamlar umumiy so'zlar bilan yoziladi va qaysi versiya nazarda tutilgani aytiladi.
- **Faktlar:** ta'riflar va tarixiy sanalar ishonchli manbaga mos keladi. Shubhali fakt yozilmaydi yoki foydalanuvchiga belgilab beriladi.
- **Til:** o'zbek lotin alifbosi, imlo, atamalar butun fayl bo'yicha bir xil. Ruscha va inglizcha atamalar faqat lug'atda.
- **Tashqi havolalar:** faqat foydalanuvchi bergan yoki rasmiy ta'lim resurslari. Har bir havola ochilishi tekshiriladi.
- **Xavfsizlik:** internet va shaxsiy ma'lumot mavzusidagi mashqlarda o'quvchidan haqiqiy parol yoki telefon raqami so'ralmaydi.
