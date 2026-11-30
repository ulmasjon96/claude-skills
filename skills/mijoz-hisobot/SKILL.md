---
name: mijoz-hisobot
description: Tanlangan davr bo'yicha git log va CHANGELOG'dan mijozga rus tilida progress hisoboti tayyorlaydi - nima qilindi, nima jarayonda, nima qoldi (bosqichlar docs/BAHO.md dan, u bo'lmasa docs/TZ.md dan) va savollar. Texnik atamalarsiz, text blokida. Hech narsa yozmaydi. Qachon: mijozga haftalik yoki bosqich oxiridagi hisobot yuborishdan oldin.
argument-hint: "[davr: oxirgi hafta | shu oy | YYYY-MM-DD..YYYY-MM-DD] [mijoz ismi]"
disable-model-invocation: true
disallowed-tools: Edit Write NotebookEdit
allowed-tools: Read(~/.claude/umumiy/**) Bash(git status *) Bash(git log *) Bash(git branch *) Bash(git rev-parse *)
---

# /mijoz-hisobot — mijozga progress hisoboti

Argumentlar: $ARGUMENTS

Qoidalar:
- `~/.claude/umumiy/mijoz-xabar.md`: ohang, texnik atamalar lug'ati, Kwork qoidalari;
- [hisobot-formati.md](hisobot-formati.md): moslik jadvali va hisobot andozasi.

**Bu skill faqat o'qiydi:** fayl yozilmaydi, matn chatda `text` blokida ko'rsatiladi.

## 1. Davr

- Argumentdan olinadi: `oxirgi hafta` (7 kun), `shu oy` yoki `YYYY-MM-DD..YYYY-MM-DD`.
- Bo'sh bo'lsa, oxirgi 7 kun olinadi va bu aytiladi.
- Mijoz ismi argumentda bo'lmasa, xabar `Здравствуйте!` bilan boshlanadi.

## 2. Manbalar

- **Git:** `git log --since='<boshi> 00:00:00' --until='<oxiri> 23:59:59' --no-merges --date=short --format='%h %ad %s'`, joriy branch va `main` bo'yicha. Vaqt majburiy: vaqtsiz sanaga git joriy soatni qo'shadi va birinchi kunning ertalabki hamda oxirgi kunning kechki commit'lari tushib qoladi. Merge qilinmagan branch'lardagi ishlar alohida "jarayonda" deb belgilanadi.
- **`docs/CHANGELOG.md`:** davrga tushgan sana bo'limlari.
- **Reja (bosqichlar):** `docs/BAHO.md` dagi eng yangi bahoning bosqichlar jadvali. U bo'lmasa, `docs/TZ.md` dagi `F-` funksiyalar (MVP va keyinroq).
- **`docs/HOLAT.md`:** jarayondagi ishlar, ma'lum muammolar, keyingi qadamlar.
- **`docs/TZ.md`:** javobsiz ochiq savollar.
- **`docs/HODISALAR.md`:** davrdagi hodisalar.

Manbada yo'q ish hisobotga yozilmaydi.

## 3. Moslik

- Har bir commit va CHANGELOG bandi bosqich yoki `F-` raqamga moslanadi: commit qamrovi, kalit so'zlar va fayl yo'llari bo'yicha.
- Har bir bosqich holati aniqlanadi: bajarildi, jarayonda yoki boshlanmagan.
- Texnik ishlar (`refactor`, `test`, `chore`, `docs`, `ci`; turlar: `~/.claude/umumiy/git.md`, 2-bo'lim) alohida band qilinmaydi. Ular bitta umumiy qatorga birlashtiriladi yoki tushirib qoldiriladi.
- `fix` ishlari mijoz ko'radigan natija bilan yoziladi: "ishlamay qolgan ... tuzatildi".

Moslik jadvali foydalanuvchiga o'zbekcha ko'rsatiladi (`hisobot-formati.md`, 1-bo'lim). Noaniq moslik bo'lsa, so'raladi.

## 4. Hisobot

- [hisobot-formati.md](hisobot-formati.md), 2-bo'limdagi andoza bo'yicha, rus tilida, `text` blokida.
- Texnik atamalar `mijoz-xabar.md` lug'ati bo'yicha almashtiriladi. Commit hash, fayl nomi va branch yozilmaydi.
- Muddat va foiz faqat manbada bo'lsa yoziladi: bosqichlar soni, `BAHO.md` dagi muddat. O'zidan va'da berilmaydi.
- "Нужно от Вас" bo'limiga mijozdan kerakli narsalar yoziladi: kontent, kirish huquqi, savollarga javob.

## Misol

```text
/mijoz-hisobot oxirgi hafta Aziz
/mijoz-hisobot 2026-11-01..2026-11-23
```

## Hisobot (foydalanuvchiga)

1. **Nima o'zgardi:** hech narsa (skill faqat o'qiydi).
2. **Nimani tekshirish kerak:** moslik jadvali va matn. Yuborishdan oldin matnni o'qib, tahrirlang.
3. **Qanday xavflar bor:** moslab bo'lmagan ishlar, eskirgan `HOLAT.md` yoki `BAHO.md`.
