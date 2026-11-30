# Health endpoint, Docker healthcheck va uptime kuzatuvi

## 1. Ikki endpoint

| Yo'l | Nima tekshiradi | Javob |
| --- | --- | --- |
| `/health` (liveness) | Jarayon tirik va so'rovga javob beradi. Baza va tashqi xizmat tekshirilmaydi | `200 {"status": "ok", "service": "<loyiha>-backend"}` |
| `/health/ready` (readiness) | Baza (`SELECT 1`, qisqa timeout bilan), Redis bo'lsa `PING` | Hammasi ishlasa `200`, biri ishlamasa `503` va qaysi qism ishlamayotgani |

- Javobda maxfiy ma'lumot, xato matni, host nomlari va ulanish satri bo'lmaydi. Faqat qism nomi va holati (`"db": "ok"` yoki `"db": "error"`) qaytadi.
- Auth talab qilinmaydi. Endpoint og'ir ish qilmaydi va kesh ishlatmaydi.
- Yo'llar `docs/PROJECT_MAP.md` ga yoziladi va shablondagi API prefiksiga moslanadi.

## 2. Stek bo'yicha

- **FastAPI:** alohida router. Readiness'da DB sessiyasi orqali `SELECT 1` bajariladi, `asyncio.wait_for` bilan 2–3 soniyalik timeout qo'yiladi.
- **Django:** oddiy view (DRF shart emas), `connection.cursor()` orqali `SELECT 1`. Yo'l auth middleware'dan o'tsa, istisnoga qo'shiladi.
- **Polling'dagi bot (HTTP server yo'q):** heartbeat fayli ishlatiladi:
  - bot fon vazifasida har 30 soniyada `/tmp/heartbeat` faylini yangilaydi;
  - healthcheck faylning yoshini tekshiradi (3-bo'lim).
  Webhook'li botda oddiy HTTP endpoint bo'ladi.

## 3. Docker healthcheck

Image'da `curl` bo'lmasligi mumkin, shuning uchun Python bilan tekshiriladi:

```yaml
  backend:
    healthcheck:
      test: ["CMD", "python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=3)"]
      interval: 30s
      timeout: 5s
      retries: 3
      start_period: 20s

  bot:
    healthcheck:
      test: ["CMD", "python", "-c", "import os, sys, time; sys.exit(0 if time.time() - os.path.getmtime('/tmp/heartbeat') < 120 else 1)"]
      interval: 60s
      timeout: 5s
      retries: 3
```

- `urlopen` 2xx bo'lmagan javobda xato chiqaradi, shuning uchun chiqish kodi 0 dan farq qiladi.
- Bog'liq servis tayyor bo'lgandan keyin ishga tushishi uchun `depends_on: { db: { condition: service_healthy } }` ishlatiladi. Hujjat: https://docs.docker.com/compose/how-tos/startup-order/
- **Eslatma:** healthcheck faqat holatni belgilaydi. `unhealthy` konteyner o'zi qayta ishga tushmaydi. Shuning uchun uptime kuzatuvi va xabarlar kerak.
- Port va yo'llar loyihaning `docker-compose.prod.yml` iga moslanadi.

## 4. Uptime kuzatuvi (siz sozlaysiz)

UptimeRobot (https://uptimerobot.com/) yoki shunga o'xshash xizmat:

1. Keyword monitor yaratiladi: `https://<domen>/health`, javobda `<loyiha>-backend` bo'lishi shart. `ok` kabi qisqa so'z yetmaydi: u SPA'ning `index.html` ida (asset hash'i, `book`, `token`) ham uchraydi va backend yo'q bo'lsa ham "UP" chiqadi. JSON bo'shliqlariga bog'liq `"status":"ok"` ham ishonchsiz: FastAPI va Django ularni turlicha yozadi. Oddiy HTTP monitor ham yetmaydi: host nginx'da `location = /health` bo'lmasa, so'rov frontend SPA'ga tushadi va u har yo'lga 200 qaytaradi (`/deploy` andozasi `nginx-host.conf` da bu blok bor). Monitor sozlangach, backend to'xtatilganda u "DOWN" ko'rsatishini bir marta sinang.
2. Interval tanlanadi. Rasmiy narxlar sahifasiga ko'ra, bepul tarifda 5 daqiqa, 50 ta monitor va 5 ta integratsiya.
3. Ogohlantirish kanali sozlanadi: email yoki Telegram integratsiyasi. Telegram tarifingizda bormi, xizmat sahifasida tekshiring.
4. Bot uchun HTTP endpoint bo'lmasa, heartbeat yoki "cron job" monitori ishlatiladi. Bu tarifga bog'liq va xizmat sahifasidan tekshiriladi.
5. Monitorlar ro'yxati `docs/MONITORING.md` ga yoziladi.
