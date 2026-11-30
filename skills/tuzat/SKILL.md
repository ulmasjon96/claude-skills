---
name: tuzat
description: docs/AUDIT.md dan tanlangan xatolarni guruh-guruh qilib tuzatadi. Har bir guruhdan keyin lint va testlar ishga tushiriladi, so'ng commit qilinadi. Qachon: /tahlil docs/AUDIT.md ni yozgandan keyin, tanlangan topilmalarni tuzatish uchun.
argument-hint: "[A-001 A-002 ... | kritik | o'rta | past | hammasi]"
disable-model-invocation: true
allowed-tools: Bash(git status *) Bash(python3 ~/.claude/hooks/git-toza.py *) Bash(git diff *) Bash(git log *) Bash(git branch *) Bash(git switch *) Bash(git add *) Bash(git commit *) Bash(git rev-parse *)
---

# /tuzat — audit xatolarini tuzatish

Tanlov: $ARGUMENTS

Commit qoidasi: `~/.claude/umumiy/ish-tartibi.md`, 2-bo'lim (commit faqat ruxsat bilan). Bu skill'da ruxsat ikki joyda olinadi: audit fayllari commit'i (1-bo'lim) va guruhlar tasdig'i (2-bo'lim). Guruhlar tasdig'i har guruh commit'iga va yakuniy `docs(audit)` commit'iga ruxsat hisoblanadi, bu savolda aniq aytiladi.

## 1. Tayyorgarlik

- `docs/AUDIT.md` ni o'qi. Fayl yo'q bo'lsa, "Avval `/tahlil` ni ishga tushiring" deb ayt va to'xta.
- Tanlovni aniqla:
  - ID'lar, masalan `A-001`;
  - daraja: `kritik` = 🔴, `o'rta` = 🟡, `past` = 🟢;
  - `hammasi`.
- Faqat `⬜ ochiq` holatdagi topilmalar olinadi. Tanlov bo'sh yoki noaniq bo'lsa, AskUserQuestion bilan so'ra.
- `python3 ~/.claude/hooks/git-toza.py` ni tekshir (sandbox placeholder'larisiz `git status --short`). `docs/AUDIT.md` va eski `docs/AUDIT-*.md` fayllaridan boshqa o'zgarish bo'lmasligi kerak. Boshqa o'zgarish bo'lsa, uni ko'rsat va to'xta.
- `git branch --show-current` bilan joriy branch'ni tekshir:
  - `main` yoki `master` da bo'lsang, yangi branch och: `git switch -c fix/audit-YYYY-MM-DD`. Shu nom band bo'lsa, oxiriga `-2` qo'sh;
  - boshqa branch'da bo'lsang, shu branch'da davom etishni so'ra.
- Audit fayllari commit qilinmagan bo'lsa (`/tahlil` ularni faqat yozadi): `docs/AUDIT.md`, `docs/AUDIT-inventar.md` (`/tahlil qolgan` unga tayanadi) va arxivlar `docs/AUDIT-*.md`. Ularni ko'rsat va AskUserQuestion bilan so'ra: "Audit fayllarini shu branch'da commit qilaymi?" Ha bo'lsa, birinchi commit: `docs(audit): audit natijasi`. Yo'q bo'lsa, ular 4-bo'limdagi `docs(audit)` commit'iga qo'shiladi.
- Lint va test buyruqlarini loyiha `CLAUDE.md` faylidan va u import qilgan shablondan ol. Testlar umuman bo'lmasa, buni ayt va testsiz davom etishga ruxsat so'ra. Birinchi test chaqiruvidan oldin test bazasi ajratilganini tekshir: `~/.claude/umumiy/testlar.md`, 6-bo'lim.

## 2. Guruhlash

- Tanlangan xatolarni guruhlarga bo'l. Bir guruhdagi xatolar bitta fayl yoki modulga yoki bitta muammo turiga tegishli bo'lsin. Guruhda ko'pi bilan 5 ta xato. 🔴 guruhlar birinchi bajariladi.
- Guruhlar ro'yxatini ko'rsat: har birida ID'lar va o'zgaradigan fayllar. Keyin AskUserQuestion bilan tasdiq so'ra. Savolda yoz: "Tasdiqlasangiz, har muvaffaqiyatli guruh alohida commit qilinadi, oxirida AUDIT holati ham commit qilinadi. Push va merge qilinmaydi." Tasdiqsiz boshlama.

## 3. Har bir guruh uchun

1. **Test:** xato bug bo'lsa, avval uni takrorlaydigan test yoz va test yiqilishini ko'rsat. Test yozib bo'lmasa (masalan, konfiguratsiya yoki hujjat), sababini hisobotga yoz.
2. **Tuzatish:** faqat shu xatolarga tegishli kodni o'zgartir. Aloqasiz refaktor qilma. Yangi kutubxona kerak bo'lsa, to'xta va ruxsat so'ra.
3. **Tekshiruv:** lint va testlarni ishga tushir.
4. **Commit:** hammasi o'tsa, faqat shu guruh fayllarini stage qil (`git add <fayllar>`, `git add -A` ishlatma) va commit qil. Sarlavha ≤72 belgi (`~/.claude/umumiy/git.md`, 2-bo'lim): `fix(audit): A-001, A-002 — <qisqa tavsif>`. ID'lar va tavsif sig'masa, sarlavhada oraliq (`A-001…A-005`) va qisqa tavsif, bo'sh qatordan keyin tanada har xato uchun bitta band (nima va nega).
5. **Muvaffaqiyatsizlik:** ikki urinishda ham tuzatib bo'lmasa, commit qilma. O'zgarishlarni ishchi daraxtda qoldir, vaziyatni tushuntir va keyingi qadamni so'ra.

## 4. Yakunlash

- `docs/AUDIT.md` ni yangila:
  - tuzatilgan har bir ID uchun: `**Holat:** ✅ tuzatildi (<commit>, YYYY-MM-DD)`;
  - "Tuzatishlar tarixi" bo'limiga yangi yozuv, eng yangisi tepada: sana, branch, guruhlar va commit'lar. Yozuv sarlavhasi aynan ``### YYYY-MM-DD · `<branch>` · <daraja va guruhlar yoki ID'lar>``, ro'yxat bandi emas: `/tahlil qolgan` nazorati shu `### ` sarlavhalarni sanaydi (`~/.claude/skills/tahlil/audit-formati.md`, "Tuzatishlar tarixi").
- `docs/CHANGELOG.md` bo'lsa, unga yangi yozuv qo'sh: `### Tuzatildi` ostida ID'lar bilan. Eski yozuvlarga tegma.
- Bu ikki faylni alohida commit qil: `docs(audit): tuzatish holati yangilandi`. Commit qilinmagan `docs/AUDIT-inventar.md` va `docs/AUDIT-*.md` arxivlari bo'lsa, ular ham shu commit'ga kiradi: aks holda inventar boshqa mashinada yo'q bo'ladi va toza `git status` talab qiladigan skill'lar to'xtaydi.
- Push qilma va `main` ga merge qilma.

## 5. Hisobot

1. **Nima o'zgardi:** guruhlar va commit'lar (hash va xabar).
2. **Nimani tekshirish kerak:** qo'lda sinash qadamlari.
3. **Qanday xavflar bor:** tuzatilmay qolgan xatolar va o'zgarish ta'sir qilgan joylar.
4. **Keyingi qadam:** branch'ni ko'rib chiqing va `main` ga o'zingiz merge qiling.

## Misol

```text
/tuzat kritik          # barcha 🔴 topilmalar
/tuzat A-001 A-004     # tanlangan ID'lar
/tuzat hammasi         # barcha ochiq topilmalar
```
