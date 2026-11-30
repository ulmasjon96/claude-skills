---
name: monitoring
description: Production kuzatuvini sozlaydi - /health endpoint (liveness va readiness), Docker healthcheck, uptime kuzatuvi (UptimeRobot yoki shunga o'xshash, siz sozlaysiz), Sentry (backend va frontend, shaxsiy ma'lumotsiz), xatolar haqida Telegram bot orqali xabar (chastota chegarasi bilan) va backup kuzatuvi (heartbeat va xato xabari). Natijani docs/MONITORING.md ga yozadi. Sentry va boshqa xizmatlar parametrlarini rasmiy hujjatdan o'qiydi. Qachon: birinchi deploy'dan oldin yoki keyin, yoki xatolar kech bilinayotgan bo'lsa.
argument-hint: "[health | sentry | telegram | uptime | backup | hammasi]"
disable-model-invocation: true
allowed-tools: Read(~/.claude/umumiy/**) Bash(git status *) Bash(git diff *) Bash(git log *) Bash(git branch *) Bash(git switch *) Bash(git add *) Bash(git commit *) Bash(git rev-parse *) Bash(python3 ~/.claude/hooks/maxfiy-tekshir.py *) WebFetch(domain:docs.sentry.io) WebFetch(domain:docs.docker.com) WebFetch(domain:uptimerobot.com) WebFetch(domain:core.telegram.org)
---

# /monitoring — health, uptime, Sentry va Telegram xabarlari

Qamrov: $ARGUMENTS. Bo'sh bo'lsa, `hammasi` deb olinadi.

Qoidalar `~/.claude/umumiy/` da:
- `ish-tartibi.md`: branch, commit, hisobot;
- `integratsiya.md`: rasmiy hujjat, kalitlar, loglash;
- `prod.md`: serverga ulanilmaydi, maxfiylik;
- `testlar.md`: testlar.

Tafsilotlar: [health.md](health.md), [sentry.md](sentry.md), [telegram-xabar.md](telegram-xabar.md). `docs/MONITORING.md` formati: [monitoring-formati.md](monitoring-formati.md).

## 1. Holat

- O'qiladi: `CLAUDE.md`, shablon, `docker-compose*.yml`, `docs/DEPLOY.md`, `docs/PROJECT_MAP.md`.
- Aniqlanadi: servislar (backend, bot, frontend, db), mavjud health endpoint, mavjud Sentry, logging sozlamasi, domen.
- Mavjud sozlama qaytadan yozilmaydi, faqat yetishmaydigan qism qo'shiladi.

## 2. Qamrov va reja

- AskUserQuestion (multiSelect) bilan so'raladi:
  - health va Docker healthcheck;
  - uptime kuzatuvi;
  - Sentry;
  - Telegram xabarlari;
  - backup kuzatuvi.
- Rasmiy hujjat WebFetch bilan o'qiladi (fayllardagi havolalar). **Sentry'da** o'rnatilgan SDK versiyasiga qarab shaxsiy ma'lumot sozlamasi tekshiriladi (`sentry.md`, 2-bo'lim).
- Kutubxonalar faqat ruxsat bilan qo'shiladi: `sentry-sdk`, `@sentry/react`.
- Branch: `feat/monitoring` (`ish-tartibi.md`, 1-bo'lim).

## 3. Qurish

Tanlangan qismlar shu tartibda quriladi, har biri testi bilan:

1. **Health:** `health.md`, 1–2-bo'limlar. Test: `/health` 200 qaytaradi. Baza ishlamasa, `/health/ready` 503 qaytaradi (mock bilan).
2. **Docker healthcheck:** `health.md`, 3-bo'lim. Healthcheck'lar `docker-compose.prod.yml` da, shuning uchun tekshiruv shu fayl bilan: `docker compose -f docker-compose.prod.yml config --quiet` (`--quiet` siz `.env` qiymatlari chiqadi). `-f` siz compose faqat dev faylini o'qiydi yoki u yo'q bo'lsa "no configuration file provided" beradi.
3. **Sentry:** `sentry.md`. Test: `before_send` maxfiy maydonlarni olib tashlaydi. DSN bo'sh bo'lsa, hech narsa yuborilmaydi.
4. **Telegram xabarlari:** `telegram-xabar.md`. Testlar:
   - bir xil xato takrorlansa, xabar bir marta ketadi;
   - uzun matn qisqartiriladi va maxfiy qiymat yashiriladi;
   - yuborish xatosi ilovani to'xtatmaydi.

5. **Backup kuzatuvi:** `~/.claude/umumiy/backup.md`, 6-bo'lim. Uptime xizmatida "push" (heartbeat) monitor siz yaratasiz, uning URL'i `BACKUP_PING_URL` ga yoziladi. Xato xabari 4-banddagi alert boti orqali ketadi. `backup.service` faqat `/etc/<loyiha>/backup.env` ni o'qiydi, shuning uchun `ALERT_BOT_TOKEN`, `ALERT_CHAT_ID` va `BACKUP_PING_URL` o'sha faylga ham yoziladi: faqat ilova `.env` ida bo'lsa, backup xatosi xabari kelmaydi. Backup sozlanmagan bo'lsa, avval `/backup` taklif qilinadi.

Har qadamdan keyin lint va testlar ishga tushiriladi.

## 4. Uptime kuzatuvi

Siz sozlaysiz: yo'riqnoma `health.md`, 4-bo'limda. Skill tashqi xizmatda akkaunt ochmaydi va hech narsani sozlamaydi.

## 5. Hujjat

- `docs/MONITORING.md` [monitoring-formati.md](monitoring-formati.md) bo'yicha yoziladi.
- `python3 ~/.claude/hooks/maxfiy-tekshir.py docs/MONITORING.md` bilan tekshiriladi.
- `docs/DEPLOY.md` ga deploy'dan keyingi tekshiruv qadamlari qo'shiladi: health holati, test xatosi, test xabari.

## 6. Yakunlash

- **`.env.example`:** `SENTRY_DSN`, `APP_ENV`, `RELEASE`, `ALERT_BOT_TOKEN`, `ALERT_CHAT_ID`, `VITE_SENTRY_DSN`. Faqat kerakli nomlar.
- **`docs/PROJECT_MAP.md`:** health yo'llari.
- **`docs/CHANGELOG.md`:** yangi yozuv.
- Commit ruxsat bilan: `feat(monitoring): <qismlar>`.

## Misol

```text
/monitoring
/monitoring sentry
```

## Hisobot

`ish-tartibi.md`, 4-bo'lim. Qo'shimcha:
- `.env` ga yoziladigan o'zgaruvchilar nomlari;
- siz qiladigan ishlar: uptime monitor, Sentry loyihasi va DSN, alert bot va chat ID;
- deploy'dan keyin serverda bajariladigan tekshiruv buyruqlari.
