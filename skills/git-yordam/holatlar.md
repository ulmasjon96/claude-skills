# Git holatlari: tashxis, zaxira, qadamlar

Rasmiy hujjat: https://git-scm.com/docs (har buyruq sahifasi, masalan `git-reset`, `git-rebase`). Bayroqning ma'nosi shubhali bo'lsa, o'qiladi.

## 0. Har holatda

1. **Tashxis.** Faqat o'qiydigan buyruqlar bilan:

   ```bash
   git status
   git branch --show-current
   git log --oneline --graph --decorate -15 --all
   git reflog -15
   ```

   Tugallanmagan merge, rebase yoki cherry-pick bo'lsa, `git status` buni birinchi qatorlarda aytadi.
2. **Push qilinganmi:** `git status -sb` (ahead/behind) va `git branch -r --contains <hash>`. Push qilingan commit'ning tarixi qayta yozilmaydi: `reset` va `rebase` o'rniga `revert` ishlatiladi.
3. **Zaxira:** `git branch zaxira/<holat>-<YYYYMMDD-HHMM>`. Commit qilinmagan o'zgarishlar bo'lsa, ruxsat bilan `git stash push -m "zaxira <sana>"`.
4. **Ruxsat:** aniq buyruqlar ro'yxati ⚠️ belgisi bilan ko'rsatiladi.
5. **Tekshiruv:** `git log --oneline --graph -10`, `git status`. Kod o'zgargan bo'lsa (konflikt), lint va testlar ham ishga tushiriladi.

**Xavfsizlik to'ri.** `git reflog` HEAD ning oxirgi holatlarini saqlaydi. Noto'g'ri `reset` dan keyin commit'ni `git branch tiklash <hash>` bilan qaytarish mumkin. Commit qilinmagan va stash'ga olinmagan o'zgarish esa `reset --hard` dan keyin qaytmaydi.

**Hook cheklovi.** `pre-himoya` `main` va `master` da `commit`, `merge`, `rebase`, `cherry-pick`, `revert` va `am` ni bloklaydi. Istalgan branch'da har qanday `push`, `reset --hard`, `branch -D`, `clean -f`, `stash drop`, `stash clear`, `filter-branch` va `update-ref -d` ni ham bloklaydi. Bunday amallarni foydalanuvchi o'z terminalida bajaradi, skill unga buyruqlarni tayyorlab beradi. Ro'yxat: `~/.claude/umumiy/git.md`, 7-bo'lim.

## 1. Konflikt (merge, rebase yoki cherry-pick)

1. Konfliktli fayllar ro'yxati: `git diff --name-only --diff-filter=U`.
2. Har bir faylda ikkala tomon o'qiladi: `git show :2:<fayl>` (joriy branch) va `git show :3:<fayl>` (qo'shilayotgan). Qaysi amal ketayotgani: `git rev-parse -q --verify MERGE_HEAD`, `REBASE_HEAD` yoki `CHERRY_PICK_HEAD` (qaysi biri bor bo'lsa). Ikkala tomon nimani o'zgartirmoqchi bo'lganini bilish uchun:
   - merge: `git log --oneline --left-right HEAD...MERGE_HEAD -- <fayl>`;
   - rebase va cherry-pick: qo'llanayotgan commit `git show --stat REBASE_HEAD` (yoki `CHERRY_PICK_HEAD`) va uning shu fayldagi o'zgarishi `git show REBASE_HEAD -- <fayl>`.
   - ⚠️ Rebase paytida "ours" va "theirs" o'rni almashadi: `:2:` rebase qilinayotgan asos, `:3:` sizning commit'ingiz.
3. Har fayl uchun yechim taklif qilinadi va sababi aytiladi. Ikkala tomonning mazmuni saqlanadi, birortasi indamay tashlab yuborilmaydi.
   - **Lock fayllar** (`uv.lock`, `package-lock.json`) qo'lda birlashtirilmaydi. Manifest birlashtiriladi, keyin lock qayta yaratiladi (`uv lock`, `npm install`).
   - **Migratsiyalar.** Ikki head bo'lsa, loyiha vositasining birlashtirish migratsiyasi yaratiladi. Alembic'da bu merge revision, Django'da `makemigrations --merge`. Mavjud migratsiya fayllari tahrirlanmaydi.
4. Foydalanuvchi tasdiqlaydi → fayllar tahrirlanadi → `git add <fayl>` → lint va testlar.
5. Davom ettirish (ruxsat bilan): `git merge --continue`, `git rebase --continue` yoki `git cherry-pick --continue`.
   - Bekor qilish yo'li ham ko'rsatiladi: `git merge --abort`, `git rebase --abort` yoki `git cherry-pick --abort`.

## 2. Commit noto'g'ri branch'da

| Vaziyat | Qadamlar (zaxiradan keyin) |
| --- | --- |
| Commit `main` da, push qilinmagan | `git branch <tur>/<nom>` (commit'lar yangi branch'da qoladi) → `git reset --keep <origin/main yoki HEAD~N>` → `git switch <tur>/<nom>` |
| Commit boshqa feature branch'da, push qilinmagan | `git switch <to'g'ri branch>` → `git cherry-pick <hash>` → `git switch <noto'g'ri branch>` → `git reset --keep HEAD~1` |
| Commit push qilingan | Tarix o'zgartirilmaydi: to'g'ri branch'ga `cherry-pick`, noto'g'ri branch'da `git revert <hash>` |

- `reset --keep` `--hard` dan xavfsizroq: commit qilinmagan o'zgarishlar saqlanadi, to'qnashuv bo'lsa amal to'xtaydi.
- Hook `reset --keep` va `--soft` ni bloklamaydi, `reset --hard` ni esa istalgan branch'da bloklaydi. `main` da `cherry-pick` va `revert` ham bloklanadi. Bu qadamlarni foydalanuvchi bajaradi.

## 3. Oxirgi commit'ni bekor qilish

| Maqsad | Push qilinmagan | Push qilingan |
| --- | --- | --- |
| Faqat xabarni tuzatish | `git commit --amend` | O'zgartirilmaydi. Keyingi commit'da tushuntiriladi |
| Commit'ni olib tashlash, o'zgarishlar staged qolsin | `git reset --soft HEAD~1` | `git revert <hash>` |
| Commit'ni ham, o'zgarishlarni ham olib tashlash | ⚠️ `git reset --hard HEAD~1`, faqat zaxira branch'dan keyin, foydalanuvchi bajaradi | `git revert <hash>` |
| Merge commit'ni bekor qilish | `git reset --keep HEAD~1` | `git revert -m 1 <hash>`, avval `-m` ning ma'nosi foydalanuvchiga tushuntiriladi |

- Ko'p hollarda standart tanlov `--soft`: hech narsa yo'qolmaydi.
- `.env` yoki maxfiy fayl commit qilingan bo'lsa, bu jadval ishlatilmaydi: SKILL.md dagi maxfiy fayl tartibiga o'ting. Push qilinmagan bo'lsa ham amend va reset shu yerdan emas, `env-tarix.md`, 2-bo'lim, 5-band tartibida (avval kuzatuvdan chiqarish, keyin tekshiruv) beriladi.

## 4. Boshqa holatlar

- **Yo'qolgan commit:** `git reflog` → `git branch tiklash <hash>`.
- **Detached HEAD:** `git switch -c <tur>/<nom>` bilan ish branch'da saqlanadi.
- **Stash:** `git stash list`, avval `git stash show --stat stash@{N}`. Mazmun (`git stash show -p stash@{N}`) faqat ro'yxatda `.env` yoki boshqa maxfiy fayl yo'qligi ko'rilgandan keyin (SKILL.md, "Tarixdagi mazmun"). `git stash drop` ni hook bloklaydi: Claude buyruqni foydalanuvchiga beradi, uni foydalanuvchi o'z terminalida bajaradi.
- **`git clean`:** Claude faqat `-n` (dry-run) bilan nima o'chishini ko'rsatadi. `git clean -f` va `rm -rf` ni hook bloklaydi, ularni foydalanuvchi bajaradi.

## 5. Push

- Tarixi o'zgargan branch'ni foydalanuvchi o'zi push qiladi: `git push --force-with-lease --force-if-includes origin <branch>`. Kutilgan qiymatsiz `--force-with-lease` remote-tracking ref'ga tayanadi: fonda `git fetch` bo'lgan bo'lsa (IDE), u boshqa birovning commit'larini oddiy `--force` kabi o'chirib yuboradi. `--force-if-includes` (git 2.30+) remote'dagi commit'lar lokal branch'ga kirganini ham tekshiradi. Aniqroq shakl: `--force-with-lease=<branch>:<kutilgan hash>`. Oddiy `--force` tavsiya qilinmaydi.
- `main` ga force push tavsiya qilinmaydi. Zarur bo'lsa (masalan, maxfiy fayl tarixini tozalash), oqibatlari yoziladi: hamkorlar qayta klonlashi kerak bo'ladi.
- Zaxira branch'lar ish tekshirilgandan keyin o'chiriladi. Buyruqni foydalanuvchi bajaradi: `git branch -D zaxira/<...>`.
