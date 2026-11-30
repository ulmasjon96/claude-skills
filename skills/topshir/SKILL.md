---
name: topshir
description: Loyihani mijozga topshirishdan oldin oxirgi tekshiruvni o'tkazadi (git, lint va testlar, README, .env.example, maxfiy ma'lumotlar, xavfsizlik, baza, kod sifati, bog'liqliklar, frontend, deploy) va natijani 🔴/🟡/🟢 bilan ko'rsatadi. Ruxsat bilan docs/TOPSHIRISH.md, docs/ADMIN.md va docs/BACKUP.md ni rus tilida yozadi va Kwork xabarini taklif qiladi. Qachon: buyurtmani mijozga topshirishdan oldin.
argument-hint: "[buyurtma haqida izoh, ixtiyoriy]"
disable-model-invocation: true
disallowed-tools: Edit NotebookEdit
allowed-tools: Read(~/.claude/umumiy/**) Bash(git status *) Bash(python3 ~/.claude/hooks/git-toza.py *) Bash(git diff *) Bash(git log *) Bash(git branch *) Bash(git switch *) Bash(git add *) Bash(git commit *) Bash(git rev-parse *) Bash(git ls-files *) Bash(git grep *) Bash(git check-ignore *) Bash(python3 ~/.claude/hooks/maxfiy-tekshir.py *) Bash(command -v gitleaks) Bash(gitleaks git *) Bash(gitleaks detect *)
---

# /topshir — mijozga topshirish

Izoh: $ARGUMENTS

Bu skill loyihani mijozga topshirishdan oldin oxirgi marta tekshiradi.
- 1–2-qadamlar faqat o'qiydi. Istisno: testlar, faqat ruxsat bilan va lokal test bazasida (`tekshiruvlar.md`, 1.2).
- Yoziladigan fayllar faqat `docs/TOPSHIRISH.md`, `docs/ADMIN.md` va `docs/BACKUP.md`, ular ham ruxsatdan keyin.
- Kod, konfiguratsiya va bog'liqliklar o'zgarmaydi, topilmalar tuzatilmaydi.

Til: natija va savollar foydalanuvchiga o'zbek tilida, hujjatlar va mijozga xabar rus tilida.

## 1. Tekshiruv

- O'qi: loyiha `CLAUDE.md`, u import qilgan shablon, `README*`, `docs/` (jumladan `PROJECT_MAP.md`), manifest fayllar. Loyiha turini aniqla: `sayt`, `tg-bot`, `web-app`, `node` yoki aralash.
- Git repo bo'lmasa, bu 🔴. Qolgan tekshiruvlarni Glob va Read bilan bajar.
- [tekshiruvlar.md](tekshiruvlar.md) dagi 1.1–1.13-tekshiruvlarni ketma-ket bajar. Unda umumiy qoidalar `~/.claude/umumiy/` dagi fayllarga havola qilingan: `ish-tartibi.md`, `fayllararo.md`, `xavfsizlik.md`, `frontend.md` va `postgres.md`.
- Loyihaga tegishli bo'lmagan tekshiruv (masalan, botda 1.12) `➖ tegishli emas` deb belgilanadi.

## 2. Natija

- Har bir tekshiruv (1.1–1.13) uchun bitta qator yoz: `✅` o'tdi, 🔴, 🟡, 🟢, `⏭️` tekshirilmadi (sababi bilan) yoki `➖`.
- Keyin topilmalarni yoz: avval 🔴, keyin 🟡, keyin 🟢.

  ```text
  ### <🔴|🟡|🟢> <qisqa sarlavha>
  - Joy: <fayl:qator yoki buyruq>
  - Sabab: <1-2 jumla>
  - Yechim: <aniq taklif>
  ```

- Keyin `🖐 Qo'lda tasdiqlash kerak` ro'yxatini yoz.
- Oxirida bitta qator: `Jami: 🔴 N · 🟡 N · 🟢 N · 🖐 N`.
- **Git tarixida maxfiy ma'lumot bo'lsa** ([tekshiruvlar.md](tekshiruvlar.md), 1.5): topshirish to'xtaydi, "Baribir davom et" taklif qilinmaydi. Tozalash yo'lini ko'rsat (`/git-yordam env`: avval kalitni almashtirish, keyin tarixni tozalash va force push, ularni foydalanuvchi bajaradi) va shu yerda tugat. Tarixni o'zing o'zgartirma. Foydalanuvchi topilma soxta (test qiymati) ekanini aniq aytsagina davom et.
- **Boshqa 🔴 bo'lsa,** to'xta va AskUserQuestion bilan so'ra: "To'xta, avval tuzataman (tavsiya etiladi)" yoki "Baribir davom et". "To'xta" tanlansa, tuzatishlar alohida branch'da qilinishini eslat va shu yerda tugat. Hech narsani o'zing tuzatma.
- **🔴 bo'lmasa yoki "Baribir davom et" tanlansa:**
  - avval "Известные ограничения" bo'limiga kiradigan bandlarni ko'rsat;
  - keyin AskUserQuestion bilan so'ra (multiSelect): "Qaysi hujjatlarni yozay?" Variantlar: `docs/TOPSHIRISH.md`, `docs/ADMIN.md`, `docs/BACKUP.md`, "Hech qaysi". Mavjud fayllarni savolda ko'rsat;
  - cheklovlar ro'yxatini o'zgartirmoqchi bo'lsa, foydalanuvchi "Other" orqali yozadi.

## 3. Hujjatlar

- Faqat tanlangan hujjatlarni rus tilida yoz. Tuzilishi va qoidalari: [topshirish-formati.md](topshirish-formati.md). Kerak bo'lsa `docs/` papkasini yarat.
- **Manbalar:**
  - tavsif va stek: `CLAUDE.md`, shablon, `README`, `docs/ARXITEKTURA.md`, `docs/PROJECT_MAP.md`;
  - buyruqlar: `README` va shablonning "Buyruqlar" bo'limi;
  - o'zgaruvchilar: `.env.example` dagi nomlar va izohlar;
  - deploy: `README`, `docs/DEPLOY.md`;
  - nima qilingani: `docs/CHANGELOG.md`. U yo'q bo'lsa, `git log --oneline` dan qisqa ro'yxat tuz va buni foydalanuvchiga ayt;
  - admin funksiyalari: koddagi admin route'lar, bot admin komandalari, `ADMIN_IDS`, rollar;
  - backup: `docs/DEPLOY.md` dagi "Backup" bo'limi va `deploy/backup/` (`/backup` natijasi), ular bo'lmasa `docker-compose*.yml` va `~/.claude/umumiy/backup.md`.
- Manbada yo'q ma'lumotni to'qib chiqarma. Uning o'rniga «Не настроено» yoki «Не указано» yoz.
- Yozib bo'lgach, har bir hujjatni tekshir:
  - `python3 ~/.claude/hooks/maxfiy-tekshir.py <fayl>`. Chiqish kodi 1 bo'lsa (topilma bor), hujjatni Write bilan qayta yoz. 2 bo'lsa (tekshirib bo'lmadi), hujjat tekshirilgan hisoblanmaydi: uni ⏭️ bilan belgila va sababini ayt;
  - server manzili: `grep -nE '([0-9]{1,3}\.){3}[0-9]{1,3}|(ssh|scp|rsync) .*@|[A-Za-z0-9._-]+@[A-Za-z0-9.-]+:' <fayllar>`. maxfiy-tekshir IP va `user@host` ni topmaydi. `127.0.0.1`, `0.0.0.0` va `localhost` dan boshqa har topilgan IP, host va server foydalanuvchisi `<SERVER>` bilan almashtiriladi.

## 4. Mijozga xabar

- Kwork chati uchun qisqa xabarni rus tilida tayyorla, qoidalari [topshirish-formati.md](topshirish-formati.md) da.
- Xabarni `text` blokida ko'rsat, faylga yozma. Argumentdagi izohni (buyurtma nomi, mijoz ismi) hisobga ol.
- Faqat yozilgan hujjatlarga havola qil.

## 5. Commit

- Hech qaysi hujjat yozilmagan bo'lsa, bu qadamni o'tkazib yubor.
- Branch: `main` yoki `master` da bo'lsang, `git switch -c docs/topshirish` (nom band bo'lsa, `-2`). Boshqa branch'da bo'lsang, AskUserQuestion bilan so'ra: "Shu branch'da davom et" yoki "`docs/topshirish` ni och".
- Xabar: `docs(topshirish): mijozga topshirish hujjatlari`. AskUserQuestion bilan so'ra: "Ha", "Xabarni o'zgartiraman", "Hozir commit qilma".
- Faqat yozilgan hujjatlarni nomi bilan stage qil va commit qil. Push va `main` ga merge qilma.

## 6. Hisobot

1. **Nima o'zgardi:** yozilgan hujjatlar, branch va commit hash.
2. **Nimani tekshirish kerak:** hujjatlarni o'qing, buyruqlarni toza papkada sinang, 🖐 bandlarini tasdiqlang, xabarni Kwork'ga yuborishdan oldin tahrirlang.
3. **Qanday xavflar bor:** qolgan 🔴 va 🟡, tekshirilmagan qismlar.
4. **Keyingi qadam:** `main` ga merge va push'ni o'zingiz bajarasiz.

## Misol

```text
/topshir dokon-bot, mijoz Aziz
```
