---
name: ish-vaqti
description: git log vaqtlaridan loyiha bo'yicha ish sessiyalari va soatlarni hisoblaydi (tanaffus chegarasi sozlanadi, standart 45 daqiqa), kunlar va commit scope'lari bo'yicha jadval beradi va docs/BAHO.md dagi bosqichlar min–max soati bilan solishtiradi. Natija taxminiy va faqat sizga, hech narsa yozmaydi. Qachon: bosqich yoki loyiha oxirida baho qanchalik to'g'ri chiqqanini ko'rish yoki keyingi bahoni aniqlashtirish uchun.
argument-hint: "[oxirgi hafta | shu oy | YYYY-MM-DD..YYYY-MM-DD | hammasi] [--tanaffus N]"
disable-model-invocation: true
disallowed-tools: Edit Write NotebookEdit
allowed-tools: Read(~/.claude/skills/baho/**) Bash(git log *) Bash(git rev-parse *) Bash(git config --get *) Bash(git status *) Bash(python3 ${CLAUDE_SKILL_DIR}/hisobla.py *)
---

# /ish-vaqti — git log bo'yicha ish soatlari

Argumentlar: $ARGUMENTS

Skript: [hisobla.py](hisobla.py). Usul va parametrlar skript boshidagi izohda yozilgan.

**Bu skill faqat o'qiydi:**
- fayl yozilmaydi;
- natija mijozga emas, faqat foydalanuvchiga beriladi;
- `.env` o'qilmaydi.

## 1. Parametrlar

- **Repo:** `git rev-parse --show-toplevel`. Git repo bo'lmasa, to'xta.
- **Davr:**
  - `oxirgi hafta` — 7 kun;
  - `shu oy`;
  - `YYYY-MM-DD..YYYY-MM-DD`;
  - `hammasi` — butun tarix;
  - argument bo'sh bo'lsa, butun tarix olinadi va bu aytiladi.
- **Tanaffus:** `--tanaffus N` (daqiqa). Bo'lmasa, standart 45.
- **Muallif:** `git config --get user.email`. Boshqa email bilan qilingan commit'lar (`git log --branches --tags --remotes --format='%ae' | sort -u`, stash'siz) bo'lsa, foydalanuvchidan qaysilarini qo'shishni so'ra. Tanlangan email'lar bitta ishga tushirishda beriladi: `--muallif <email> --muallif <email2>`. Alohida ishga tushirib qo'shilsa, bir vaqtdagi sessiyalar ikki marta sanaladi.

## 2. Hisoblash

```bash
python3 ${CLAUDE_SKILL_DIR}/hisobla.py --muallif <email> [--muallif <email2>] --dan <boshi> --gacha <oxiri> --tanaffus <N> --guruh
```

- Natija ikkita jadval bo'ladi: kunlar (sessiyalar, vaqt oralig'i, commit'lar, soat) va scope'lar.
- **Sezgirlik:** jami soat chegara tanlashga bog'liq. Shuning uchun skript yana ikki chegara bilan ishga tushiriladi, masalan 30 va 90 daqiqa, va jami soatlar oralig'i ko'rsatiladi.
- Chiqish kodi 1 bo'lsa (commit topilmadi), muallif va davr tekshiriladi.

## 3. `docs/BAHO.md` bilan solishtirish

`docs/BAHO.md` bo'lmasa, bu qadam o'tkazib yuboriladi va bu aytiladi.

1. Eng yangi bahodagi bosqichlar jadvali va min–max soatlar o'qiladi (`~/.claude/skills/baho/baho-usuli.md`, 7-bo'lim formati).
2. Scope'lar va commit'lar bosqichlarga moslanadi: commit qamrovi, kalit so'zlar va sanalar bo'yicha. **Moslik jadvali avval foydalanuvchiga ko'rsatiladi.** Noaniq commit'lar alohida ro'yxatda beriladi va qayerga qo'shish so'raladi.
3. Solishtirish jadvali:

| Bosqich | Baho (soat) | Haqiqiy (taxminiy) | Farq | Holat |
| --- | --- | --- | --- | --- |
| Bot asosi | 6–9 | 7.5 | oraliqda | ✅ |
| To'lov | 8–12 | 15.0 | +3.0 (max dan) | ⚠️ |

- Holatlar: ✅ oraliqda, ⚠️ max'dan oshgan, ℹ️ min'dan kam, ⏳ bosqich hali tugamagan.
- Jami: baho oralig'i, haqiqiy soat va max'ning necha foizi ishlatilgani.

## 4. Xulosa

- 2–4 ta kuzatuv beriladi, masalan: qaysi bosqich bahodan oshdi va nega (commit xabarlaridan). Bu keyingi `/baho` uchun foydali.
- **Cheklovlar** har gal aytiladi:
  - commit'siz ish (o'qish, muloqot, sinov) hisobga kirmaydi;
  - `rebase` va `amend` author vaqtini saqlaydi, lekin commit'larni birlashtirish vaqtni yo'qotadi;
  - bir kunda bir nechta loyihada ishlangan bo'lsa, sessiyalar kesishadi.

## Misol

```text
/ish-vaqti
/ish-vaqti 2026-11-01..2026-11-30 --tanaffus 60
```

## Hisobot

Fayl o'zgarmaydi, shuning uchun `/yakunla` taklif qilinmaydi. Natija:
- jadvallar;
- sezgirlik oralig'i;
- `BAHO.md` bilan solishtirish;
- cheklovlar.
