# Realtime server: auth, protokol, Redis, nginx

Rasmiy manbalar (har gal qayta o'qiladi):

| Nima | Manba |
| --- | --- |
| FastAPI WebSocket, auth, test | https://fastapi.tiangolo.com/advanced/websockets/, https://fastapi.tiangolo.com/advanced/testing-websockets/ |
| Django Channels | https://channels.readthedocs.io/en/latest/ (`topics/authentication`, `topics/security`, `topics/channel_layers`, `topics/testing`) |
| redis-py pub/sub (async) | https://redis.readthedocs.io/en/stable/examples/asyncio_examples.html |
| nginx WebSocket proksisi | https://nginx.org/en/docs/http/websocket.html |
| ASGI server (ping, timeout) | https://www.uvicorn.org/settings/ yoki Daphne hujjati |

## 1. Kerakmi

WebSocket qo'shishdan oldin muqobillar foydalanuvchiga aytiladi:
- faqat serverdan klientga bildirishnoma kerak bo'lsa, SSE yoki 15–30 soniyalik polling soddaroq;
- WebSocket ikki tomonlama aloqa (chat, jonli holat, hamkorlik) uchun kerak.

Tanlov AskUserQuestion bilan qilinadi.

## 2. Auth

- **Bir xil domendagi sayt va sessiya cookie:**
  - Channels'da `AuthMiddlewareStack`, u session va cookie middleware'larini talab qiladi;
  - FastAPI'da `Cookie()` dependency.
  - Cookie avtomatik yuboriladi, shuning uchun `Origin` tekshiruvi **majburiy** (3-band).
- **SPA va JWT: bir martalik tiket.**
  1. Klient oddiy auth bilan `POST /api/ws/tiket` chaqiradi.
  2. Server tasodifiy tiket yaratadi va Redis'ga `user_id` bilan qisqa TTL (masalan, 30 s) bilan yozadi (`~/.claude/umumiy/redis.md`, 4-bo'lim).
  3. Klient `wss://.../ws/?tiket=<tiket>` ga ulanadi.
  4. Server avval `accept()` qiladi, keyin tiketni atomik o'qib o'chiradi. Tiket yo'q yoki eskirgan bo'lsa, ulanish `4001` kodi bilan yopiladi: FastAPI'da `await websocket.close(code=4001)`, Channels'da `self.close(code=4001)`.
  5. Auth o'tgach, server birinchi xabar sifatida `{"tur": "tayyor"}` yuboradi. Klient qayta ulanish hisoblagichini shu xabardan keyin nolga qaytaradi ([mijoz.md](mijoz.md), 2-bo'lim).
  - Uzoq muddatli JWT URL'ga qo'yilmaydi: URL nginx va proksi loglarida qoladi (`xavfsizlik.md`, X-16).
- **`Origin` tekshiruvi:** ruxsat etilgan origin'lar ro'yxati sozlamada turadi.
  - Channels: `AllowedHostsOriginValidator` yoki `OriginValidator`.
  - FastAPI: `websocket.headers.get("origin")` qo'lda tekshiriladi. Header yo'q (`None`, brauzer bo'lmagan klient) yoki ro'yxatda bo'lmasa, `accept()` dan keyin `4003` bilan yopiladi. `headers["origin"]` ishlatilmaydi: header bo'lmasa ushlanmagan `KeyError` beradi. Testda `Origin` siz ulanish ham tekshiriladi.
- **Har xona va kanal uchun ruxsat:** foydalanuvchi faqat o'ziga tegishli xonaga obuna bo'la oladi (`xavfsizlik.md`, X-06). Ruxsat ulanishda va har obuna so'rovida tekshiriladi.
- **Yopilish kodlari.** `accept()` dan oldin rad etilsa (FastAPI'da `WebSocketException`, Channels'da `accept` siz `close`), handshake HTTP 403 bilan tugaydi va brauzer faqat `1006` ni ko'radi. Shuning uchun klient farqlashi kerak bo'lgan sabablar `accept()` dan keyin `close(code)` bilan beriladi va har kod bitta sabab uchun:

  | Kod | Sabab | Klient |
  | --- | --- | --- |
  | `4001` | Tiket yo'q, eskirgan yoki qayta ishlatilgan | Yangi tiket bilan, backoff bilan qayta ulanadi |
  | `4003` | Ruxsat yo'q yoki `Origin` ruxsat etilmagan | Qayta ulanmaydi |
  | `1008` | Takroriy protokol buzilishi (3-bo'lim) | Qayta ulanmaydi |

  Channels'dagi `AllowedHostsOriginValidator` `accept()` dan oldin rad etadi va brauzer `1006` oladi. Bu qolishi mumkin: o'z sahifamiz noto'g'ri `Origin` bilan kelmaydi, klient esa `1006` da backoff bilan urinadi.

## 3. Xabar protokoli

- Xabarlar JSON formatida, `tur` maydoni bilan: `{"tur": "obuna", "xona": "buyurtma:42"}`. Har tur Pydantic (yoki DRF serializer) sxemasi bilan tekshiriladi.
- **Cheklovlar:**
  - xabar hajmi cheklanadi;
  - har ulanishga tezlik limiti qo'yiladi (`redis.md`, 5-bo'lim, yoki xotiradagi token bucket);
  - noma'lum tur kelsa, xato xabari qaytadi; takroriy buzilishda ulanish `1008` bilan yopiladi.
- **Tartib raqami.** Serverdan ketadigan har xabarda o'suvchi `id` (yoki vaqt) bo'ladi. Klient qayta ulanganda o'tkazib yuborgan xabarlarni REST orqali so'raydi ([mijoz.md](mijoz.md)).
- Foydalanuvchiga chiqadigan matnlar i18n orqali beriladi. Protokol maydonlari tarjima qilinmaydi.

## 4. Bir nechta worker

- **Xotiradagi ulanishlar ro'yxati** faqat bitta jarayonda ishlaydi. FastAPI hujjati ham shuni ogohlantiradi. Uvicorn bir nechta worker bilan yoki bir nechta konteynerda ishlasa, Redis kerak:
  - **FastAPI:** har worker o'z ulanishlarini saqlaydi va Redis kanaliga obuna bo'ladi (`redis.asyncio`, `pubsub()`, `subscribe`, `get_message`). Xabar yuboruvchi (HTTP handler yoki fon vazifasi) `PUBLISH` qiladi.
  - **Channels:** `channels_redis.core.RedisChannelLayer` va guruhlar. Hujjatga ko'ra `InMemoryChannelLayer` production uchun emas.
- Pub/sub xabarni saqlamaydi: ulanmagan klient uni oladi faqat REST orqali (3-bo'lim, tartib raqami).
- `redis`, `channels`, `channels-redis` va ASGI server faqat ruxsat bilan qo'shiladi.

## 5. Heartbeat va uzilish

- **Nima uchun kerak.** nginx hujjatiga ko'ra, proksilangan server 60 soniya hech narsa yubormasa, ulanish yopiladi. Server davriy ping yuborsa, bu vaqt qayta boshlanadi.
- **Ping:** ASGI serverning ping sozlamasi yoki ilova darajasidagi `ping` xabari, nginx timeout'idan kichik oraliq bilan. Sozlama nomi server hujjatidan olinadi.
- **Uzilganda:** ulanish ro'yxatdan va obunalardan olib tashlanadi (`WebSocketDisconnect`, Channels'da `disconnect`). Resurs oqib ketmasligi test bilan tekshiriladi.

## 6. nginx

Host nginx fayliga qo'shiladi (rasmiy sahifadagi naqsh):

```nginx
# server blokidan tashqarida. Serverda allaqachon bor bo'lsa, takrorlanmaydi.
map $http_upgrade $connection_upgrade {
    default upgrade;
    ''      close;
}

location /ws/ {
    proxy_pass http://127.0.0.1:<port>;
    proxy_http_version 1.1;   # hujjatga ko'ra eski nginx versiyalari uchun kerak
    proxy_set_header Upgrade $http_upgrade;
    proxy_set_header Connection $connection_upgrade;
    proxy_set_header Host $host;
    proxy_set_header X-Real-IP $remote_addr;
    proxy_set_header X-Forwarded-For $remote_addr;  # mijoz yuborgan sarlavhaga qo'shilmaydi
    proxy_set_header X-Forwarded-Proto $scheme;
    proxy_read_timeout 120s;  # ping oralig'idan katta
}
```

- `X-Forwarded-For $remote_addr`, `$proxy_add_x_forwarded_for` emas: backend proxy sarlavhalariga hammadan ishonadi (`--forwarded-allow-ips "*"`, deploy andozasidagi `Dockerfile.python`) va birinchi qiymatni oladi. Mijoz yuborgan sarlavhaga qo'shilsa, u IP'ni soxtalashtirib IP bo'yicha limitni aylanib o'tadi. `/api/` bloki ham shunday (`~/.claude/skills/deploy/andozalar/nginx-host.conf`).

- **Umumiy server (FirstByte).** `map` nomi butun nginx uchun yagona. Qo'shishdan oldin foydalanuvchi `grep -rn connection_upgrade /etc/nginx/` buyrug'ini bajaradi. Natija bo'lsa, mavjud `map` ishlatiladi. Boshqa loyihalarning fayllariga tegilmaydi (`~/.claude/umumiy/prod.md`).
- O'zgarish `/deploy` orqali tayyorlanadi, serverda foydalanuvchi qo'llaydi: `nginx -t`, keyin reload.

## 7. Testlar

- **FastAPI:** `TestClient` `with` bloki ichida, `client.websocket_connect("/ws/...")`.
- **Channels:** `WebsocketCommunicator` (`connect`, `send_json_to`, `receive_json_from`, `disconnect`).
- **Holatlar:**
  - tiketsiz, eskirgan va qayta ishlatilgan tiket → `accept()` dan keyin `4001`;
  - begona `Origin` rad etiladi (FastAPI'da `4003`);
  - boshqaning xonasiga obuna rad etiladi (`4003`);
  - auth o'tgach birinchi xabar `tayyor`;
  - takroriy protokol buzilishi → `1008`;
  - noto'g'ri sxemali xabar;
  - tezlik limiti;
  - pub/sub orqali boshqa "worker" dan kelgan xabar yetib boradi (soxta pub/sub bilan);
  - uzilgandan keyin obunalar tozalanadi.
