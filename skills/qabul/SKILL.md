---
name: qabul
description: Boshqa dasturchi yozgan loyihani qabul qiladi - stek va tuzilmani aniqlaydi, docs/PROJECT_MAP.md tuzadi, lokal ishga tushirish qadamlarini topib ruxsat bilan sinaydi, xavflar ro'yxatini (maxfiy ma'lumotlar, eskirgan va zaif paketlar, testlar yo'qligi) beradi va mijozga rus tilida "loyiha holati" xabarini tayyorlaydi. Natija ruxsat bilan docs/QABUL.md ga yoziladi. Kodga tegmaydi. Qachon: mijoz tayyor loyihani bergan birinchi kuni, /tahlil dan oldin.
argument-hint: "[izoh, ixtiyoriy: masalan, mijoz ismi yoki manba]"
disable-model-invocation: true
disallowed-tools: NotebookEdit
allowed-tools: Read(~/.claude/umumiy/**) Read(~/.claude/shablonlar/**) Read(~/.claude/skills/yangilash/**) Bash(git status *) Bash(python3 ~/.claude/hooks/git-toza.py *) Bash(git log --date=short *) Bash(git log --oneline *) Bash(git branch *) Bash(git switch *) Bash(git add *) Bash(git commit *) Bash(git rev-parse *) Bash(git ls-files *) Bash(git grep *) Bash(git check-ignore *) Bash(git shortlog *) Bash(python3 ~/.claude/hooks/maxfiy-tekshir.py *)
---

# /qabul — begona loyihani qabul qilish

Argumentlar: $ARGUMENTS

Qoidalar `~/.claude/umumiy/` da:
- `ish-tartibi.md`: branch, commit, vositalar, hisobot;
- `project-map.md`: xarita formati;
- `fayllararo.md` (1-bo'lim) va `xavfsizlik.md` (X-01, X-02, X-22): xavflar;
- `mijoz-xabar.md`: mijozga matn.

Stek, ishga tushirish va xavflar: [aniqlash.md](aniqlash.md). Natija formati: [qabul-formati.md](qabul-formati.md).

**Kodga tegilmaydi.** Faqat ikkita fayl yoziladi: `docs/PROJECT_MAP.md` va `docs/QABUL.md`. Ular ham ruxsat bilan yoziladi. Kodda xato topilsa, u xavflar ro'yxatiga tushadi, lekin tuzatilmaydi. `.env` o'qilmaydi.

**Repo kodi bajarilmaydi:** `post-format` hook begona loyihaning `node_modules/.bin`, `.venv/bin`, `vendor/bin` vositalarini va JS/PHP config'larini ishonch belgisisiz ishlatmaydi. `git config tizim.formatter ishonchli` ni taklif qilma: uni foydalanuvchi kod ko'rib chiqilgandan keyin o'zi qo'yadi.

## 1. Git

- `git rev-parse --show-toplevel`. Repo bo'lmasa, to'xta va foydalanuvchiga o'zi bajaradigan buyruqlarni `ish-tartibi.md`, 1-bo'lim, 1-band tartibida ber: `git init -b main`; `.gitignore` va `for p in .env node_modules/x .venv/x; do git check-ignore -q --no-index "$p" || echo "ignore emas: $p"; done` (hech narsa chiqmasligi kerak: natija faqat `-q` kodidan, `-v` faqat qoidani ko'rsatadi, `~/.claude/umumiy/git.md`, 8-bo'lim); `git add -A`; `python3 ~/.claude/hooks/maxfiy-tekshir.py --hammasi` (topilma bo'lsa commit qilinmaydi); `git status --short`; `git commit -m "chore: boshlang'ich holat"`. Bu mijozdan olingan asl holatni saqlaydi, begona koddagi kalit esa birinchi commit'ga tushmaydi: terminaldagi commit'ni pre-himoya ko'rmaydi.
- `python3 ~/.claude/hooks/git-toza.py` toza bo'lmasa, AskUserQuestion bilan so'ra (`ish-tartibi.md`, 1-bo'lim).
- Umumiy ma'lumot: `git log --date=short --format='%h %ad %an %s' -10`, `git shortlog -sn`, commit'lar soni.

## 2. Stek va tuzilma

- `git ls-files`, manifestlar, `README`, `docs/`, `CLAUDE.md`. Stek, versiyalar va mos shablon: [aniqlash.md](aniqlash.md), 1-bo'lim.
- Xarita `project-map.md` andozasi bo'yicha tuziladi: avval qoralama, faylga 5-qadamda yoziladi. Topilmagan narsa "aniqlanmadi" deb yoziladi.

## 3. Lokal ishga tushirish

- Qadamlar va manbalari [aniqlash.md](aniqlash.md), 2-bo'lim bo'yicha topiladi.
- Ishga tushirish 3-bo'lim bo'yicha bo'ladi: **har buyruq alohida ruxsat bilan**, bot faqat test token bilan. Production'ga ulanilmaydi.
- `.env` kerak bo'lsa, o'zgaruvchilar ro'yxatini ber va foydalanuvchi qiymatlarni yozguncha kut. Qiymat yo'q bo'lsa, qadam ⏭️ bo'ladi.
- Natija jadvalda: ✅, ❌ yoki ⏭️.

## 4. Xavflar

[aniqlash.md](aniqlash.md), 4-bo'lim jadvali bo'yicha (Q-01…Q-11). Har topilma dalil bilan yoziladi: `fayl:qator`, commit yoki buyruq chiqishi. Maxfiy qiymat o'rnida `***`.

## 5. Natijani yozish

1. Foydalanuvchiga qisqa xulosa ber:
   - stek;
   - ishga tushirish jadvali;
   - 🔴 va 🟡 xavflar;
   - ochiq savollar.
2. AskUserQuestion bilan so'ra: "docs/ ga yoz" yoki "Faqat chatda qolsin".
3. "Yoz" tanlansa:
   - branch `docs/qabul` (`ish-tartibi.md`, 1-bo'lim);
   - `docs/PROJECT_MAP.md` va `docs/QABUL.md` ([qabul-formati.md](qabul-formati.md), 1-bo'lim) yoziladi;
   - `docs/PROJECT_MAP.md` allaqachon bo'lsa, uning ustidan yozilmaydi: farqlar ko'rsatiladi va ruxsat so'raladi.
4. Commit ruxsat bilan: `docs: loyiha qabuli, PROJECT_MAP va QABUL`.

## 6. Mijozga xabar

[qabul-formati.md](qabul-formati.md), 2-bo'lim bo'yicha rus tilida, `text` blokida. Faylga yozilmaydi.

## 7. Keyingi qadamlar

Foydalanuvchiga taklif qilinadi, skill'lar o'zi ishga tushirilmaydi:

| Holat | Taklif |
| --- | --- |
| Har doim | `/tahlil` (plan mode'da, `Shift+Tab`) |
| `CLAUDE.md` va `docs/` skeleti yo'q | `/yangi-loyiha` |
| Q-01 yoki Q-02 | kalitlarni almashtirish, `/git-yordam env` |
| Q-04 | `/yangilash xavfsizlik` |
| Q-07 | `/test-yoz` |
| Q-10 | `/ci` |

## Misol

```text
/qabul
/qabul mijoz Aziz, kod GitHub'dan
```

## Hisobot

`ish-tartibi.md`, 4-bo'lim. Qo'shimcha:
- ishga tushirish jadvali;
- `.env` ga yoziladigan o'zgaruvchilar nomlari;
- 🔴 xavflar va ularni birinchi navbatda nima qilish kerakligi.
