# Hodisa: triage, `docs/HODISALAR.md` va mijozga xabar

## 1. Triage

Buyruqlarni foydalanuvchi serverda bajaradi (`~/.claude/umumiy/prod.md`). `<...>` loyiha ma'lumotlari bilan almashtiriladi.

| Belgi | Ehtimoliy sabab | Keyingi tekshiruv |
| --- | --- | --- |
| Sayt ochilmaydi, 502 | Backend konteyneri to'xtagan yoki qayta ishga tushyapti, port noto'g'ri | `docker compose -f docker-compose.prod.yml ps`, backend loglari, nginx `error.log` |
| 504 yoki juda sekin | Sekin so'rov, baza yuklamasi, xotira yoki CPU yetmaydi | `docker stats --no-stream`, `free -m`, backend loglari |
| SSL xatosi | Sertifikat muddati tugagan | `sudo certbot certificates` |
| Bot javob bermaydi | Konteyner to'xtagan, token noto'g'ri, ikkita nusxa polling qilyapti (`Conflict`), webhook xatosi | bot loglari, `docker compose ps` |
| Disk to'lgan (`No space left on device`) | Loglar, backup'lar, Docker image'lari | `df -h`, `du -sh <BACKUP_DIR>` (`docs/DEPLOY.md`, standart `/var/backups/<loyiha>`), `docker system df` |
| Konteyner qayta-qayta ishga tushadi | Kod 137 (xotira yetmadi), konfiguratsiya xatosi | `docker compose ps`, loglar, `docker inspect --format '{{.State.ExitCode}}' <konteyner>` |
| Baza ulanmaydi | `db` konteyneri, `too many connections`, disk | `db` loglari, `docker compose ps` |
| Deploy'dan keyin ko'p 500 | Yangi koddagi xato yoki migratsiya | backend loglari, `git log --oneline -3`, rollback nomzodi |

- Webhook holati `getWebhookInfo` bilan tekshiriladi. Token buyruqqa ochiq yozilmaydi, muhit o'zgaruvchisidan olinadi. Natijani joylashda token yashiriladi.
- Disk tozalashda faqat shu loyihaning eski loglari, backup'lari va eski tegli image'lari (`<loyiha>-backend:<teg>`, rollback uchun oxirgi 3 tasi qoladi: `docs/DEPLOY.md`, "Yangilash") o'chiriladi, ⚠️ va tasdiq bilan. `docker system prune` ishlatilmaydi.

## 2. `docs/HODISALAR.md`

Fayl bo'lmasa, sarlavha va izoh bilan yaratiladi. Yangi yozuv izohdan keyin, eng tepaga qo'shiladi.

```markdown
# Hodisalar

<!-- Qoida: eski yozuvlarni o'zgartirmang. Yangi yozuv shu izohdan keyin, eng yangisi tepada.
Aybdor qidirilmaydi: odam emas, jarayon va tizim tahlil qilinadi. -->

## YYYY-MM-DD — <qisqa sarlavha>

- **Davomiyligi:** HH:MM – HH:MM (Toshkent), jami <N> daqiqa
- **Ta'siri:** <nima ishlamadi, kimlarga, nechta foydalanuvchi yoki buyurtma>
- **Kim aniqladi:** <monitoring | mijoz | o'zimiz>, <vaqt>
- **Asl sabab:** <dalil bilan: log, fayl:qator, buyruq natijasi>
- **Nima qilindi:** <rollback, qayta ishga tushirish, tiklash ...>
- **Ma'lumot yo'qoldimi:** <yo'q | qaysi davr>

### Vaqt chizig'i

| Vaqt | Voqea |
| --- | --- |

### Nima yaxshi ishladi va nima ishlamadi

- <...>

### Choralar

- [ ] <chora> — `/xato ...` | `/monitoring` | `/deploy`, muddat
```

Maxfiy qiymat, server IP manzili va shaxsiy ma'lumot yozilmaydi (`prod.md`, 3-bo'lim).

## 3. Mijozga xabar (rus tilida)

Qoidalar: `~/.claude/umumiy/mijoz-xabar.md`. Sabab aniq bo'lmaguncha taxmin aytilmaydi. Vaqt va'dasi faqat asosli bo'lsa beriladi.

**Boshida:**

```text
Здравствуйте! Сейчас <сайт / бот / приложение> работает с перебоями: <что не работает, простыми словами>. Мы уже занимаемся проблемой и сообщим, как только работа будет восстановлена.
```

**Tiklangandan keyin:**

```text
Здравствуйте! Работа <сайта / бота> восстановлена в <ЧЧ:ММ>. Перебой длился <N> минут. Причина: <простыми словами>. Данные <не пострадали | ...>. Чтобы это не повторилось, мы <мера>. Приносим извинения за неудобства.
```
