---
name: hodisa
description: Production yiqilganda qadam-baqadam yo'riqnoma - holatni aniqlash buyruqlari (siz serverda bajarasiz), ta'sirni kamaytirish, rollback (oldingi image yoki commit), kerak bo'lsa bazani tiklash (postgres.md), mijozga rus tilida xabar. Keyin ruxsat bilan docs/HODISALAR.md ga aybdor qidirmasdan tahlil yozadi. Serverga o'zi ulanmaydi. Qachon: sayt, bot yoki API ishlamay qolganda yoki xatolar keskin ko'payganda.
argument-hint: "[alomat, masalan: sayt 502 qaytaryapti]"
disable-model-invocation: true
allowed-tools: Read(~/.claude/umumiy/**) Read(~/.claude/skills/deploy/**) Read(~/.claude/skills/backup/**) Bash(git status *) Bash(git diff *) Bash(git log *) Bash(git branch *) Bash(git switch *) Bash(git add *) Bash(git commit *) Bash(git rev-parse *) Bash(git grep *) Bash(python3 ~/.claude/hooks/maxfiy-tekshir.py *)
---

# /hodisa — production yiqilganda

Alomat: $ARGUMENTS

Qoidalar `~/.claude/umumiy/` da:
- `prod.md`: serverga ulanilmaydi, buyruqlarni siz bajarasiz, maxfiylik;
- `postgres.md` va `backup.md`: backup va restore;
- `mijoz-xabar.md`: mijozga xabar;
- `ish-tartibi.md`: commit va hisobot.

Deploy tartibi va rollback: loyihadagi `docs/DEPLOY.md` (format: `~/.claude/skills/deploy/deploy-formati.md`). Triage, `HODISALAR.md` va xabar andozalari: [hodisalar-formati.md](hodisalar-formati.md).

**Tartib: avval ta'sirni kamaytirish, keyin sabab.** Har bir voqea vaqti bilan yozib boriladi: keyin vaqt chizig'iga kerak bo'ladi.

## 1. Alomat va kontekst

- Aniqlanadi: nima ishlamayapti, qachondan beri, kimga ta'sir qiladi, oxirgi deploy yoki o'zgarish qachon bo'lgan.
- O'qiladi: `docs/DEPLOY.md`, `docs/MONITORING.md`, `docker-compose.prod.yml`, `git log --oneline -10`.
- Umumiy serverda (FirstByte) boshqa loyihalarga tegilmaydi (`prod.md`, 1-bo'lim).

## 2. Holatni aniqlash

- `prod.md`, 2-bo'limdagi faqat o'qiydigan buyruqlar loyiha nomlari bilan beriladi. Ularni siz bajarasiz va natijani joylaysiz.
- Natija `hodisalar-formati.md`, 1-bo'limdagi triage jadvali bo'yicha tahlil qilinadi. Log ko'p bo'lsa, `/log` qoidalari bilan guruhlanadi.
- Gipoteza va uni tekshiradigan keyingi buyruq beriladi. Bu sabab aniqlanmaguncha takrorlanadi.

## 3. Ta'sirni kamaytirish: qaror

Variantlar AskUserQuestion bilan taklif qilinadi. Tavsiya birinchi turadi, har biri ⚠️ buyruqlar bilan:

1. **Rollback:** muammo oxirgi deploy'dan keyin boshlangan bo'lsa (4-qadam).
2. **Servisni qayta ishga tushirish:** vaqtinchalik choralar, sabab baribir aniqlanadi.
3. **Konfiguratsiyani tuzatish:** disk to'lgan (faqat shu loyihaning eski log va backup'lari, global tozalash emas), SSL muddati, `.env` dagi xato. `.env` ni siz tuzatasiz.
4. **Bazani tiklash:** faqat ma'lumot buzilgan yoki yo'qolgan bo'lsa, eng oxirgi chora (5-qadam).

Holatni o'zgartiradigan har bir buyruqdan oldin uning ta'siri aytiladi va tasdiq kutiladi.

## 4. Rollback

- **Migratsiya o'zgargan bo'lsa, kod qaytarilishidan oldin:** backup olinadi (`postgres.md`, 1-bo'lim), so'ng yangi kod turganida `downgrade <oldingi revision>` qilinadi. Eski kodda yangi migratsiya fayli yo'q va uni qaytarib bo'lmaydi. `downgrade` ishlamasa, 5-qadamga o'tiladi.
- Keyin `docs/DEPLOY.md` dagi "Rollback" bo'limi bo'yicha:
  - `IMAGE_TAG` ishlatilsa (u `.env` da, `deploy-formati.md`), oldingi teg `.env` ga yoziladi (`sed -i 's/^IMAGE_TAG=.*/IMAGE_TAG=<oldingi>/' .env`), keyin `docker compose -f docker-compose.prod.yml up -d --no-build`. Teg faqat buyruq oldida berilsa, keyingi `up -d` (masalan, 3-qadamdagi `.env` tuzatishidan keyin) boshqa image'ga qaytaradi;
  - aks holda `git checkout <oldingi commit>` va qayta build.
- Keyin tekshiruv: health, asosiy oqim va 15 daqiqa davomida loglar.

## 5. Bazani tiklash

- Avval joriy holatning backup'i olinadi, hatto u buzilgan bo'lsa ham.
- Tanlangan backup avval lokal kompyuterda tekshiriladi (`backup.md`, 7–8-bo'limlar). Production serverda sinov bazasi yaratilmaydi.
- Asosiy bazaga `pg_restore --clean` faqat ilova to'xtatilgan holda va ikkinchi aniq tasdiqdan keyin bajariladi. Backup shifrlangan bo'lsa (`/backup`), tiklash `~/.claude/skills/backup/backup-formati.md` dagi "Production'da tiklash" andozasi bo'yicha: shifr lokal kompyuterda ochiladi, maxfiy kalit serverga ko'chirilmaydi, ochiq dump serverda qolmaydi.
- Backup vaqtidan keyingi ma'lumot yo'qoladi. Bu mijozga xabarda aytiladi.

## 6. Mijozga xabar

- Rus tilida, `text` blokida (`hodisalar-formati.md`, 3-bo'lim):
  - boshida: muammo ma'lum, ustida ishlanyapti;
  - oxirida: tiklandi, nima bo'lgani va oldini olish chorasi.
- Sabab aniq bo'lmaguncha taxminiy sabab aytilmaydi.

## 7. Keyin: tahlil

- AskUserQuestion bilan so'ra: "`docs/HODISALAR.md` ga yozaymi?"
- Yozuv `hodisalar-formati.md`, 2-bo'lim bo'yicha, eng yangisi tepada. Eski yozuvlar o'zgarmaydi. Keyin fayl `maxfiy-tekshir.py` bilan tekshiriladi.
- Choralar:
  - kod xatosi bo'lsa, `/xato <tavsif>`;
  - kech bilingan bo'lsa, `/monitoring`;
  - deploy jarayonidagi kamchilik bo'lsa, `/deploy`.
- `docs/HOLAT.md` dagi "Ma'lum muammolar" yangilanadi.
- Commit ruxsat bilan, `docs/hodisa-<sana>` branch'ida: `docs(hodisa): <sana> <qisqa sarlavha>`.

## Misol

```text
/hodisa sayt 502 qaytaryapti, 10 daqiqa oldin deploy qilingan
/hodisa bot javob bermayapti
```

## Hisobot

`ish-tartibi.md`, 4-bo'lim. Qo'shimcha:
- vaqt chizig'i va hozirgi holat;
- bajarilgan buyruqlar (siz bajargan) va qolgan choralar;
- mijozga yuborilgan yoki yuboriladigan xabar.
