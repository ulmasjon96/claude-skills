---
name: yakunla
description: Vazifa oxirida lint va testlarni ishga tushiradi, docs fayllarini qoida bo'yicha yangilaydi, commit xabarini taklif qilib ruxsat so'raydi va hisobot beradi. Qachon: har bir vazifa oxirida, o'zgarishlarni commit qilishdan oldin.
argument-hint: "[qisqa izoh, ixtiyoriy]"
disable-model-invocation: true
allowed-tools: Read(~/.claude/umumiy/**) Bash(git status *) Bash(python3 ~/.claude/hooks/git-toza.py *) Bash(git diff *) Bash(git log *) Bash(git branch *) Bash(git switch *) Bash(git add *) Bash(git commit *) Bash(git rev-parse *)
---

# /yakunla — vazifani yopish

Izoh: $ARGUMENTS

Branch, commit va merge qoidalari: `~/.claude/umumiy/git.md`.

## 1. Holat

- Quyidagilarni ishga tushir:
  - `python3 ~/.claude/hooks/git-toza.py` (sandbox placeholder'larisiz `git status --short`);
  - `git branch --show-current`;
  - `git diff HEAD --stat`.
- O'zgarish yo'q bo'lsa, hujjatlar eskirmaganini tekshir: `docs/HOLAT.md` ni oxirgi o'zgartirgan commit'dan keyingi commit'lar, `u=$(git log -1 --format=%h -- docs/HOLAT.md)`, keyin `git log --oneline "$u"..HEAD` (`u` bo'sh bo'lsa, hammasi). "Oxirgi yangilanish" sanasi bilan solishtirilmaydi: u vaqtsiz, `--since=<sana>` esa joriy soatni qo'shadi va shu kunning keyingi commit'larini o'tkazib yuboradi, ertasi kuni HOLAT commit'ining o'zini "keyingi" deb ko'rsatadi. Ular bo'lsa (masalan, `/tuzat` yoki `/tezlik` o'zi commit qilgan), 2-bo'lim o'tkazib yuboriladi, faqat 3-bo'lim (hujjatlar) va 4-bo'limdagi `docs(holat): ...` commit'i taklif qilinadi. Bunday commit ham yo'q bo'lsa, buni ayt va to'xta.
- `main` yoki `master` da bo'lsang, qoidaga ko'ra vazifa alohida branch'da bo'lishi kerakligini ayt. `git switch -c <tur>/<nom>` bilan yangi branch ochishni taklif qil va javobni kut. Commit qilinmagan o'zgarishlar yangi branch'ga o'tadi.
- O'zgarishlar ichida `.env` yoki boshqa maxfiy fayl bo'lsa, foydalanuvchini ogohlantir. Uni hech qachon stage qilma.

## 2. Tekshiruv

- Linter va testlarni loyiha `CLAUDE.md` faylidagi va u import qilgan shablondagi buyruqlar bilan ishga tushir.
- **Formatter faqat shu vazifa fayllariga** (`git diff --name-only HEAD` va yangi fayllar): masalan `ruff format <fayllar>`, `prettier --write <fayllar>`, `gofmt -w <fayllar>`. Shablondagi `ruff format .` kabi butun loyiha buyrug'i bu yerda faqat tekshirish rejimida: `ruff format --check .`, `prettier --check .`, `gofmt -l .`. Aloqasiz fayllar chiqsa, ular o'zgartirilmaydi: hisobotda alohida `chore:` commit taklif qilinadi, masalan `chore: <fayllar> formatlandi` (`~/.claude/umumiy/git.md`, 2–3-bo'limlar).
- **Monorepo** (profil `Tuzilma: monorepo`): buyruqlar faqat o'zgargan va bog'liq qismlar uchun, har qism o'z papkasida (`~/.claude/umumiy/monorepo.md`, 4–5-bo'limlar). Qaysi qismlar va nega tanlangani ishga tushirishdan oldin ko'rsatiladi, natija qismlar jadvalida.
- Avtomatik tuzatib bo'lmagan lint xatolarini tuzat, faqat shu vazifa fayllarida.
- Testlar yiqilsa, commit qilma. Sababini ko'rsat va nima qilish kerakligini so'ra.
- Vosita o'rnatilmagan bo'lsa, buni hisobotga yoz.

## 3. Hujjatlar

- **`docs/HOLAT.md`:** tegishli bo'limlarni joyida yangila: hozirgi holat, ishlayotgan qismlar, jarayonda, ma'lum muammolar, keyingi qadamlar. "Oxirgi yangilanish" sanasini ham yangila.
- **`docs/ARXITEKTURA.md`:** arxitektura, papka tuzilmasi, baza, integratsiyalar yoki muhit o'zgaruvchilari o'zgargan bo'lsagina tegishli bo'limni joyida yangila.
- **`docs/PROJECT_MAP.md`** (bor bo'lsa): o'zgargan fayllarga tegishli bo'limlarni joyida yangila va "Oxirgi yangilanish" qatoridagi sana va commit'ni ham (`~/.claude/umumiy/project-map.md`, "Qoidalar"). Monorepo'da o'zgargan qismning `docs/map/<qism>.md` i va indeks. "O'zgarmas kontrakt" bo'limi faqat ruxsat bilan o'zgaradi.
- **`docs/QARORLAR.md`:** muhim qaror qabul qilingan bo'lsa (kutubxona, yondashuv, sxema), yangi yozuv qo'sh. Format: `## YYYY-MM-DD — <sarlavha>`, ostida Qaror / Sabab / Muqobillar / Oqibat. Yangi yozuv izohdan keyin, eng tepaga qo'shiladi.
- **`docs/CHANGELOG.md`:** bugungi `## YYYY-MM-DD` bo'limi bo'lsa, unga qo'sh. Bo'lmasa, izohdan keyin yangi bo'lim och. Kichik bo'limlar: Qo'shildi / O'zgardi / Tuzatildi / O'chirildi.
- `QARORLAR.md` va `CHANGELOG.md` dagi eski yozuvlarga tegma.
- `docs/` papkasi yo'q bo'lsa, uni yaratma. Hisobotda `/yangi-loyiha` ni taklif qil.

## 4. Commit

- Stage qilinadigan fayllar ro'yxatini tuz. Unga faqat shu vazifaga tegishli fayllar kiradi. `.env` fayllari hech qachon kirmaydi, faqat `.env.example` kirishi mumkin.
- Commit xabarini `git.md` ning 2-bo'limi bo'yicha taklif qil: `tur(soha): o'zbekcha tavsif`, ≤72 belgi, keyin 2–5 ta band. Bo'sh xabar (`update`, `wip`) taklif qilinmaydi. O'zgarish bir nechta mantiqiy qismdan iborat bo'lsa, bir nechta commit taklif qil (3-bo'lim).
- Fayllar ro'yxati va xabarni ko'rsat, keyin AskUserQuestion bilan so'ra: "Shu xabar bilan commit qilaymi?" Variantlar: "Ha", "Xabarni o'zgartiraman", "Hozir commit qilma".
- Ruxsat bo'lsa, `git add <fayllar>` va commit qil. Push qilma.

## 5. Hisobot

1. **Nima o'zgardi:** fayllar, har biri bo'yicha bir jumla, va commit hash.
2. **Nimani tekshirish kerak:** qo'lda sinash qadamlari.
3. **Qanday xavflar bor:** buzilishi mumkin bo'lgan joylar va ochiq savollar.
4. **Keyingi qadam:** branch'ni push qilish yoki `main` ga merge qilishni o'zingiz bajarasiz.

## Misol

```text
/yakunla                     # izohsiz
/yakunla login sahifasi      # commit xabari uchun qisqa izoh
```
