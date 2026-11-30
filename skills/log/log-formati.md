# Log: olish, formatlar va natija andozasi

## 1. Log olish buyruqlari

Foydalanuvchi serverda o'zi bajaradi (`~/.claude/umumiy/prod.md`). Servis nomlari `docker-compose.prod.yml` va `docs/DEPLOY.md` dan olinadi.

```bash
cd /opt/<loyiha>
# oxirgi 2 soat, vaqt belgisi bilan
docker compose -f docker-compose.prod.yml logs --since 2h --timestamps --no-color <servis> | tail -n 1000
# faqat xatolar va ularning traceback'i
docker compose -f docker-compose.prod.yml logs --since 2h --timestamps --no-color <servis> | grep -E 'ERROR|CRITICAL|Traceback' -A 30 | tail -n 500
# nginx xatolari: faqat shu saytniki (nginx-host.conf dagi error_log). Umumiy
# /var/log/nginx/error.log boshqa loyihalar ma'lumotini ham o'z ichiga oladi, u o'qilmaydi.
sudo tail -n 300 /var/log/nginx/<domen>.error.log
# systemd servisi bo'lsa
journalctl -u <servis> --since "2 hours ago" --no-pager | tail -n 500
```

Natija chatga joylanadi yoki fayl lokal kompyuterga ko'chiriladi. Faylni ko'chirishni foydalanuvchi o'zi qiladi.

## 2. Tez-tez uchraydigan yozuvlar

| Yozuv | Ma'nosi | Qayerga qaraladi |
| --- | --- | --- |
| `Traceback (most recent call last):` | Python istisnosi | Oxirgi loyiha fayli va istisno turi |
| `Internal Server Error: /yo'l` (Django `django.request`) | View'da ushlanmagan xato | Shu yo'lning view'i |
| `"GET /yo'l HTTP/1.1" 500` (uvicorn yoki gunicorn) | Endpoint 500 qaytardi | Shu vaqtdagi traceback |
| `Cause exception while process update` (aiogram) | Handler'da xato | Update turi va handler |
| `connect() failed (111: Connection refused) while connecting to upstream` (nginx) | Backend konteyneri ishlamayapti yoki port noto'g'ri | `docker compose ps`, nginx config'idagi port |
| `upstream timed out` (nginx) | Backend javobi juda sekin | `/tezlik`, nginx timeout'i |
| `FATAL: too many connections` (PostgreSQL) | Ulanishlar chegarasi tugadi | Ulanishlar pool'i, yopilmagan sessiyalar |
| `exited with code 137` (Docker) | Jarayon `SIGKILL` bilan to'xtatildi, ko'pincha xotira yetmagan | `docker stats`, `free -m` |
| `No space left on device` | Disk to'lgan | `df -h`, log va backup hajmi |

## 3. Natija andozasi

```text
## Xulosa
Davr: <birinchi> — <oxirgi> (Asia/Tashkent), yozuvlar: <N>, xato guruhlari: <N>

| # | Daraja | Soni | Birinchi | Oxirgi | Imzo                  | Joy                          |
| - | ------ | ---- | -------- | ------ | --------------------- | ---------------------------- |
| 1 | ERROR  | 128  | 10:02    | 11:47  | KeyError: 'phone'     | bot/handlers/order.py:57     |

### 1. KeyError: 'phone' (128 marta)
- Namuna: <maxfiy qiymatlari *** bilan almashtirilgan qator>
- Joy: bot/handlers/order.py:57 (kiritilgan: <commit>, <sana>)
- Sabab (tasdiqlangan | gipoteza): <dalil bilan>
- Ta'sir: <kimga va nimaga ta'sir qiladi>
- Keyingi qadam: /xato bot/handlers/order.py:57 da KeyError 'phone': telefon yubormagan foydalanuvchi buyurtma bersa
```

## 4. Imzo uchun normalizatsiya

Bir xil xatolar bitta guruhga tushishi uchun xabar matnidagi o'zgaruvchan qismlar almashtiriladi:

| Nima | Almashtirish |
| --- | --- |
| Raqamlar va ID'lar | `<N>` |
| UUID | `<UUID>` |
| Sana va vaqt | `<T>` |
| Telegram foydalanuvchi ID'si | `<ID>` |
| Email, telefon, karta | `prod.md`, 3-bo'lim bo'yicha yashiriladi |
| Token va kalitlar | `***` |
