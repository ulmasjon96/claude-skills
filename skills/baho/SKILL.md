---
name: baho
description: docs/TZ.md asosida ishni baholaydi - bosqichlar, soat oralig'i, risklar, muddat va narx oralig'i. Soatlik stavka va valyutani sizdan so'raydi, Kwork taklifini rus tilida text blokida beradi. Ruxsat bilan docs/BAHO.md ga saqlaydi va uni .gitignore ga qo'shadi, mijozga topshiriladigan repo'ga tushmasligi uchun. Kod yozmaydi. Qachon: TZ tayyor bo'lgach, mijozga narx va muddat aytishdan oldin.
argument-hint: "[izoh, ixtiyoriy: masalan shoshilinch]"
disable-model-invocation: true
disallowed-tools: NotebookEdit
allowed-tools: Read(~/.claude/umumiy/**) Read(~/.claude/shablonlar/**) Bash(git status *) Bash(git log *) Bash(git branch *) Bash(git switch *) Bash(git add *) Bash(git commit *) Bash(git rev-parse *) Bash(git check-ignore *) Bash(git ls-files *)
---

# /baho — bosqichlar, soatlar, muddat va narx

Izoh: $ARGUMENTS

Qoidalar:
- `~/.claude/umumiy/ish-tartibi.md`: branch, commit, hisobot;
- `~/.claude/umumiy/mijoz-xabar.md`: Kwork taklifi;
- [baho-usuli.md](baho-usuli.md): hisoblash usuli, andozalar va `docs/BAHO.md` formati.

**Kod yozilmaydi.** Yoziladigan fayllar faqat `docs/BAHO.md` va `.gitignore` dagi bitta qator, ular ham ruxsat bilan.

## 1. Manba

- `docs/TZ.md` o'qiladi: `F-` raqamli funksiyalar, integratsiyalar, chegaralar, ochiq savollar.
  - Fayl yo'q bo'lsa, `/tz` taklif qilinadi va skill to'xtaydi.
  - TZ hali "qoralama" bo'lsa yoki ochiq savollar ko'p bo'lsa, ogohlantir: baho oralig'i kengroq bo'ladi.
- Stek loyiha `CLAUDE.md` va shablondan olinadi, ular yo'q bo'lsa TZ'dagi "Taxminiy stek" dan.
- `docs/BAHO.md` bor bo'lsa, oldingi baho ko'rsatiladi va farq keyin alohida aytiladi.

## 2. Parametrlar

- **Soatlik stavka:** oddiy savol bilan so'raladi, masalan "150 000 so'm".
- **Valyuta va kunlik ish soati:** bitta AskUserQuestion bilan so'raladi. Valyuta: so'm, rubl yoki USD. Kunlik soat: 4, 6 yoki 8.
- **Shoshilinchlik:** argumentda "shoshilinch" bo'lsa, koeffitsient qo'llanadi (`baho-usuli.md`, 5-bo'lim), lekin avval tasdiqlatiladi.

## 3. Hisoblash

[baho-usuli.md](baho-usuli.md) bo'yicha:

1. `F-` funksiyalar bosqichlarga guruhlanadi (1-bo'lim).
2. Har bir qatorga min va max soat qo'yiladi, asosi bilan (2-bo'lim). Avvalgi loyihalardagi haqiqiy soat ma'lum bo'lsa, o'sha ishlatiladi.
3. Risklar va koeffitsient (3-bo'lim).
4. Muddat: ish kunlari va kalendar kunlar oralig'i (4-bo'lim).
5. Narx oralig'i, yaxlitlangan holda (5-bo'lim).

Mo'ljaldagi soatlar faqat boshlang'ich taklif. Ularni ko'rsatib, o'zgartirish kerakmi deb so'ra.

## 4. Natija (chatda, o'zbekcha)

- Bosqichlar jadvali: bosqich, `F-` raqamlar, min–max soat, asos.
- Risklar jadvali.
- Jami: soat, ish kunlari, kalendar muddat, narx oralig'i.
- Bahoni toraytirish uchun mijozga beriladigan savollar.

## 5. Kwork taklifi

- Rus tilida, `text` blokida, `baho-usuli.md` 6-bo'limidagi andoza bo'yicha.
- Mijozga **soat va stavka ko'rsatilmaydi**: faqat bosqichlar, muddat va narx oralig'i yoziladi.

## 6. `docs/BAHO.md`

- AskUserQuestion bilan so'ra: "`docs/BAHO.md` ga saqlaymi?" Variantlar: "Ha", "Yo'q, faqat chatda".
- "Ha" bo'lsa:
  1. Fayl `baho-usuli.md` 7-bo'limidagi format bo'yicha yoziladi. Yangi baho fayl tepasiga qo'shiladi, eskisi saqlanadi.
  2. `git ls-files docs/BAHO.md` tekshiriladi. Fayl allaqachon git'da bo'lsa, ogohlantir:
     - `.gitignore` kuzatilayotgan faylni yashirmaydi. `git rm --cached docs/BAHO.md` ni ruxsat bilan taklif qil: fayl diskda qoladi, keyingi commit'dan boshlab kuzatilmaydi;
     - oldingi commit'lardagi nusxalar tarixda qoladi va repo mijozga topshirilsa soat va stavka ko'rinadi. Tarixni tozalash faqat foydalanuvchi qo'lida (`~/.claude/umumiy/git.md`, 7-bo'lim), Claude uni bajarmaydi.
  3. Qoida bor-yo'qligi tekshiriladi. Git repo bo'lsa (`git rev-parse --is-inside-work-tree`): `git check-ignore -q --no-index docs/BAHO.md`. `--no-index` siz kuzatilayotgan fayl 1 qaytaradi va qatorlar har bahoda takrorlanadi. Kod 0 bo'lsa, qoida bor va hech narsa qo'shilmaydi. Repo bo'lmasa (`check-ignore` 128 qaytaradi), `.gitignore` Read bilan o'qiladi va `docs/BAHO.md` yoki `/docs/BAHO.md` qatori qidiriladi. Qoida yo'q bo'lsa, `.gitignore` oxiriga ikki qator qo'shiladi (fayl yo'q bo'lsa, u yaratiladi):

     ```text
     # Ichki baho (soat va narx): mijozga topshiriladigan repo'ga tushmaydi
     docs/BAHO.md
     ```

  4. Commit ruxsat bilan: `chore: docs/BAHO.md .gitignore ga qo'shildi`. Unga faqat `.gitignore` va, 2-bandda `git rm --cached` qilingan bo'lsa, `docs/BAHO.md` ning kuzatuvdan chiqarilishi kiradi. Baho matni commit qilinmaydi. Branch: `ish-tartibi.md`, 1-bo'lim. Git repo bo'lmasa yoki repo'da commit yo'q bo'lsa (`git rev-parse --verify HEAD` muvaffaqiyatsiz), commit qilinmaydi va `/yangi-loyiha` taklif qilinadi: aks holda `.gitignore` commit'i root commit bo'lib yangi branch'ga tushadi va `main` yaratilmaydi (`/tz`, 6-qadam ham shunday).

## Misol

```text
/baho
/baho shoshilinch, 2 haftada kerak
```

## Hisobot

`ish-tartibi.md`, 4-bo'lim. Qo'shimcha:
- jami soat, muddat va narx oralig'i;
- `docs/BAHO.md` yozildimi va `.gitignore` da ekani tekshirilganmi;
- keyingi qadam: mijoz rozi bo'lsa `/yangi-loyiha`, keyin `/yangi-bot` yoki `/yangi-sayt`.
