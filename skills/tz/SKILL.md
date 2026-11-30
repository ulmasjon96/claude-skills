---
name: tz
description: Mijoz xabaridan (o'zbek yoki rus tilida) texnik topshiriq tuzadi - maqsad, rollar, funksiyalar, ekranlar yoki bot oqimi, integratsiyalar, chegaralar va mijozga savollar. Ruxsat bilan docs/TZ.md (o'zbekcha, ishchi) va docs/TZ.ru.md (mijoz uchun, rus tilida) ni yozadi. Kod yozmaydi. Qachon: yangi buyurtma kelganda, baho berishdan oldin.
argument-hint: "[mijoz xabari yoki fayl yo'li]"
disable-model-invocation: true
disallowed-tools: Edit NotebookEdit
allowed-tools: Read(~/.claude/umumiy/**) Bash(git status *) Bash(git log *) Bash(git branch *) Bash(git switch *) Bash(git add *) Bash(git commit *) Bash(git rev-parse *) Bash(python3 ~/.claude/hooks/maxfiy-tekshir.py *)
---

# /tz — mijoz xabaridan texnik topshiriq

Xabar: $ARGUMENTS

Qoidalar:
- `~/.claude/umumiy/ish-tartibi.md`: branch, commit, hisobot;
- `~/.claude/umumiy/mijoz-xabar.md`: mijozga rus tilidagi matn.

**Kod yozilmaydi.** Faqat `docs/TZ.md` va `docs/TZ.ru.md` yoziladi, ular ham ruxsatdan keyin.

## 1. Manba

- Argument fayl yo'li bo'lsa, fayl o'qiladi. Matn bo'lsa, o'sha ishlatiladi. Bo'sh bo'lsa, mijoz xabarini to'liq joylash so'raladi.
- Xabar tili (uz yoki ru) aniqlanadi. Mijozning o'z atamalari (bo'lim va tugma nomlari) asl ko'rinishida saqlanadi.
- Papka tekshiriladi:
  - `git rev-parse --show-toplevel`;
  - `docs/` bormi;
  - `docs/TZ.md` bormi. Bor bo'lsa, ko'rsatiladi va so'raladi: "Yangilash" yoki "To'xta". Yangilashda fayl qayta yozilmaydi, eski matn bilan birlashtiriladi ([tz-formati.md](tz-formati.md), "Qoidalar").
- Loyiha turi taxmin qilinadi: bot, Mini App, sayt yoki web ilova. Bu [savollar.md](savollar.md) dagi mos ro'yxatni tanlash uchun kerak.

## 2. Tahlil

Xabardan quyidagilar ajratiladi. Har band yonida manba ko'rsatiladi: xabardagi iqtibos yoki "taxmin".

1. **Maqsad:** qanday muammo hal bo'ladi, kim uchun, muvaffaqiyat mezoni.
2. **Rollar:** kimlar foydalanadi va har biri nima qila oladi.
3. **Funksiyalar:** MVP (birinchi bosqich) va keyinroq qilinadiganlar, `F-01` kabi raqamlar bilan.
4. **Ekranlar yoki bot oqimi.**
5. **Ma'lumotlar:** nima saqlanadi.
6. **Integratsiyalar:** to'lov, AI, xarita, SMS, Google Sheets, 1C va boshqalar.
7. **Chegaralar:** nima kirmaydi.
8. **Noaniqliklar va xavflar.**

- Xabarda yo'q narsa to'qilmaydi: u "aniqlanmagan" deb yoziladi va savolga aylanadi.
- Bo'shliqlar [savollar.md](savollar.md) dagi loyiha turiga mos ro'yxat bilan topiladi.

## 3. Aniqlashtirish

- Tahlil natijasi o'zbekcha, qisqa ko'rsatiladi: har bo'limga 1–3 qator, keyin noaniqliklar ro'yxati.
- Faqat siz biladigan narsa AskUserQuestion bilan so'raladi (ko'pi bilan 4 savol). Masalan: MVP chegarasi, stek, hosting.
- Mijozga beriladigan savollar alohida yig'iladi (5-qadam).

## 4. Fayllar

- AskUserQuestion bilan so'ra: "`docs/TZ.md` va `docs/TZ.ru.md` ni yozaymi?" Variantlar: "Ha", "Faqat chatda ko'rsat", "To'xta".
- Fayllar [tz-formati.md](tz-formati.md) bo'yicha yoziladi:
  - `docs/TZ.md`: o'zbekcha ishchi versiya, manba belgilari, texnik izohlar va ochiq savollar bilan;
  - `docs/TZ.ru.md`: mijoz uchun, rus tilida, texnik atamalarsiz, tasdiqlash uchun.
- `docs/` yo'q bo'lsa, faqat shu papka yaratiladi.
- Keyin `python3 ~/.claude/hooks/maxfiy-tekshir.py docs/TZ.md docs/TZ.ru.md` ishga tushiriladi. Topilma bo'lsa, fayl qayta yoziladi.

## 5. Mijozga savollar

- Rus tilida, `text` blokida, raqamlangan ro'yxat. 3–10 ta savol, har biri bitta narsani so'raydi, imkon bo'lsa variantlar bilan.
- Matn `mijoz-xabar.md` qoidalariga mos bo'ladi: Kwork chatiga shu holicha yuborish mumkin.

## 6. Commit

- **Git repo bo'lmasa,** commit qilinmaydi. Hisobotda `/yangi-loyiha` taklif qilinadi: u `docs/TZ*.md` ga tegmaydi.
- **Repo bor, lekin commit yo'q** (`git rev-parse --verify HEAD` muvaffaqiyatsiz): commit qilinmaydi, `/yangi-loyiha` taklif qilinadi. Aks holda birinchi commit `docs/tz` ga tushadi va `main` umuman yaratilmaydi.
- **Repo va commit bo'lsa:**
  - branch `docs/tz` (`ish-tartibi.md`, 1-bo'lim);
  - ruxsat bilan commit: `docs(tz): texnik topshiriq`.

## Misol

```text
/tz mijoz-xabari.txt
/tz Здравствуйте! Нужен телеграм-бот для записи клиентов в салон красоты, с оплатой через Click.
```

## Hisobot

`ish-tartibi.md`, 4-bo'lim. Qo'shimcha:
- funksiyalar soni (MVP va keyinroq) va noaniq bandlar soni;
- tasdiqlangan TZ yangilangan bo'lsa, `docs/CHANGELOG.md` uchun tayyor yozuv matni (`/tz` uni o'zi yozmaydi);
- keyingi qadam: mijoz javob bergach `/tz` bilan yangilash, keyin `/baho`.
