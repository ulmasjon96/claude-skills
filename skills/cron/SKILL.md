---
name: cron
description: Rejali (fon) vazifa qo'shadi - APScheduler (bot), Celery beat, django-crontab yoki tizim cron. Vaqt mintaqasi Asia/Tashkent, qayta ishga tushganda yoki bir nechta jarayonda dublikat bo'lmasligi (barqaror job id, bitta scheduler, davr kaliti, flock), har ishga tushishni va xatolarni loglash. Prod uchun cron qatori yoki compose servisini faqat tayyorlab beradi. Qachon: kunlik hisobot, eslatma, tozalash yoki sinxronlash kabi davriy ish kerak bo'lganda.
argument-hint: "[apscheduler | celery-beat | django-crontab | tizim-cron] [vazifa]"
disable-model-invocation: true
allowed-tools: Read(~/.claude/umumiy/**) Bash(git status *) Bash(git diff *) Bash(git log *) Bash(git branch *) Bash(git switch *) Bash(git add *) Bash(git commit *) Bash(git rev-parse *) WebFetch(domain:apscheduler.readthedocs.io) WebFetch(domain:docs.celeryq.dev) WebFetch(domain:github.com) WebFetch(domain:manpages.ubuntu.com) WebFetch(domain:www.postgresql.org)
---

# /cron — rejali vazifalar

Argumentlar: $ARGUMENTS

Qoidalar `~/.claude/umumiy/` da:
- `ish-tartibi.md`: branch, commit, hisobot;
- `integratsiya.md`: rasmiy hujjat;
- `testlar.md`: vaqt bilan ishlaydigan testlar (5-bo'lim);
- `prod.md`: serverga ulanilmaydi.

Variantlar va dublikatga qarshi usullar: [variantlar.md](variantlar.md).

## 1. Vazifa

Quyidagilar aniqlanadi, noaniq bo'lsa so'raladi:

- **Nima:** vazifa nima qiladi va natijasi kimga boradi.
- **Qachon:** jadval Toshkent vaqtida, masalan "har kuni 09:00", "har soatda".
- **Davomiyligi:** qancha ishlaydi va ikki nusxasi bir vaqtda ishlashi mumkinmi.
- **O'tkazib yuborilsa:** server o'chiq paytda o'tgan ishga tushish keyin bajariladimi yoki tashlab yuboriladimi.
- **Qayta bajarilsa:** bir davrda ikki marta bajarilsa nima buziladi (ikki marta xabar, ikki marta to'lov).

## 2. Variant

Stekka qarab tavsiya qilinadi (`variantlar.md`, 2-bo'lim) va AskUserQuestion bilan tasdiqlatiladi. Tavsiya birinchi turadi:

| Stek | Tavsiya |
| --- | --- |
| aiogram bot (bitta jarayon) | APScheduler 3.x `AsyncIOScheduler` bot jarayonida |
| Celery allaqachon bor | Celery beat |
| Django, Celery yo'q | Tizim cron + management command |
| FastAPI | Alohida `scheduler` jarayoni (APScheduler) yoki tizim cron + CLI skript |

- Variant hujjati WebFetch bilan o'qiladi. **APScheduler 4.x pre-release:** rasmiy hujjat uni production'da ishlatmaslikni aytadi.
- Yangi kutubxona faqat ruxsat bilan qo'shiladi.

## 3. Reja va branch

- Reja: vazifa funksiyasi, ro'yxatdan o'tkazish joyi, dublikatga qarshi usul (`variantlar.md`, 1-bo'lim), loglash, testlar va prod qadamlari.
- Branch: `feat/cron-<vazifa>` (`ish-tartibi.md`, 1-bo'lim).

## 4. Qurish

1. **Vazifa funksiyasi** alohida modulda yoziladi. Joriy vaqt parametr sifatida beriladi, scheduler'ga bog'liq emas.
2. **Vaqt:** jadval `Asia/Tashkent` da. Bazada vaqt UTC'da (timezone-aware), ko'rsatishda Toshkent vaqtiga aylantiriladi.
3. **Dublikatga qarshi:** variantga mos usullar va davr kaliti (`variantlar.md`, 1-bo'lim).
4. **Loglash:** boshlanish, tugash, davomiylik, natija soni. Xato `logger.exception` bilan yoziladi. `/monitoring` dagi Telegram xabari bo'lsa, xato unga ham ulanadi.
5. **Ro'yxatdan o'tkazish:** variant bo'yicha.

Har qadamdan keyin lint va testlar ishga tushiriladi.

## 5. Testlar

- Vazifa funksiyasi aniq `now` bilan ishlaydi va kutilgan natijani beradi.
- Bir davrda ikkinchi chaqiruv hech narsa qilmaydi (davr kaliti).
- Xato loglanadi va keyingi ishga tushishni to'xtatmaydi.
- Ro'yxatdan o'tkazish: job ID'lari barqaror va noyob, jadval Toshkent vaqtida.

## 6. Production

Serverga ulanilmaydi. Buyruqlar tayyorlanadi va `docs/DEPLOY.md` ga qo'shiladi:

- server vaqt mintaqasi: `timedatectl` yoki `date`;
- variant bo'yicha cron qatori yoki compose'dagi `scheduler` servisi (`variantlar.md`, 3–4-bo'limlar);
- tekshiruv: log'da birinchi ishga tushish ko'rinadi.

## 7. Yakunlash

- **`.env.example`:** yangi o'zgaruvchilar (masalan, `SCHEDULER_ENABLED`), faqat nomlari.
- **`docs/PROJECT_MAP.md`:** fon vazifalari ro'yxati: nomi, jadvali, fayli.
- **`docs/CHANGELOG.md`:** yangi yozuv.
- Commit ruxsat bilan: `feat(cron): <vazifa>`.

## Misol

```text
/cron apscheduler har kuni 09:00 da qarzdorlarga eslatma
/cron tizim-cron har tunda eski sessiyalarni tozalash
```

## Hisobot

`ish-tartibi.md`, 4-bo'lim. Qo'shimcha:
- jadval Toshkent vaqtida va server vaqtida;
- dublikatga qarshi qaysi usullar qo'llangani;
- serverda bajariladigan buyruqlar.
