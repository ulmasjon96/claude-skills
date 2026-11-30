---
name: git-yordam
description: Git muammolarini xavfsiz hal qiladi - merge yoki rebase konflikti, noto'g'ri branch'dagi commit'ni ko'chirish, oxirgi commit'ni bekor qilish (reset yoki revert), tasodifan commit qilingan .env (avval kalitlarni almashtirish, keyin tarixni tozalash uchun git filter-repo buyrug'ini beradi). Har xavfli buyruqdan oldin zaxira branch ochadi va ruxsat so'raydi. Force push va filter-repo buyruqlarini faqat sizga beradi, o'zi push qilmaydi. Qachon: git konflikt, xato branch, keraksiz commit yoki git'ga tushib qolgan maxfiy fayl bo'lganda.
argument-hint: "[konflikt | kochir | bekor | env] [izoh]"
disable-model-invocation: true
allowed-tools: Read(~/.claude/umumiy/**) Bash(git status *) Bash(git log --oneline *) Bash(git log --name-only *) Bash(git log --stat *) Bash(git log --all --oneline *) Bash(git log --all --format=*) Bash(git diff --name-only *) Bash(git diff --stat *) Bash(git diff --name-status *) Bash(git show --stat *) Bash(git show --name-only *) Bash(git reflog) Bash(git reflog -n *) Bash(git branch --show-current) Bash(git branch -a *) Bash(git branch -r *) Bash(git branch -vv *) Bash(git rev-parse *) Bash(git ls-files *) Bash(git stash list) Bash(git check-ignore *) Bash(git merge-base *) Bash(python3 ~/.claude/hooks/maxfiy-tekshir.py *) WebFetch(domain:git-scm.com) WebFetch(domain:docs.github.com) WebFetch(domain:github.com)
---

# /git-yordam — git muammolarini xavfsiz hal qilish

Argumentlar: $ARGUMENTS

Qoidalar:
- `~/.claude/umumiy/git.md`: branch, commit xabari, merge va Claude bajarmaydigan buyruqlar;
- `~/.claude/umumiy/ish-tartibi.md`: ruxsat, stage, hisobot;
- `~/.claude/umumiy/xavfsizlik.md`, X-01: `.env` git tarixida.

Holatlar: [holatlar.md](holatlar.md). Maxfiy fayl: [env-tarix.md](env-tarix.md).

## Asosiy qoidalar

- **Avval tashxis.** Faqat o'qiydigan buyruqlar ishlatiladi ([holatlar.md](holatlar.md), 0-bo'lim). Holat to'liq tushunilmaguncha hech narsa o'zgartirilmaydi.
- **Har xavfli buyruqdan oldin:**
  1. zaxira branch ochiladi: `git branch zaxira/<holat>-<YYYYMMDD-HHMM>`;
  2. AskUserQuestion bilan ruxsat so'raladi.

  Xavfli buyruqlar: `reset --hard`, `reset --keep`, `rebase`, `cherry-pick`, `commit --amend`, `stash drop`, `clean`, `branch -D`. Ruxsat savolida aniq buyruqlar ro'yxati beriladi. Javob variantlari: "Bajar", "Buyruqlarni o'zim bajaraman", "To'xta".
- **Push qilingan tarix** qayta yozilmaydi. Uning o'rniga `revert` ishlatiladi. Bundan yagona istisno: `.env` tarixini tozalash, u ham faqat foydalanuvchi qarori bilan.
- **Push va force push'ni** skill hech qachon bajarmaydi. Buyruqni foydalanuvchiga beradi. Odatda `--force-with-lease --force-if-includes` ishlatiladi ([holatlar.md](holatlar.md), 5-bo'lim).
- **Hook bloklagan amallar** foydalanuvchiga tayyor buyruq sifatida beriladi: har qanday `push`, `reset --hard`, `branch -D`, `clean -f`, `filter-branch`, `filter-repo`, `update-ref -d`, `stash drop`, `stash clear`, `main` da `commit`, `merge`, `rebase`, `cherry-pick`, `revert` va `am`. Ularda ruxsat savolining javobi faqat "Buyruqlarni o'zim bajaraman" yoki "To'xta". Hook'ni chetlab o'tishga urinilmaydi. `git rm --cached <fayl>` ni hook bloklamaydi: u faylni faqat indeksdan chiqaradi va mazmunini o'qimaydi. Shuning uchun u oddiy ruxsat bilan bajariladi ([env-tarix.md](env-tarix.md), 2-bo'lim).
- `.env` o'qilmaydi va uning qiymatlari chatga chiqarilmaydi.
- **Tarixdagi mazmun ham chiqarilmaydi.** `.env` yoki boshqa maxfiy fayl bo'lishi mumkin bo'lgan commit uchun yalang `git show <hash>`, `git log -p`/`--patch` va ikki commit orasidagi to'liq `git diff` ishlatilmaydi: hook ularni bloklamaydi, chunki buyruqda fayl nomi yo'q. Faqat nomlar: `git show --stat`, `git show --name-only`, `git log --name-only`, `git diff --stat`. `allowed-tools` ham faqat shu shakllarni so'rovsiz bajaradi, qolgani ruxsat so'raydi. Prefiks naqshi `git log --oneline -p` ni ham qamraydi, shuning uchun bu buyruqlarga `-p`, `--patch` va `-U` qo'shilmaydi.

## 1. Holatni aniqlash

- Argumentdagi holat olinadi. Argument bo'lmasa, holat tashxisdan aniqlanadi. Bir nechta holat mos kelsa, AskUserQuestion bilan so'raladi: konflikt, commit'ni ko'chirish, commit'ni bekor qilish, `.env`.
- Holat oddiy so'zlar bilan aytiladi: qaysi branch'da turibmiz, nima tugallanmagan, nima push qilingan.

## 2. Reja

Raqamlangan buyruqlar ro'yxati beriladi:
- har buyruq yonida u nima qilishi yoziladi;
- xavfli buyruqlar ⚠️ bilan belgilanadi;
- natijani qanday tekshirish ko'rsatiladi;
- orqaga qaytish yo'li beriladi (zaxira branch yoki `reflog`).

## 3. Bajarish

- Buyruqlar bittadan bajariladi, har birining natijasi tekshiriladi. Kutilmagan natija chiqsa, to'xtaladi va holat qayta ko'rsatiladi.
- Konflikt yechilsa yoki kod o'zgarsa, lint va testlar ishga tushiriladi (`ish-tartibi.md`, 3-bo'lim).
- `.env` holati faqat [env-tarix.md](env-tarix.md) tartibida hal qilinadi: avval kalitlarni almashtirish, keyin kuzatuvdan chiqarish, oxirida (ixtiyoriy) tarixni tozalash. Push qilinmagan bo'lsa, push'dan oldin lokal tarix tozalanadi (env-tarix.md, 2-bo'lim, 5-band).

## 4. Yakunlash

- Natija ko'rsatiladi: `git log --oneline --graph -10`, `git status`.
- Push kerak bo'lsa, buyruq foydalanuvchiga beriladi va oqibati aytiladi.
- Zaxira branch o'chirilmaydi. Hammasi tekshirilgandan keyin o'chirish buyrug'i foydalanuvchiga beriladi.

## Misol

```text
/git-yordam konflikt
/git-yordam kochir main'ga 2 ta commit qilib qo'ydim
/git-yordam env .env GitHub'ga push bo'lib ketdi
```

## Hisobot

`ish-tartibi.md`, 4-bo'lim. Qo'shimcha:
- zaxira branch nomi;
- foydalanuvchi bajarishi kerak bo'lgan buyruqlar (push, hook bloklagan amallar);
- `.env` holatida almashtirilishi kerak bo'lgan kalitlar ro'yxati, faqat nomlari.
