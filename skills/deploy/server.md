# Server: turlari, portlar, DNS va SSL

Bu fayldagi buyruqlarni foydalanuvchi serverda **o'zi** bajaradi. Skill ularni faqat ko'rsatadi.

## 1. Server turlari

| Tur                         | Xususiyati                                                     | Qoidalar                                                                                                                       |
| --------------------------- | -------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------ |
| FirstByte, umumiy VPS       | Bitta serverda boshqa jonli loyihalar ham ishlaydi            | Host'dagi 80, 443, 5432 va 8000 portlari band qilinmaydi. Host nginx, host PostgreSQL va Docker daemon sozlamalariga tegilmaydi. Faqat loyihaning o'z `sites-available/<domen>.conf` fayli qo'shiladi. `docker system prune` va global tozalash buyruqlari ishlatilmaydi. Compose loyiha nomi noyob bo'ladi (`name:` yoki `-p <loyiha>`) |
| Hetzner, alohida server     | Server faqat shu loyiha uchun                                  | Shu qoidalar baribir tavsiya etiladi: portlar faqat `127.0.0.1` da, tashqariga faqat nginx chiqadi. Firewall (ufw) da faqat 22, 80 va 443 ochiq |

## 2. Port to'qnashuvini tekshirish

Foydalanuvchi serverda shu buyruqlarni bajaradi va natijani joylaydi:

```bash
sudo ss -tlnp | awk 'NR>1 {print $4}' | sort -u            # band portlar
docker ps --format '{{.Names}}\t{{.Ports}}'                # konteynerlar va portlari
ls /etc/nginx/sites-enabled/                               # nginx saytlari
grep -Rh "server_name" /etc/nginx/sites-enabled/ | sort -u # band domenlar
```

**Tahlil:**
- Natijada bo'lmagan portlar 8100–8999 oralig'idan tanlanadi: backend uchun bitta, frontend uchun bitta, webhook'li bot uchun yana bitta.
- Tanlangan domen boshqa `server_name` da bo'lsa, to'xtaladi va foydalanuvchidan so'raladi.
- Konteyner nomlari boshqa loyihalar bilan to'qnashmasligi kerak. Compose `name:` loyiha nomi bilan beriladi.

## 3. DNS

- **A yozuv:** domen panelida `<subdomen>` → `<server IP>`. IP manzilni foydalanuvchi o'zi kiritadi.
- **Tarqalganini tekshirish:** `dig +short <subdomen>`. Javob server IP manzili bo'lishi kerak. Tarqalish bir necha daqiqadan bir necha soatgacha davom etadi.
- **Certbot** DNS tarqalgandan keyingina ishga tushiriladi.

## 4. Nginx va SSL

```bash
sudo cp deploy/nginx/<domen>.conf /etc/nginx/sites-available/<domen>.conf
sudo ln -s /etc/nginx/sites-available/<domen>.conf /etc/nginx/sites-enabled/
sudo nginx -t && sudo systemctl reload nginx     # nginx -t xato bersa, reload qilinmaydi
sudo certbot --nginx -d <domen>                  # certbot HTTPS blokini o'zi qo'shadi
systemctl list-timers | grep certbot             # sertifikat avtomatik yangilanadi
```

- Umumiy serverda `nginx -t` dan oldin boshqa saytlarning fayllariga tegilmaydi.
- `nginx -t` xato bersa, yangi fayl `sites-enabled` dan olib tashlanadi va boshqa saytlar ishlashda davom etadi.

## 5. Telegram bot

- **Polling:** port va nginx kerak emas. Bitta token bilan faqat bitta nusxa ishlaydi, shuning uchun lokal bot to'xtatiladi.
- **Webhook:** nginx'da `location /webhook/<maxfiy-yo'l>` botning `127.0.0.1:<port>` iga yo'naltiriladi. Bot `secret_token` bilan `set_webhook` chaqiradi va `X-Telegram-Bot-Api-Secret-Token` header'ini tekshiradi.
- **Multibot:** barcha botlar uchun bitta `location /tg/`. Yo'lda bot UUID'si turadi, token emas, shuning uchun access log'ga token tushmaydi: `~/.claude/umumiy/multibot.md`, 9-bo'lim.
- **Mini App va Login Widget:** HTTPS domen kerak. BotFather'dagi sozlamalarni (`/setdomain`, Mini App URL) foydalanuvchi o'zi qiladi.
