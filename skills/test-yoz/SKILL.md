---
name: test-yoz
description: Testsiz muhim kodni topadi (to'lov, auth, hisob-kitob, ruxsatlar va webhook ustuvor), ro'yxatni ustuvorlik bilan ko'rsatadi va tanlanganlariga pytest, pytest-asyncio yoki vitest bilan test yozadi. Faqat test fayllarini qo'shadi, production kodiga tegmaydi. Test bug topsa, kodni tuzatmaydi va /xato ni taklif qiladi. Qachon: loyihada testlar kam bo'lsa, refaktor, kutubxona yangilash yoki topshirishdan oldin.
argument-hint: "[papka yoki modul, ixtiyoriy]"
disable-model-invocation: true
allowed-tools: Read(~/.claude/umumiy/**) Bash(git status *) Bash(python3 ~/.claude/hooks/git-toza.py *) Bash(git diff *) Bash(git log *) Bash(git branch *) Bash(git switch *) Bash(git add *) Bash(git commit *) Bash(git rev-parse *) Bash(git ls-files *) Bash(git grep *)
---

# /test-yoz — muhim kodga test

Qamrov: $ARGUMENTS. Bo'sh bo'lsa, butun loyiha ko'riladi.

Qoidalar `~/.claude/umumiy/` da:
- `ish-tartibi.md`: branch, commit, vositalar (3-bo'lim), hisobot;
- `testlar.md`: vositalar, ustuvorlik, yaxshi test, mock, baza.

Muhim kodni topish: [ustuvorlik.md](ustuvorlik.md).

**Faqat test fayllari qo'shiladi:** `tests/`, `*_test.py`, `test_*.py`, `*.test.ts(x)` va ulardagi `conftest.py` yoki fixture'lar. Production kodi o'zgarmaydi. Test sozlamasini (`pytest.ini`, `pyproject.toml` dagi `[tool.pytest]`, `vitest.config`) o'zgartirish kerak bo'lsa, avval ruxsat so'raladi.

## 1. Holat

- Test vositasi va buyruqlar aniqlanadi (`testlar.md`, 1-bo'lim; loyiha `CLAUDE.md`).
- Test bazasi ajratilgani tekshiriladi (`testlar.md`, 6-bo'lim): conftest va baza sozlamasi shu yerda, birinchi ishga tushirishdan oldin o'qiladi. Keyin testlar bir marta ishga tushiriladi va natija **bazaviy holat** sifatida saqlanadi. Yiqilayotgan testlar bo'lsa, ular aytiladi. Bu skill ularni tuzatmaydi.
- Vosita o'rnatilmagan bo'lsa, o'rnatishni taklif qil (ruxsat bilan) va kut.

## 2. Testsiz kodni topish

[ustuvorlik.md](ustuvorlik.md) bo'yicha:

1. Coverage vositasi o'rnatilgan bo'lsa, u bilan o'lchanadi: qaysi qatorlar bajarilmayapti. O'rnatilmagan bo'lsa, bu taklif qilinadi, lekin majburiy emas.
2. Coverage bo'lmasa: modul va test fayllari mosligi hamda testlarda funksiya nomlari qidiriladi.
3. Muhim kod naqshlar bilan topiladi va ball beriladi.

## 3. Ro'yxat va tanlov

- Jadval ko'rsatiladi:

  | # | `fayl:funksiya` | Toifa | Nega muhim | Hozirgi test | Ball |
  | --- | --- | --- | --- | --- | --- |

  Toifalar: pul, auth, webhook, o'zgartiruvchi, fon vazifa, murakkab mantiq. Hozirgi test: yo'q yoki qisman.
- AskUserQuestion (multiSelect) bilan toifalar bo'yicha tanlanadi. Bir savolda 2–4 variant bo'ladi. Variantlar faqat jadvalda bor toifalardan, ustuvorlik tartibida:
  - 2–4 toifa: bitta savol;
  - 5–6 toifa: ikki savolga teng bo'linadi (5 → 3+2, 6 → 3+3), savolda bitta variant qolmaydi;
  - bitta toifa: savolga "Hech qaysi" varianti qo'shiladi.
  Aniq raqamlarni "Other" orqali yozish mumkin.

## 4. Branch

`ish-tartibi.md`, 1-bo'lim. Nomi: `chore/testlar-<qism>`.

## 5. Testlarni yozish

- Mavjud testlarning uslubi o'qiladi: `conftest.py`, fixture'lar, nomlash, baza. Yangi testlar shu uslubda yoziladi.
- Har bir funksiya uchun `testlar.md`, 3-bo'lim bo'yicha:
  - muvaffaqiyatli holat;
  - chegara qiymatlari;
  - xato yoki noto'g'ri kirish;
  - ruxsat: boshqa foydalanuvchi va admin bo'lmagan foydalanuvchi.
- Tashqi xizmat, vaqt va tasodif: `testlar.md`, 5-bo'lim.
- **Kodni testlab bo'lmasa** (masalan, dependency qattiq yozilgan), production kodi o'zgartirilmaydi. Bu aytiladi va `/refaktor` taklif qilinadi.

## 6. Natijani tekshirish

Har bir yangi test ishga tushiriladi:

- **O'tdi:** yaxshi.
- **Yiqildi:** sabab aniqlanadi.
  - Test xatosi bo'lsa, test tuzatiladi.
  - **Kod xatosi** bo'lsa, production kodi tuzatilmaydi. Test commit'ga kirmaydi. Ruxsat bo'lsa, pytest'da `xfail(strict=True, reason="...")`, vitest'da `test.fails("...", ...)` bilan kiradi: ikkalasi ham xato tuzatilgach testni yiqitib, belgini olishni eslatadi. `test.skip` va oddiy `xfail` ishlatilmaydi, ular tuzatilgan xatoda ham jim qoladi. Har bir topilma uchun `/xato <tavsif>` buyrug'i tayyorlanadi.

Oxirida to'liq testlar va lint ishga tushiriladi, keyin `python3 ~/.claude/hooks/git-toza.py` (testlar repo ichiga fayl yozmasligi kerak).

## 7. Yakunlash

- `docs/CHANGELOG.md` ga `### Qo'shildi` ostida yozuv: qaysi qismga testlar qo'shilgani.
- Commit ruxsat bilan, har toifa alohida: `test(<qamrov>): <nima tekshiriladi>`.

## Misol

```text
/test-yoz
/test-yoz app/services/payments
```

## Hisobot

`ish-tartibi.md`, 4-bo'lim. Qo'shimcha:
- OLDIN va KEYIN: testlar soni va coverage (o'lchangan bo'lsa);
- topilgan xatolar ro'yxati va har biri uchun `/xato` buyrug'i;
- testlab bo'lmagan joylar va sababi.
