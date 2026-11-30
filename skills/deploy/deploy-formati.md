# `docs/DEPLOY.md` formati

Hujjat dasturchi uchun, o'zbek tilida yoziladi. `<...>` o'rniga loyiha ma'lumoti qo'yiladi. Server IP manzili, parollar va tokenlar yozilmaydi.

````markdown
# Deploy

## Server

- Turi: <Hetzner, alohida | FirstByte, umumiy>
- Domen: `<domen>`
- Papka: `/opt/<loyiha>`
- Compose loyiha nomi: `<loyiha>`
- Portlar (faqat 127.0.0.1): backend `<port>`, frontend `<port>`, bot webhook `<port yoki "polling">`

## Birinchi deploy

1. DNS: `<domen>` uchun A yozuv → `<server IP>`. Tekshirish: `dig +short <domen>`.
2. Kod:
   ```bash
   sudo mkdir -p /opt/<loyiha> && sudo chown "$USER" /opt/<loyiha>
   git clone <repo> /opt/<loyiha> && cd /opt/<loyiha>
   ```
3. `.env`: `cp .env.example .env`, keyin qiymatlarni to'ldiring. Kerakli o'zgaruvchilar: <nomlar ro'yxati>. Backup sozlamalari bu faylda emas: `/etc/<loyiha>/backup.env` ("Backup" bo'limi, `deploy/backup/backup.env.example`).
4. Build va ishga tushirish (image tegi `.env` ga yoziladi, compose usiz ishlamaydi):
   ```bash
   sed -i "s/^IMAGE_TAG=.*/IMAGE_TAG=$(git rev-parse --short HEAD)/" .env && grep '^IMAGE_TAG=' .env
   docker compose -f docker-compose.prod.yml up -d --build
   docker compose -f docker-compose.prod.yml ps
   ```
5. Migratsiya: `<migratsiya buyrug'i, masalan docker compose -f docker-compose.prod.yml exec backend alembic upgrade head>`
6. Nginx va SSL: <server.md 4-bo'limidagi buyruqlar, loyiha nomlari bilan>
7. Tekshiruv: `curl -fsS https://<domen>/<health yo'li>`, sayt brauzerda ochiladi, bot `/start` ga javob beradi.

## Yangilash

```bash
cd /opt/<loyiha>
<backup: deploy/backup/ bo'lsa `sudo systemctl start <loyiha>-backup.service`, aks holda ~/.claude/umumiy/postgres.md, 1-bo'lim>
git switch main                                  # rollback'dan keyin HEAD detached bo'ladi, git pull yiqiladi
git pull
grep '^IMAGE_TAG=' .env                          # oldingi teg: rollback uchun yozib qo'ying
sed -i "s/^IMAGE_TAG=.*/IMAGE_TAG=$(git rev-parse --short HEAD)/" .env   # teg .env da: keyingi har up -d shu image bilan
docker compose -f docker-compose.prod.yml build
docker compose -f docker-compose.prod.yml run --rm backend <migratsiya, masalan alembic upgrade head>
docker compose -f docker-compose.prod.yml up -d
docker compose -f docker-compose.prod.yml ps
docker image ls <loyiha>-backend                 # eski teglar to'planadi: pastdagi tozalash
```

**Eski image'larni tozalash** (⚠️, tasdiq bilan): har yangilash yangi tegli image qoldiradi va disk to'lishi mumkin. Rollback uchun oxirgi 3 teg saqlanadi, eskilari faqat shu loyiha image'i bo'yicha o'chiriladi: `docker image ls <loyiha>-backend --format '{{.Tag}}'` ro'yxatidan joriy va oxirgi 3 tadan tashqarilari uchun `docker image rm <loyiha>-backend:<teg>`. Umumiy serverda `docker system prune` va `docker image prune -a` ishlatilmaydi: ular boshqa loyihalarning image'larini ham o'chiradi.

Migratsiya yangi image bilan, yangi kod ishga tushishidan **oldin** bajariladi: `up -d --build` dan keyin bajarilsa, yangi kod oraliqda eski sxemada ishlaydi va 500 qaytaradi. Shu oraliqda eski kod yangi sxemada ishlaydi, shuning uchun migratsiya orqaga mos bo'ladi: ustun qo'shiladi, o'chirish va nomini o'zgartirish keyingi relizda.

## Rollback

Tartib muhim: `downgrade` yangi kod turganida bajariladi. Eski commit'da yangi migratsiya fayli yo'q, Alembic ham, Django ham uni qaytara olmaydi.

1. Qaytariladigan commit va migratsiya: `git log --oneline -5`. Oldingi revision: Alembic'da `alembic history` yoki `alembic current` dan oldingisi, Django'da `showmigrations <app>` dagi oldingi nom.
2. Migratsiya o'zgargan bo'lsa, **hali yangi kod turganida**:
   - backup (`~/.claude/umumiy/postgres.md`, 1-bo'lim);
   - `downgrade`: Alembic'da `alembic downgrade <oldingi_rev>`, Django'da `migrate <app> <oldingi_migratsiya>` (konteyner ichida);
   - `downgrade` ishlamasa, yangilashdan oldingi backup'dan restore (`~/.claude/umumiy/postgres.md`, 2-bo'lim). Backup `/backup` bilan shifrlangan bo'lsa (`<loyiha>-backup.service`), tiklash `~/.claude/skills/backup/backup-formati.md` dagi "Production'da tiklash" andozasi bo'yicha: shifr lokal kompyuterda ochiladi, kalit serverga ko'chirilmaydi.
3. Oldingi commit'ga qaytish: `git checkout <commit>`. HEAD detached bo'ladi: keyingi "Yangilash" `git switch main` dan boshlanadi.
4. Oldingi image bilan ishga tushirish: teg `.env` ga yoziladi, shunda keyingi har `up -d` ham shu image bilan bo'ladi: `sed -i 's/^IMAGE_TAG=.*/IMAGE_TAG=<oldingi commit hash>/' .env`, keyin `docker compose -f docker-compose.prod.yml up -d --no-build`. Image yangilashda o'z tegi bilan saqlangan (`docker image ls <loyiha>-backend`). Yo'q bo'lsa: `.env` dagi tegni `$(git rev-parse --short HEAD)` ga yozib, `up -d --build`.
5. Tekshiruv: 7-qadamdagi buyruqlar.

## Loglar

```bash
docker compose -f docker-compose.prod.yml logs -f --tail=100 <servis>
```

## Backup

<`/backup` yozgan bo'lim (~/.claude/skills/backup/backup-formati.md). Sozlanmagan bo'lsa: "Sozlanmagan: `/backup` ni ishga tushiring">

## Muammolar

| Belgisi | Sababi va yechimi |
| --- | --- |
| 502 Bad Gateway | Konteyner ishlamayapti yoki port mos emas: `ps`, `logs`, nginx config'idagi port |
| SSL xatosi | DNS hali tarqalmagan yoki certbot ishlatilmagan |
| Bot javob bermaydi | Ikkita nusxa ishlayapti (polling) yoki webhook `secret_token` mos emas |
````

## Qoidalar

- **Buyruqlar** loyihadagi haqiqiy servis va fayl nomlari bilan yoziladi.
- **Migratsiya buyrug'i** loyiha vositasiga mos: Alembic, `manage.py migrate` yoki Prisma.
- **Webhook va Mini App bo'lmasa,** ularga oid qatorlar olib tashlanadi.
