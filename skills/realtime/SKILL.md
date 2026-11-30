---
name: realtime
description: WebSocket qo'shadi (FastAPI yoki Django Channels) - auth (cookie yoki bir martalik tiket, Origin tekshiruvi, har xona uchun ruxsat), JSON protokol va limitlar, heartbeat, bir nechta worker uchun Redis pub/sub yoki channels-redis, klientda backoff bilan qayta ulanish va yo'qolgan xabarlarni REST orqali olish, nginx Upgrade sozlamasi va testlar. Avval SSE yoki polling yetarlimi, so'raydi. Qachon: chat, jonli buyurtma holati, bildirishnoma yoki hamkorlikda tahrirlash kerak bo'lganda.
argument-hint: "[fastapi | django] [vazifa]"
disable-model-invocation: true
allowed-tools: Read(~/.claude/umumiy/**) Read(~/.claude/skills/deploy/**) Bash(git status *) Bash(git diff *) Bash(git log *) Bash(git branch *) Bash(git switch *) Bash(git add *) Bash(git commit *) Bash(git rev-parse *) Bash(git grep *) WebFetch(domain:fastapi.tiangolo.com) WebFetch(domain:channels.readthedocs.io) WebFetch(domain:redis.readthedocs.io) WebFetch(domain:redis.io) WebFetch(domain:nginx.org) WebFetch(domain:www.uvicorn.org) WebFetch(domain:developer.mozilla.org)
---

# /realtime — WebSocket: server, klient, Redis va nginx

Argumentlar: $ARGUMENTS

Qoidalar `~/.claude/umumiy/` da:
- `ish-tartibi.md`: branch, commit, hisobot;
- `integratsiya.md`, 1-bo'lim: rasmiy hujjat;
- `redis.md`: tiket, pub/sub, limitlar;
- `xavfsizlik.md` (X-05, X-06, X-16): auth, IDOR, URL'dagi maxfiy ma'lumot;
- `frontend.md` va `i18n.md`: holatlar va matnlar;
- `testlar.md`: testlar;
- `prod.md`: server.

Server tomoni: [server.md](server.md). Klient: [mijoz.md](mijoz.md).

## 1. Loyiha va talab

- O'qiladi: `CLAUDE.md`, shablon, `docs/PROJECT_MAP.md`, `docs/TZ.md`, `docs/DEPLOY.md`, compose va nginx fayllari.
- Aniqlanadi:
  - stek va auth usuli (cookie yoki JWT);
  - worker'lar soni;
  - Redis bormi;
  - ASGI server.
- Nima realtime bo'lishi aniqlanadi: hodisalar, xonalar, kim nimani ko'radi.
- WebSocket kerakligi [server.md](server.md), 1-bo'lim bo'yicha so'raladi. SSE yoki polling tanlansa, shu soddaroq yo'l quriladi va bu skill qolgan qadamlarni moslab bajaradi.

## 2. Rasmiy hujjat

- [server.md](server.md) dagi manbalar WebFetch bilan o'qiladi:
  - endpoint yoki consumer yozish;
  - auth va `Origin` validator;
  - channel layer;
  - pub/sub;
  - ping sozlamasi;
  - nginx naqshi;
  - test vositalari.
- O'qilmagan sahifa uchun: `integratsiya.md`, 1-bo'lim.

## 3. Reja

Plan mode'da reja tuziladi. Rejada bo'ladi:
- endpoint yoki consumer yo'llari;
- auth usuli;
- xabar turlari jadvali;
- xonalar va ruxsatlar;
- pub/sub sxemasi;
- heartbeat oralig'i;
- nginx o'zgarishi;
- yangi bog'liqliklar (`redis`, `channels`, `channels-redis`, ASGI server) va ularning muqobillari;
- testlar ro'yxati.

Tasdiqdan keyin branch: `feat/realtime`.

## 4. Qurish

1. Auth: tiket endpoint'i yoki cookie, `Origin`, xona ruxsatlari ([server.md](server.md), 2-bo'lim).
2. Protokol va limitlar (3-bo'lim).
3. Ulanishlar boshqaruvi va Redis pub/sub yoki channel layer (4-bo'lim).
4. Heartbeat va uzilishni tozalash (5-bo'lim).
5. Klient: ulanish moduli, qayta ulanish, yo'qolgan xabarlar, holat ko'rsatkichi ([mijoz.md](mijoz.md)).
6. Testlar: server ([server.md](server.md), 7-bo'lim) va klient ([mijoz.md](mijoz.md), 5-bo'lim). Har qadamdan keyin lint va testlar ishga tushiriladi.

## 5. Deploy

- nginx bloki [server.md](server.md), 6-bo'lim bo'yicha tayyorlanadi. Umumiy serverda `map` oldindan tekshiriladi.
- Compose: ASGI server buyrug'i, worker'lar soni, Redis servisi (`redis.md`, 8-bo'lim).
- Serverda hech narsa bajarilmaydi. Buyruqlar foydalanuvchiga beriladi (`prod.md`).

## 6. Yakunlash

- **`.env.example`:** `REDIS_URL`, ruxsat etilgan origin'lar.
- **`docs/PROJECT_MAP.md`:** kontraktga WebSocket yo'li, xabar turlari va yopilish kodlari yoziladi.
- **`docs/ARXITEKTURA.md`:** realtime sxemasi qisqacha.
- **`docs/CHANGELOG.md`:** yangi yozuv.
- Commit ruxsat bilan: `feat(realtime): WebSocket <vazifa>`. Keyin `/xavfsizlik` taklif qilinadi.

## Misol

```text
/realtime fastapi buyurtma holati jonli
/realtime django operator va mijoz chati
```

## Hisobot

`ish-tartibi.md`, 4-bo'lim. Qo'shimcha:
- xabar turlari va yopilish kodlari;
- serverda qo'llanadigan nginx va compose o'zgarishlari;
- qo'lda sinash: ikki brauzer oynasi, tarmoqni o'chirib-yoqish, server restart.
