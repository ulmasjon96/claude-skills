---
name: dars
description: Informatika darsi uchun materiallar tayyorlaydi - mavzu, sinf va davomiylikni so'raydi, o'qituvchi rejasi (maqsadlar, bosqichlar va daqiqalar), o'quvchi uchun o'zbek tilida metodichka va atamalar lug'ati, 3 darajali amaliy mashqlar, uyga vazifa va alohida javoblar faylini yozadi. Natija ~/darslar/ dagi Markdown fayllarda. Kodli javoblarni ishga tushirib tekshiradi. Git va loyiha docs/ talab qilinmaydi. Qachon: maktab yoki kurs uchun informatika darsiga tayyorlanishda.
argument-hint: "[mavzu] [sinf] [davomiylik, masalan 45]"
disable-model-invocation: true
disallowed-tools: NotebookEdit
allowed-tools: Bash(ls ~/darslar*) Bash(mkdir -p ~/darslar/*)
---

# /dars — informatika darsi materiallari

Argumentlar: $ARGUMENTS

Format, sinf darajalari va sifat tekshiruvi: [format.md](format.md).

**Bu skill loyiha ichida ishlamaydi:**
- git, branch, commit va `docs/` ishlatilmaydi;
- `~/.claude/CLAUDE.md` dagi git va hujjat qoidalari bu skill'ga tegishli emas;
- fayllar faqat `~/darslar/` ga yoziladi.

## 1. Ma'lumot

- Argumentdan mavzu, sinf va davomiylik olinadi.
- Yetishmaganlari [format.md](format.md), 1-bo'lim jadvali bo'yicha ikki qadamda so'raladi. AskUserQuestion bitta chaqiruvda ko'pi bilan 4 savol va har savolda 2–4 variant oladi:
  1. **Mavzu va sinf** argumentda bo'lmasa, oddiy matnli bitta savol bilan so'raladi: mavzu erkin matn, sinf 1–11 esa variantlarga sig'maydi.
  2. **Qolgan to'rttasi** (davomiylik, dastur yoki muhit, kompyuter, sinf darajasi) bitta AskUserQuestion chaqiruvida, har savolda standart qiymat birinchi variant. Dastur variantlari mavzuga mos 3–4 tasi, qolgani "Other" orqali. Argumentda berilganlari so'ralmaydi.
  Darslik yoki DTS matni savol qilinmaydi: 1-qadam xabarida "bo'lsa, yuboring" deb aytiladi.
- Foydalanuvchi darslik yoki DTS matnini bersa, maqsadlar va atamalar shunga moslanadi.

## 2. Qisqa reja

Yozishdan oldin qisqa reja ko'rsatiladi:
- 2–3 maqsad;
- bosqichlar va daqiqalar;
- mashqlar mavzusi (A, B, C);
- uyga vazifa g'oyasi.

AskUserQuestion bilan so'raladi: "Davom et" yoki "O'zgartiraman".

## 3. Yozish

1. Papka: `mkdir -p ~/darslar/<sinf>-sinf`. Mavjud fayllar `ls ~/darslar/<sinf>-sinf/` bilan tekshiriladi. Fayl bor bo'lsa, [format.md](format.md), 2-bo'lim bo'yicha so'raladi.
2. `<slug>.md`: o'qituvchi rejasi, metodichka, mashqlar, uyga vazifa ([format.md](format.md), 2-bo'lim andozasi).
3. `<slug>-javoblar.md`: javoblar, baholash izohlari, ko'p uchraydigan xatolar.
4. Til va hajm sinf darajasiga moslanadi ([format.md](format.md), 3-bo'lim).

## 4. Tekshirish

[format.md](format.md), 4-bo'lim bo'yicha:
- daqiqalar yig'indisi davomiylikka teng;
- har bir Python kodi `python3 -I` bilan scratchpad'da ishga tushirilgan: `input()` li kod namunaviy kirish bilan, oynali dastur va HTML esa format.md dagi istisnolar bo'yicha belgilangan;
- imlo va atamalar bir xil;
- havolalar ochiladi.

Tekshiruvdan o'tmagan joy tuzatiladi yoki foydalanuvchiga belgilab beriladi.

## 5. Natija

- Ikkala faylning to'liq yo'li beriladi.
- Qisqa mazmun beriladi: maqsadlar, bosqichlar jadvali, mashqlar soni.
- Chop etish kerak bo'lsa va `pandoc` o'rnatilgan bo'lsa, `.docx` ga o'tkazish buyrug'i taklif qilinadi. U o'rnatilmagan bo'lsa, o'zi yuklab olinmaydi.

## Misol

```text
/dars "Python: for sikli" 8 45
/dars "Kompyuter qurilmalari" 5
/dars "Excel: formulalar va funksiyalar" 9 80
```

## Hisobot

Loyiha emas, shuning uchun `/yakunla` taklif qilinmaydi. Hisobotda:
- fayllar yo'li;
- tekshiruv natijasi: vaqt, kod, havolalar;
- foydalanuvchi o'zi ko'rib chiqishi kerak bo'lgan joylar: faktlar, sinfga moslik.
