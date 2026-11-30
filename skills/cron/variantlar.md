# Rejali vazifa variantlari

## 1. Dublikatga qarshi: uch qatlam

1. **Bitta scheduler.** Jadvalni faqat bitta jarayon yuritadi:
   - web ilovaning har bir worker'i (gunicorn, uvicorn `--workers`) o'z scheduler'ini ishga tushirmasligi kerak;
   - scheduler alohida jarayon yoki konteyner bo'ladi, yoki bitta nusxada ishlaydigan bot ichida turadi.
2. **Bir vaqtda bitta nusxa.** Vazifa oldingisi tugamasdan qayta boshlanmaydi:
   - APScheduler'da `max_instances=1` (standart);
   - tizim cron'da `flock -n`;
   - umumiy holatda PostgreSQL advisory lock (`pg_try_advisory_lock`). Hujjat: https://www.postgresql.org/docs/current/functions-admin.html#FUNCTIONS-ADVISORY-LOCKS
3. **Davr kaliti.** Vazifa natijasi davr uchun bir marta yoziladi:
   - `job_runs(nomi, davr, holat, boshlangan_at, tugagan_at)` jadvalida `UNIQUE(nomi, davr)`. Davr, masalan, `2026-11-23` yoki `2026-11-23T09`. `holat`: `jarayonda`, `tugadi`, `xato`;
   - vazifa boshida qator `jarayonda` holatida qo'shiladi. Mavjud `xato` qatori va maksimal vaqtdan uzoq osilib qolgan `jarayonda` qatori (jarayon o'lib qolgan) qayta `jarayonda` ga o'tkaziladi. `tugadi` holatidagi davr va hali ishlayotgan nusxa o'tkazib yuboriladi:

     ```sql
     INSERT INTO job_runs (nomi, davr, holat, boshlangan_at)
     VALUES (:nomi, :davr, 'jarayonda', now())
     ON CONFLICT (nomi, davr) DO UPDATE
       SET holat = 'jarayonda', boshlangan_at = now(), tugagan_at = NULL
       WHERE job_runs.holat = 'xato'
          OR (job_runs.holat = 'jarayonda'
              AND job_runs.boshlangan_at < now() - make_interval(secs => :max_soniya))
     RETURNING holat;
     ```

     Qator qaytmasa, vazifa shu davrda bajarilmaydi. Test: `xato` va eski `jarayonda` qatori qayta olinadi; yangi `jarayonda` va `tugadi` olinmaydi;
   - ish oxirida `holat = 'tugadi'`, `tugagan_at = now()`, xatoda `holat = 'xato'` yoziladi. Bir vaqtda bitta nusxani 2-band qulfi ta'minlaydi, `:max_soniya` vazifaning eng uzoq bajarilish vaqtidan katta bo'ladi;
   - ish faqat bazaga yozsa, `job_runs` qatori shu ish bilan bitta tranzaksiyada yoziladi: ish yiqilsa, qator ham qolmaydi;
   - xabar yuboradigan vazifada har bir qabul qiluvchi uchun ham belgi qo'yiladi. Shunda yiqilib qayta boshlangan vazifa xabarni ikki marta yubormaydi.

## 2. Variantlar

### APScheduler 3.x

Hujjat: https://apscheduler.readthedocs.io/en/3.x/userguide.html, FAQ: `/en/3.x/faq.html`, CronTrigger: `/en/3.x/modules/triggers/cron.html`

- **Scheduler turi:** asyncio ilovada (aiogram, FastAPI) `AsyncIOScheduler`, boshqa holatda `BackgroundScheduler`. Vaqt mintaqasi scheduler'da beriladi: `timezone=ZoneInfo("Asia/Tashkent")`.
- **Job ID:** har bir job'ga aniq `id` beriladi va `replace_existing=True` qo'yiladi. Hujjatga ko'ra, aks holda doimiy job store'da har qayta ishga tushishda job'ning yangi nusxasi paydo bo'ladi.
- **`max_instances`:** standart bo'yicha har bir job'dan bir vaqtda bittasi ishlaydi.
- **O'tkazib yuborilgan ishga tushishlar:** `coalesce` va `misfire_grace_time` server o'chiq bo'lgan vaqt uchun aniq sozlanadi.
- **CronTrigger:** `timezone` parametri bor. `from_crontab` dan foydalanilsa, hafta kunlari farq qiladi: APScheduler'da 0 dushanba, crontab'da yakshanba.
- **Bir nechta jarayon:** FAQ'ga ko'ra, bitta doimiy job store'ni ikki va undan ortiq jarayon ishlatsa, vazifalar ikki marta bajariladi. Scheduler alohida jarayonda turadi.
- **APScheduler 4.x:** pre-release. Rasmiy hujjat uni production'da ishlatmaslikni aytadi. API'si boshqacha (`AsyncScheduler`, `add_schedule`, hafta kuni 0 = yakshanba).

### Celery beat

Hujjat: https://docs.celeryq.dev/en/stable/userguide/periodic-tasks.html

- **Vaqt mintaqasi:** standart UTC, `timezone = "Asia/Tashkent"` sozlamasi bilan o'zgaradi. Django'da `TIME_ZONE` ishlatiladi yoki Celery uchun alohida `timezone`.
- **Jadval:** `beat_schedule` da `crontab(hour=9, minute=0)`.
- **Bitta beat:** hujjatga ko'ra bir vaqtda faqat bitta beat ishlashi kerak, aks holda vazifalar takrorlanadi. Compose'da `beat` alohida servis bo'ladi va bitta nusxada ishlaydi.
- **`django-celery-beat`:** jadval bazada saqlanadi. Hujjatga ko'ra, vaqt mintaqasi o'zgarganda u o'zi yangilanmaydi va qo'lda yangilanadi.

### django-crontab

Hujjat: https://github.com/kraiz/django-crontab

- README'da Django 1.8–2.0 uchun deb yozilgan. Yangi loyihada tavsiya qilinmaydi: tizim cron + management command ishlatiladi.
- Ishlatilsa:
  - `CRONJOBS = [('0 9 * * *', 'app.cron.vazifa')]`;
  - har o'zgarishdan keyin `python manage.py crontab add`;
  - `CRONTAB_LOCK_JOBS = True` (standart `False`);
  - `CRONTAB_COMMAND_PREFIX` orqali muhit o'zgaruvchilari.

### Tizim cron

Hujjat: https://manpages.ubuntu.com/manpages/noble/man5/crontab.5.html, https://manpages.ubuntu.com/manpages/noble/man1/flock.1.html

- Vazifa management command (`manage.py <buyruq>`) yoki CLI skript sifatida yoziladi va cron uni chaqiradi.
- **Vaqt:** cron server vaqtida ishlaydi. `Asia/Tashkent` da yozgi vaqt yo'q (UTC+5). Server UTC'da bo'lsa, 09:00 Toshkent = 04:00 UTC. `CRON_TZ` faqat serverdagi `man 5 crontab` uni qo'llab-quvvatlashini ko'rsatsa ishlatiladi.
- **Bir nusxa:** `flock -n` qulfni darhol ololmasa, kutmasdan chiqadi (chiqish kodi 1).

## 3. Cron qatori namunasi

Foydalanuvchi o'zi o'rnatadi (`crontab -e`). Umumiy serverda faqat o'z loyihasining qatori qo'shiladi.

```text
# <loyiha>: <vazifa>, har kuni 09:00 Toshkent (04:00 UTC)
0 4 * * * cd /opt/<loyiha> && flock -n /opt/<loyiha>/run/<vazifa>.lock docker compose -f docker-compose.prod.yml exec -T backend python manage.py <buyruq> >> /opt/<loyiha>/logs/cron.log 2>&1
```

- Qulf fayli loyiha papkasida, `/tmp` da emas: `run/` bir marta yaratiladi (`install -d -m 700 /opt/<loyiha>/run`). Umumiy serverda boshqa foydalanuvchi `/tmp` dagi shu nomli faylni oldindan ochib qulflab qo'ysa, `flock -n` har safar darhol chiqadi va vazifa jim bajarilmaydi.
- Log cron foydalanuvchisi yoza oladigan joyga yoziladi: loyiha papkasidagi `logs/` (oldindan yaratiladi). Root bo'lmagan foydalanuvchi `/var/log` ga yoza olmaydi, yo'naltirish xatosida esa buyruq umuman ishga tushmaydi. `/var/log` kerak bo'lsa, fayl bir marta root bilan yaratiladi: `sudo install -o <foydalanuvchi> -m 640 /dev/null /var/log/<loyiha>-cron.log`.

## 4. Compose'da scheduler servisi

```yaml
  scheduler:
    image: <loyiha>-backend:${IMAGE_TAG:?IMAGE_TAG .env da bo'lishi kerak}   # backend image'i
    command: python -m app.scheduler   # yoki: celery -A proj beat -l INFO
    restart: unless-stopped
    logging: *loglar
    environment:
      DATABASE_URL: "${DATABASE_URL:?DATABASE_URL .env da bo'lishi kerak}"
      # vazifaga kerakli qolgan nomlar shu ko'rinishda: <NOM>: "${<NOM>:?<NOM> .env da bo'lishi kerak}"
    depends_on:
      db:
        condition: service_healthy
```

- Deploy andozasidagidek (`~/.claude/skills/deploy/andozalar/docker-compose.prod.yml`): `env_file: .env` ishlatilmaydi, u bot tokeni, JWT va to'lov kalitlarini ham beradi va `docker inspect` da ko'rinadi. Log `logging: *loglar` bilan cheklangan. Image backend bilan bir xil teg bilan, shuning uchun yangilash va rollback'da birga almashadi.

Bu servisni ko'paytirmang (`--scale`, `replicas`): jadvalni faqat bitta nusxa yuritadi.
