# `docs/DEPLOY.md` dagi "Backup" bo'limi

`/backup` shu bo'limni yozadi. `/topshir` mijoz uchun `docs/BACKUP.md` ni (rus tilida) shu bo'lim va `deploy/backup/` dan tuzadi, `/deploy` esa unga havola qiladi. Server IP manzili, parollar va kalitlar yozilmaydi.

````markdown
## Backup

- **Nima:** baza (`<db servisi>`), media (`<papka yoki volume>` | "yo'q"). `.env` alohida, parol menejerida
- **Shifrlash:** <age | gpg | restic>. Ochiq kalitlar: `/etc/<loyiha>/backup-recipients.txt`. Maxfiy kalit: <kimda va qayerda>, serverda yo'q
- **Joy va muddat:** lokal `<BACKUP_DIR>` — <N> kun; tashqi `<remote turi>` — kunlik <N> kun, haftalik <N> hafta, oylik <N> oy
- **Jadval:** `<loyiha>-backup.timer`, har kuni <vaqt> (server vaqti, Toshkent: <vaqt>)
- **Kuzatuv:** heartbeat <bor | yo'q>, xato xabari Telegram'ga <bor | yo'q>
- **Oxirgi lokal tiklash sinovi:** YYYY-MM-DD — <o'tdi | yiqildi: sabab> | "hali qilinmagan"

### O'rnatish (bir marta, serverda)

1. `age` va `rclone` ni o'rnatish: <rasmiy usul>
2. Remote: `sudo rclone config --config /etc/<loyiha>/rclone.conf` (interaktiv, fayl 600, root), nom: `<remote>`. Tashqi muddat: bucket lifecycle (`kunlik/`, `haftalik/`, `oylik/`) yoki `RCLONE_PRUNE=1`
3. Ochiq kalit: `/etc/<loyiha>/backup-recipients.txt` (644)
4. Sozlamalar: `sudo install -m 600 -o root deploy/backup/backup.env.example /etc/<loyiha>/backup.env`, keyin qiymatlarni to'ldirish. O'zgaruvchilar: <nomlar ro'yxati>. `ALERT_BOT_TOKEN`, `ALERT_CHAT_ID` va `BACKUP_PING_URL` ham shu faylda: servis ilova `.env` ini o'qimaydi
5. Unit va timer:
   ```bash
   sudo cp deploy/backup/<loyiha>-backup.service deploy/backup/<loyiha>-backup.timer /etc/systemd/system/
   sudo systemctl daemon-reload && sudo systemctl enable --now <loyiha>-backup.timer
   systemctl list-timers | grep <loyiha>-backup
   ```
6. Birinchi ishga tushirish va tekshirish:
   ```bash
   sudo systemctl start <loyiha>-backup.service
   journalctl -u <loyiha>-backup.service -n 50
   sudo rclone --config /etc/<loyiha>/rclone.conf lsd <remote>:<yo'l>/kunlik
   ```
   Remote faqat root'ning `/etc/<loyiha>/rclone.conf` ida: `sudo` va `--config` siz rclone `~/.config/rclone/rclone.conf` ni o'qiydi va "didn't find section in config file" beradi.

### Qo'lda backup

`sudo systemctl start <loyiha>-backup.service`

### Tiklash sinovi (oyda bir marta, lokal kompyuterda)

Bir marta: lokal kompyuterda `rclone config` bilan serverdagi bilan **bir xil nomli** remote (`<remote>`) yaratiladi. Unga **faqat o'qish** huquqli alohida kalit beriladi: server kaliti faqat yozadi yoki append-only (`~/.claude/umumiy/backup.md`, 3-bo'lim) va u serverdan tashqariga chiqmaydi. Remote bo'lmasa, sinov `rclone copy` da "didn't find section in config file" bilan to'xtaydi. Tekshiruv: `rclone lsd <remote>:<yo'l>/kunlik`.

```bash
AGE_IDENTITY=~/.config/age/<loyiha>-backup.txt PG_IMAGE=<production image> \
  bash deploy/backup/tiklash-sinov.sh <remote>:<yo'l>/kunlik/<sana>
```

Natija shu bo'limning "Oxirgi lokal tiklash sinovi" qatoriga yoziladi.

### Production'da tiklash

Faqat hodisada: `/hodisa`. Nusxa avval lokal sinovdan o'tkaziladi (`~/.claude/umumiy/backup.md`, 8-bo'lim). Maxfiy kalit serverga ko'chirilmaydi va ochiq dump serverda diskka yozilmaydi: shifr lokal kompyuterda ochiladi, oqim ssh orqali uzatiladi. Ilova to'xtatilgan, joriy holatning backup'i olingan bo'ladi.

```bash
# Lokal kompyuterda. <sana> papkasi: rclone copy <remote>:<yo'l>/kunlik/<sana> ./tiklash/
KALIT=~/.config/age/<loyiha>-backup.txt
age -d -i "$KALIT" ./tiklash/db.dump.age | ssh <server> \
  "cd /opt/<loyiha> && docker compose -f docker-compose.prod.yml exec -T db sh -c 'pg_restore -U \"\$POSTGRES_USER\" -d \"\$POSTGRES_DB\" --clean --if-exists --no-owner --exit-on-error --single-transaction'" \
  && echo "baza tiklandi" || echo "RESTORE YIQILDI: tranzaksiya qaytarildi"
# Media (bo'lsa): <MEDIA_DIR> serverdagi papka, oldingisi avval nomi o'zgartirilib saqlanadi
age -d -i "$KALIT" ./tiklash/media.tar.age | ssh <server> 'tar -C <MEDIA_DIR> -xf -'
```

`pg_restore` bayroqlari va multi-tenant'dagi `--role`: `~/.claude/umumiy/postgres.md`, 2-bo'lim. Chiqish kodi 0 bo'lmasa, ilova qayta yoqilmaydi.
````

## Qoidalar

- Qiymatlar loyihadagi haqiqiy nomlar bilan yoziladi: servis, volume, papka va remote nomlari.
- Sozlanmagan narsa uchun "Sozlanmagan" yoziladi, to'qilmaydi.
- Bo'lim yozilgach, `python3 ~/.claude/hooks/maxfiy-tekshir.py docs/DEPLOY.md` bilan tekshiriladi.
