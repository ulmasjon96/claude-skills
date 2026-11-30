# Backup variantlari

Siyosat (nima, qanchalik, qayerda): `~/.claude/umumiy/backup.md`. Bu faylda vositalar tanlovi va ularning rasmiy manbalari. Buyruq va parametrlar har gal shu manbalardan tekshiriladi.

## 1. Tanlov

| Variant | Shifrlash | Tashqi joy | Qachon | Kamchiligi |
| --- | --- | --- | --- | --- |
| **A. age + rclone** (standart) | ochiq kalit: server faqat shifrlaydi | rclone qo'llaydigan har qanday joy | ko'p loyihalar uchun | to'liq nusxa har kuni: katta bazada joy ko'p ketadi |
| B. gpg + rclone | ochiq kalit (gpg) | rclone | serverga age o'rnatib bo'lmasa, gpg esa bor | kalit boshqaruvi murakkabroq |
| C. restic | repo paroli bilan (simmetrik) | restic qo'llaydigan joylar | katta baza yoki ko'p media: dedup va o'zining `forget --prune`, `check` buyruqlari | parol serverda turadi: buzilgan server backup'larni o'qiy oladi. `backup.md`, 2-bo'lim talabiga to'liq mos emas, bu foydalanuvchiga aytiladi |

Tanlov AskUserQuestion bilan, tavsiya birinchi turadi. Andozalar A varianti uchun yozilgan. B tanlansa, `age -R` o'rniga `gpg --encrypt --recipient`, `age -d -i` o'rniga `gpg --decrypt` qo'yiladi.

## 2. Rasmiy manbalar

| Vosita | Manba | Nimani o'qish kerak |
| --- | --- | --- |
| age | https://github.com/FiloSottile/age | o'rnatish, `age-keygen`, `-R` (ochiq kalitlar fayli), `-d -i` |
| rclone | https://rclone.org/docs/, https://rclone.org/commands/ | `rclone config` (remote yaratish), `listremotes`, `copy`, `check`, `delete --min-age`, `rmdirs`; tanlangan provayder sahifasi va uning lifecycle qoidalari |
| restic | https://restic.readthedocs.io/ | `init`, `backup`, `forget --prune`, `check`, `restore` |
| gpg | https://www.gnupg.org/documentation/ | `--encrypt --recipient`, ochiq kalitni import qilish |
| PostgreSQL | https://www.postgresql.org/docs/current/app-pgdump.html, https://www.postgresql.org/docs/current/app-pgrestore.html | `-Fc`, stdin'dan `pg_restore`, `--no-owner`, `--exit-on-error` |
| systemd timer | https://www.freedesktop.org/software/systemd/man/latest/systemd.timer.html | `OnCalendar`, `Persistent`, `RandomizedDelaySec` |

## 3. Kalit juftligi (foydalanuvchi o'z kompyuterida yaratadi)

```bash
age-keygen -o ~/.config/age/<loyiha>-backup.txt    # maxfiy kalit: faqat sizda, parol menejerida ham
# "Public key: age1..." qatori ochiq kalit: u serverdagi /etc/<loyiha>/backup-recipients.txt ga yoziladi
```

- Maxfiy kalit fayli Claude'ga ko'rsatilmaydi va repo'ga, serverga tushmaydi.
- Zaxira kalit bo'lsa, uning ochiq kaliti ham `backup-recipients.txt` ga ikkinchi qator bo'lib yoziladi.

## 4. Tashqi joy

- `rclone config` interaktiv: uni foydalanuvchi serverda o'zi bajaradi. Backup root bilan ishlaydi, shuning uchun config root'ning alohida faylida yaratiladi: `sudo rclone config --config /etc/<loyiha>/rclone.conf`, fayl `600`, egasi root. `sudo` siz config foydalanuvchi uyiga yoziladi va root servis uni topmaydi. Config fayli repo'ga tushmaydi.
- Kalitning huquqi faqat backup bucket'iga yoki papkasiga. Provayder qo'llasa, object lock yoki versiyalash yoqiladi (`backup.md`, 3-bo'lim).
- `RCLONE_REMOTE` (`<remote nomi>:<bucket>/<loyiha>`) va `RCLONE_CONFIG=/etc/<loyiha>/rclone.conf` serverdagi `/etc/<loyiha>/backup.env` ga yoziladi (andoza: `deploy/backup/backup.env.example`): systemd servis faqat shu faylni o'qiydi (`backup.service`, `EnvironmentFile`). Ilovaning `.env` iga emas. Bu qiymatlar maxfiy emas, kalitlar rclone config'ida.
- `backup.sh` boshida `rclone listremotes` bilan remote borligini tekshiradi. `RCLONE_REMOTE` bo'sh bo'lsa, backup xato beradi: faqat lokal nusxa ataylab tanlansa, `BACKUP_FAQAT_LOKAL=1`.
- Eski tashqi nusxalarni bucket lifecycle o'chiradi (`umumiy/backup.md`, 3-bo'lim). Skript o'zi o'chirishi kerak bo'lsa va joy o'chirishga ruxsat bersa, `RCLONE_PRUNE=1`.
