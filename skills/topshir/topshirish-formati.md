# Topshirish hujjatlari va Kwork xabari

`/topshir` hujjatlarni aynan shu tuzilishda, rus tilida yozadi: `docs/TOPSHIRISH.md`, `docs/ADMIN.md` va `docs/BACKUP.md`. `<...>` o'rniga loyihadagi ma'lumot qo'yiladi.

````markdown
# <Название проекта> — документация для передачи

- **Дата передачи:** YYYY-MM-DD
- **Версия:** коммит `<короткий hash>` (ветка `<branch>`)

## Описание

<2–4 предложения: что делает проект и для кого.>

## Стек

- <язык и версия>
- <фреймворк, база данных, ключевые библиотеки>

## Локальный запуск

### Требования

- <например: Python 3.12+ и uv; Node.js 22+; PostgreSQL 15+>

### Установка

```bash
<команды>
```

### Запуск

```bash
<команды>
```

### Проверка (линтер и тесты)

```bash
<команды>
```

## Переменные окружения

Скопируйте `.env.example` в `.env` и заполните значения: `cp .env.example .env`.

| Переменная | Описание |
| --- | --- |
| `<ИМЯ>` | <для чего нужна, формат> |

## Деплой

<шаги деплоя или «Не настроено: деплой в рамках заказа не выполнялся.»>

## Что сделано

### <YYYY-MM-DD>

- <пункт из CHANGELOG на русском>

## Известные ограничения

- <пункт> или «Известных ограничений нет.»
````

## Hujjat qoidalari

- **Til:** barcha hujjatlar rus tilida yoziladi. Buyruqlar, fayl va o'zgaruvchi nomlari asl ko'rinishida qoladi.
- **Maxfiy qiymatlar:**
  - o'zgaruvchilar jadvalida faqat nom va izoh bo'ladi. `PORT=3000` kabi oddiy qiymat ham yozilmaydi;
  - token, parol, kalit, ulanish satri va server IP manzili hujjatga tushmaydi.
- **To'qima yo'q:** manbada yo'q ma'lumot o'rniga «Не настроено» yoki «Не указано» yoziladi.
- **Buyruqlar:** `README` yoki shablondagi buyruqlar aynan ko'chiriladi. Faqat server IP'si, host va server foydalanuvchisi `<SERVER>` bilan almashtiriladi: `ssh root@<IP>` emas, `ssh <SERVER>`. Loyihada ishlatilmagan vosita uchun buyruq qo'shilmaydi.
- **"Что сделано":**
  - `CHANGELOG.md` dagi yozuvlar sana bo'yicha, eng yangisi tepada, rus tiliga o'girib yoziladi;
  - ichki atamalar (`A-001` kabi audit ID'lari, branch nomlari) mijozga tushunarli so'zlar bilan almashtiriladi.
- **"Известные ограничения":** faqat foydalanuvchi `/topshir` ning 2-qadamida tasdiqlagan bandlar yoziladi.
- **`ADMIN.md`:** rollar, komandalar va admin sahifalari faqat koddan olinadi. Topilmagan vazifa yozilmaydi. Server IP va parollar yozilmaydi.
- **`BACKUP.md`:** servis va volume nomlari `docker-compose*.yml` dan olinadi. Parol buyruqqa yozilmaydi. "Автоматическое резервное копирование" real sozlamaga qarab bitta variant bilan yoziladi: `deploy/backup/` da `<loyiha>-backup.timer` bo'lsa (`/backup` shuni o'rnatadi, `docs/DEPLOY.md` dagi "Jadval" qatori) systemd timer, crontab bo'lsa cron qatori, hech biri bo'lmasa «Не настроено» va `/backup` tavsiya qilinadi. Timer bor joyda cron qatori yozilmaydi: administrator uni ham qo'shsa, backup ikki marta ishlaydi.
  - baza turi `docker-compose*.yml` dagi image'dan olinadi, backup va tiklash buyruqlari shu bazaga va `deploy/backup/` ga mos (PostgreSQL'da `~/.claude/umumiy/postgres.md`);
  - "Шифрование и ключ" bo'limi faqat `deploy/backup/` da age yoki gpg sozlamasi bo'lsa to'ldiriladi. Aks holda unda bitta qator bo'ladi: «Не настроено: копии не шифруются»;
  - manbada yo'q va'da (shifrlash, tashqi nusxa, saqlash muddati) yozilmaydi.

## `docs/ADMIN.md`: administrator yo'riqnomasi

````markdown
# <Название проекта> — инструкция администратора

## Вход и роли

- <как войти в админ-панель или какие команды бота доступны администратору>
- <роли и их права: из кода (ADMIN_IDS, роли пользователей, permission_classes)>
- <как добавить или удалить администратора>

## Ежедневные задачи

### <задача, например «Добавить товар»>

1. <шаг>
2. <шаг>

## Логи и состояние сервиса

```bash
<команда просмотра логов, например docker compose -f docker-compose.prod.yml logs -f --tail=100 backend>
<команда проверки состояния, например docker compose -f docker-compose.prod.yml ps>
```

## Перезапуск

```bash
<команда перезапуска сервиса>
```

## Частые проблемы

| Проблема | Что сделать |
| --- | --- |
| <симптом> | <действие> |
````

## `docs/BACKUP.md`: backup yo'riqnomasi

````markdown
# <Название проекта> — резервное копирование и восстановление

## Что сохраняется

- База данных <тип: PostgreSQL, MySQL, SQLite...> (`<сервис>`)
- Загруженные файлы (`<volume или папка>`) или «Не используются»
- Файл `.env`: хранится отдельно в надёжном месте, не в git

## Шифрование и ключ

<если шифрование настроено:>
- Копии зашифрованы открытым ключом: сервер может только шифровать, но не расшифровать
- Закрытый ключ хранится у <кого>, <где> (не на сервере). Без него восстановление невозможно

<если нет:> Не настроено: копии не шифруются

## Ручная резервная копия

```bash
<команда резервной копии для этой базы с именами сервисов проекта>
```

## Автоматическое резервное копирование

<один из вариантов, по реальной настройке на сервере:>
<systemd-таймер (/backup):> Таймер `<проект>-backup.timer`, каждый день в <время>. Проверка: `systemctl list-timers <проект>-backup.timer`, журнал: `journalctl -u <проект>-backup.service -n 50`.
<cron:> строка в crontab: `<строка cron>`
<не настроено:> Не настроено.

- Срок хранения: <N> дней
- Копия вне сервера: <куда и как часто> или «Не настроено»

## Восстановление

```bash
<команда восстановления для этой базы>
```

⚠️ Восстановление заменяет текущие данные. Перед восстановлением остановите приложение и сделайте свежую копию.

## Проверка резервной копии

<шаги тестового восстановления на локальном компьютере (deploy/backup/tiklash-sinov.sh), не на сервере; раз в месяц. Дата последней проверки: YYYY-MM-DD>
````

## Kwork xabari

```text
Здравствуйте, <имя>!

Работа по заказу «<название>» выполнена:
- <пункт 1>
- <пункт 2>
- <пункт 3>

Инструкция по установке, запуску и настройке — в файле docs/TOPSHIRISH.md.
Инструкция администратора — docs/ADMIN.md, резервное копирование — docs/BACKUP.md.

Пожалуйста, проверьте работу и примите заказ. Если появятся вопросы или понадобятся правки, напишите здесь, в чате.
```

## Xabar qoidalari

Umumiy qoidalar (ohang, texnik atamalar, Kwork va kontaktlar, maxfiy ma'lumot, ism): `~/.claude/umumiy/mijoz-xabar.md`. Topshirish xabariga xos qoidalar:

- **Hajm:** 500–800 belgi.
- **Bandlar:** 2–4 ta. Ularda texnik tafsilot emas, mijoz tushunadigan natija yoziladi: nima ishlaydi va nima qo'shildi.
- **Hujjatlar:** yozilmagan hujjatga havola qilingan qator yoki uning qismi olib tashlanadi.
