# `docs/MONITORING.md` formati

Hujjat o'zbekcha, dasturchi uchun yoziladi. Kalit, token, DSN, chat ID va server IP manzili yozilmaydi: faqat `.env` dagi o'zgaruvchi nomi beriladi.

````markdown
# Monitoring

**Oxirgi yangilanish:** YYYY-MM-DD

## Health endpoint'lar

| Yo'l | Nima tekshiradi | Kutilgan javob |
| --- | --- | --- |
| `/health` | Jarayon tirik | 200 |
| `/health/ready` | Baza, Redis | 200 yoki 503 |

## Docker healthcheck

| Servis | Tekshiruv | interval / timeout / retries |
| --- | --- | --- |

## Uptime kuzatuvi

- Xizmat: <UptimeRobot yoki boshqa>, sozlagan: <kim>, sana: <YYYY-MM-DD>
- Monitorlar: <URL, turi, interval>
- Ogohlantirish: <email, Telegram>

## Xatolar: Sentry

- Backend: <bor | yo'q>, frontend: <bor | yo'q>
- O'zgaruvchilar: `SENTRY_DSN`, `VITE_SENTRY_DSN`, `APP_ENV`, `RELEASE`
- Shaxsiy ma'lumot: <SDK versiyasi va qaysi sozlama bilan o'chirilgan>
- Release qanday beriladi: <deploy buyrug'i>

## Telegram xabarlari

- O'zgaruvchilar: `ALERT_BOT_TOKEN`, `ALERT_CHAT_ID`
- Nima yuboriladi: `ERROR` va undan yuqori, takror 10 daqiqada bir marta

## Tekshirish

1. `curl -fsS https://<domen>/health` va `/health/ready`
2. `docker compose -f docker-compose.prod.yml ps`: `healthy` ustuni
3. Test xatosi: <qanday chaqiriladi>, Sentry'da va Telegram'da ko'rinadi
4. Uptime monitorni vaqtincha pauza qilib, ogohlantirish kelishini tekshirish

## Hodisa bo'lganda

`/hodisa` bilan tartib, `/log` bilan log tahlili. Hodisalar tarixi: `docs/HODISALAR.md`.
````
