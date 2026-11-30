---
name: backup
description: PostgreSQL va media fayllar uchun shifrlangan avtomatik backup'ni sozlaydi - ochiq kalit bilan shifrlash (maxfiy kalit serverda turmaydi), rclone orqali server tashqarisiga nusxa va tekshiruv, kunlik/haftalik/oylik saqlash muddati, manifest va SHA-256, systemd timer va qulf, heartbeat va Telegram xato xabari, faqat lokal kompyuterda tiklash sinovi skripti. Natija loyihada deploy/backup/ va docs/DEPLOY.md dagi "Backup" bo'limi. Serverga ulanmaydi. Qachon: birinchi deploy'dan oldin yoki keyin, /topshir yoki /xavfsizlik backup yo'qligini ko'rsatganda, oylik tiklash sinovi vaqtida.
argument-hint: "[sozla | sinov] [izoh]"
disable-model-invocation: true
allowed-tools: Read(~/.claude/umumiy/**) Bash(git status *) Bash(git diff *) Bash(git log *) Bash(git branch *) Bash(git switch *) Bash(git add *) Bash(git commit *) Bash(git rev-parse *) Bash(git check-ignore *) Bash(bash -n *) Bash(shellcheck *) Bash(python3 ~/.claude/hooks/maxfiy-tekshir.py *) WebFetch(domain:github.com) WebFetch(domain:rclone.org) WebFetch(domain:restic.readthedocs.io) WebFetch(domain:www.postgresql.org) WebFetch(domain:www.freedesktop.org)
---

# /backup — shifrlangan backup va lokal tiklash sinovi

Argumentlar: $ARGUMENTS. Bo'sh yoki `sozla` — sozlash, `sinov` — lokal tiklash sinovini tayyorlash va natijani yozish.

Qoidalar `~/.claude/umumiy/` da:
- `backup.md`: siyosat, kalitlar, muddat, tiklash sinovi va B-01–B-08 tekshiruvlari;
- `ish-tartibi.md`: branch, commit, hisobot;
- `prod.md`: serverga ulanilmaydi, buyruqlarni foydalanuvchi bajaradi;
- `postgres.md`: qo'lda dump va restore.

Tafsilotlar: [variantlar.md](variantlar.md), [backup-formati.md](backup-formati.md). Andozalar: [andozalar/backup.sh](andozalar/backup.sh), [andozalar/tiklash-sinov.sh](andozalar/tiklash-sinov.sh), [andozalar/backup.env.example](andozalar/backup.env.example), [andozalar/backup.service](andozalar/backup.service), [andozalar/backup.timer](andozalar/backup.timer).

**Maxfiy kalit o'qilmaydi va so'ralmaydi.** Uni foydalanuvchi o'z kompyuterida yaratadi, skill faqat ochiq kalit bilan ishlaydi. `.env` o'qilmaydi.

## 1. Loyiha

- O'qiladi: `docker-compose*.yml` (baza servisi va image versiyasi, media volume yoki papka), `docs/DEPLOY.md`, `.gitignore`, `.env.example`, mavjud backup skriptlari va cron qatorlari.
- Hozirgi holat `backup.md`, 9-bo'lim (B-01–B-08) bo'yicha baholanadi va ko'rsatiladi.
- Mavjud skript yoki unit bo'lsa, ustidan yozilmaydi: farqlar ko'rsatiladi va ruxsat so'raladi.

## 2. Savollar: bitta xabarda

1. Tashqi joy: S3-mos bucket (qaysi provayder), boshqa server yoki bulut disk.
2. Saqlash muddati: standart lokal 7 kun, tashqi 14 kun, 8 hafta, 6 oy.
3. Vaqt: standart 03:30 Toshkent.
4. Media bormi, qayerda.
5. Maxfiy kalit kimda saqlanadi, zaxira kalit kerakmi.
6. Kuzatuv: heartbeat URL (uptime xizmati) va Telegram alert boti bormi (`/monitoring`).

## 3. Variant va rasmiy hujjat

[variantlar.md](variantlar.md), 1-bo'lim bo'yicha tavsiya qilinadi va AskUserQuestion bilan tasdiqlanadi. Tanlangan vositalar hujjati WebFetch bilan o'qiladi (2-bo'lim). O'qilmagan sahifa: `integratsiya.md`, 1-bo'lim.

## 4. Reja va branch

Rejada: fayllar, o'zgaruvchilar nomlari, jadval, muddatlar, kalitlar qayerda turishi, server qadamlari. Tasdiqdan keyin branch: `feat/backup` (`ish-tartibi.md`, 1-bo'lim).

## 5. Fayllar

- `deploy/backup/backup.sh`, `deploy/backup/tiklash-sinov.sh`, `deploy/backup/backup.env.example`, `deploy/backup/<loyiha>-backup.service` va `.timer` andozalardan loyihaga moslab yoziladi: servis nomlari, compose fayli, image versiyasi, media yo'li, `tiklash-sinov.sh` dagi `PROD_BELGI` (serverdagi `/etc/<loyiha>/backup.env`).
- `.gitignore` ga `/backups/` (ildizdan: `internal/backups/` kabi manba papkasi yashirilmasin), `*.dump`, `*.age`, `*.gpg` (`git check-ignore` bilan tekshiriladi).
- `deploy/backup/backup.env.example` andozadan (`andozalar/backup.env.example`), faqat nomlar: `LOYIHA`, `LOYIHA_PAPKA` (`backup.sh` ularsiz ishlamaydi), `BACKUP_DIR`, `BACKUP_AGE_RECIPIENTS`, `MEDIA_DIR`, `RCLONE_REMOTE`, `RCLONE_CONFIG`, `BACKUP_FAQAT_LOKAL`, `RCLONE_PRUNE`, muddatlar, `BACKUP_PING_URL`, `ALERT_BOT_TOKEN`, `ALERT_CHAT_ID`. Serverda u `/etc/<loyiha>/backup.env` ga nusxalanadi (600, root): `backup.service` faqat shu faylni o'qiydi, ilova `.env` idagi qiymatlar, `ALERT_*` ham, backup'ga yetmaydi.
- Ilova `.env.example` ga backup nomlari yozilmaydi. Unga faqat izoh (`# Backup sozlamalari: deploy/backup/backup.env.example → /etc/<loyiha>/backup.env`) va lokal tiklash sinovi uchun `BACKUP_PROD_HOST` qo'shiladi.
- Tekshiruv: `bash -n`, `shellcheck` (o'rnatilgan bo'lsa), skriptlar ruxsati `755`.

## 6. Lokal sinov (ixtiyoriy, ruxsat bilan)

Lokal dev bazasi va **faqat sinov uchun** yaratilgan vaqtinchalik age kalit bilan: `backup.sh` → `tiklash-sinov.sh`. Kalit va natijalar scratch papkada, sinovdan keyin o'chiriladi. `age` yoki Docker bo'lmasa, `⏭️` va o'rnatish usuli ko'rsatiladi. Production kaliti va bazasi ishlatilmaydi.

## 7. Hujjat va commit

- `docs/DEPLOY.md` ga "Backup" bo'limi [backup-formati.md](backup-formati.md) bo'yicha. Keyin `maxfiy-tekshir.py` bilan tekshiriladi.
- `docs/CHANGELOG.md` ga yozuv. Commit ruxsat bilan: `feat(backup): shifrlangan backup va tiklash sinovi`.

## 8. `sinov` rejimi

Tiklash sinovi buyrug'i `backup-formati.md` dagidek tayyorlanadi. Uni foydalanuvchi o'z terminalida ishga tushiradi, chunki maxfiy kalit faqat unda. Natija chatga joylanadi, skill uni tahlil qiladi va ruxsat bilan `docs/DEPLOY.md` dagi "Oxirgi lokal tiklash sinovi" qatorini yangilaydi.

## Misol

```text
/backup
/backup sinov
```

## Hisobot

`ish-tartibi.md`, 4-bo'lim. Qo'shimcha:
- B-01–B-08 bo'yicha OLDIN va KEYIN holat;
- foydalanuvchi bajaradigan ishlar: kalit juftligi (`variantlar.md`, 3-bo'lim), `sudo rclone config --config /etc/<loyiha>/rclone.conf` va bucket lifecycle, serverdagi o'rnatish qadamlari, birinchi lokal tiklash sinovi va unga kerakli lokal `rclone config` (serverdagi bilan bir xil remote nomi, faqat o'qish huquqli kalit);
- `/monitoring` taklifi, agar heartbeat yoki xato xabari sozlanmagan bo'lsa.
