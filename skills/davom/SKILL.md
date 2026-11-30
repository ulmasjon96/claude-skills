---
name: davom
description: Sessiya boshida loyiha holatini o'qib qisqa xulosa beradi - qayerda qoldik, ochiq ishlar va keyingi qadam (mos skill bilan). docs/HOLAT.md, PROJECT_MAP.md, CHANGELOG.md, AUDIT.md, HODISALAR.md va git (log, status, branch'lar, stash) dan foydalanadi. Hech narsa yozmaydi. Qachon: har sessiya boshida yoki loyihaga tanaffusdan keyin qaytganda.
argument-hint: "[qism, ixtiyoriy]"
disable-model-invocation: true
disallowed-tools: Edit Write NotebookEdit
allowed-tools: Read(~/.claude/umumiy/**) Bash(git status *) Bash(python3 ~/.claude/hooks/git-toza.py *) Bash(git log *) Bash(git branch *) Bash(git rev-parse *) Bash(git stash list *) Bash(git diff *) Bash(git ls-files *) Bash(git for-each-ref *)
---

# /davom — qayerda qoldik

Qism: $ARGUMENTS. Bo'sh bo'lsa, butun loyiha ko'riladi.

**Bu skill faqat o'qiydi:**
- fayl yozilmaydi;
- `git fetch` va boshqa tarmoq buyruqlari ishlatilmaydi, shuning uchun remote bilan farq oxirgi fetch holatiga ko'ra bo'ladi;
- `.env` o'qilmaydi.

Branch va commit qoidalari: `~/.claude/umumiy/git.md`.

## 1. Git

Quyidagilar bajariladi. `<asosiy>`: `git rev-parse --verify -q main` muvaffaqiyatli bo'lsa `main`, aks holda `master`. `master` li repo'da `main` yozilsa, buyruq "malformed object name" bilan yiqiladi.

```bash
git rev-parse --show-toplevel
git status -sb -uno && python3 ~/.claude/hooks/git-toza.py   # branch, ahead/behind; commit qilinmagan fayllar (sandbox placeholder'larisiz)
git log --oneline <asosiy>..HEAD                  # asosiy branch'dan oldindagi commit'lar
git log --no-merges --date=short --format='%h %ad %s' -15
git for-each-ref --no-merged=<asosiy> --format='%(committerdate:short) %(refname:short)' refs/heads/
git stash list
```

Git repo bo'lmasa, bu aytiladi va 2-qadamdagi fayllar o'qiladi.

## 2. Hujjatlar

Bor bo'lganlari o'qiladi:

| Fayl | Nima olinadi |
| --- | --- |
| `docs/HOLAT.md` | Hozirgi holat, jarayonda, ma'lum muammolar, keyingi qadamlar, "Oxirgi yangilanish" sanasi |
| `docs/CHANGELOG.md` | Eng yangi 1–2 sana bo'limi |
| `docs/PROJECT_MAP.md` | Eskirganmi: xaritani oxirgi o'zgartirgan commit `git log -1 --format=%h -- docs/PROJECT_MAP.md`, undan keyingi fayllar `git diff --stat <u>..HEAD -- . ':!docs/'`. "Oxirgi yangilanish" dagi commit bilan solishtirilmaydi: u xaritani yozishdan oldingi HEAD, farq doim bor. Monorepo'da indeks va har `docs/map/<qism>.md` alohida: `git log -1 --format=%h -- docs/map/<qism>.md` dan keyingi `git diff --stat <u>..HEAD -- <qism papkasi>` |
| `docs/AUDIT.md` | Ochiq topilmalar soni daraja bo'yicha. Qator andozada qalin: `**Holat:** ⬜ ochiq`, Grep naqshi `Holat:\*\* ⬜` (`Holat: ⬜` 0 beradi). Daraja topilma ustidagi `## 🔴 Kritik`, `## 🟡 O'rta`, `## 🟢 Past` bo'limidan olinadi (`~/.claude/skills/tahlil/audit-formati.md`) |
| `docs/HODISALAR.md` | Eng yangi yozuvdagi bajarilmagan choralar (`- [ ]`) |
| `docs/TENANT.md` | Ochiq T-topilmalar soni: Grep naqshi `Holat:\*\* ⬜` (`~/.claude/skills/tenant-tekshir/tenant-formati.md`) |
| `docs/TZ.md`, `docs/BAHO.md` | TZ holati (qoralama yoki tasdiqlangan); BAHO bo'lsa, eng yangi bahodagi bosqichlar |

## 3. Ziddiyatlar

Quyidagi holatlar topiladi:
- `HOLAT.md` ni oxirgi o'zgartirgan commit'dan keyin commit'lar bor (`git log --oneline "$(git log -1 --format=%h -- docs/HOLAT.md)"..HEAD`, vaqtsiz sana va `--since` bilan emas), ya'ni hujjat eskirgan;
- commit qilinmagan o'zgarishlar bor;
- `PROJECT_MAP.md` eskirgan;
- merge qilinmagan va 2 haftadan beri o'zgarmagan branch'lar;
- joriy branch nomi yoki oxirgi commit xabarlari (merge commit'larsiz) `git.md` ga mos emas (1–2-bo'limlar: prefiks, `tur(soha): tavsif` yoki `tur: tavsif`, bo'sh xabar);
- `docs/` yo'q yoki `AUDIT.md` yo'q (tayyor loyihada).

## 4. Xulosa

Ko'pi bilan 25 qator, shu tuzilishda:

```text
## Qayerda qoldik
- Branch: feat/quiz-hints (main'dan 3 commit oldinda), commit qilinmagan: 2 fayl
- Oxirgi ish: 2026-11-22 — feat(quiz): maslahatlar tugmasi
- HOLAT.md: <1-2 qator> (yangilangan 2026-11-20, undan keyin 4 commit)

## Ochiq ishlar
- Jarayonda: <...>
- Merge qilinmagan branch'lar: <...>
- AUDIT: 🔴 2 · 🟡 5 ochiq
- Hodisa choralari: 1 ta

## Keyingi qadam
1. <eng muhimi> → /yakunla
2. <...> → /tuzat kritik
```

## 5. Mos skill

| Holat | Taklif |
| --- | --- |
| Commit qilinmagan o'zgarishlar | `/yakunla` |
| AUDIT'da ochiq 🔴 | `/tuzat kritik` |
| Tayyor loyihada `docs/AUDIT.md` yo'q | `/tahlil` (plan mode'da) |
| `docs/` yo'q | `/yangi-loyiha` |
| TZ bor, baho yo'q | `/baho` |
| Hodisa chorasi kod xatosi bo'lsa | `/xato <tavsif>` |
| `HOLAT.md` eskirgan | joriy vazifa oxirida `/yakunla` uni yangilaydi |

Skill'lar faqat taklif qilinadi, ularni siz ishga tushirasiz.

## Misol

```text
/davom
/davom backend
```
