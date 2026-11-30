# Muhim kodni topish va ustuvorlik

## 1. Coverage (vosita o'rnatilgan bo'lsa)

Vositalar ishlatish qoidasi: `~/.claude/umumiy/ish-tartibi.md`, 3-bo'lim. Qidiruvda `node_modules`, `.venv`, `migrations`, `dist` o'tkazib yuboriladi.

| Stek | Buyruq | Kerak |
| --- | --- | --- |
| Python | `COVERAGE_FILE=<scratchpad>/.coverage .venv/bin/pytest --cov=<paket> --cov-report=term-missing` | `pytest-cov` |
| JS/TS | `node_modules/.bin/vitest run --coverage --coverage.reportsDirectory=<scratchpad>/coverage` | coverage provider |

Coverage fayllari scratchpad'ga yoziladi: repo ichidagi `.coverage` va `coverage/` `.gitignore` da bo'lmasa, `git status` ni buzadi va tasodifan commit'ga tushadi.

Coverage "qaysi qator bajarilmagan" ni ko'rsatadi, "qaysi xulq tekshirilmagan" ni emas. Shuning uchun natija 2-bo'limdagi naqshlar bilan birga ko'riladi.

## 2. Naqshlar

Qidiruv: `git grep -nIE '<naqsh>' -- <qamrov>`. Natijada funksiya yoki handler nomi olinadi. Jadvaldagi `\|` faqat Markdown jadvali uchun: buyruqda oddiy `|` yoziladi.

| Toifa | Ball | Naqsh (namuna) |
| --- | --- | --- |
| Pul | 5 | `amount\|price\|summa\|narx\|balance\|balans\|discount\|chegirma\|total\|payment\|tolov\|invoice\|Decimal\|round\(` |
| Auth va ruxsat | 5 | `login\|password\|parol\|token\|jwt\|permission\|has_perm\|is_admin\|ADMIN_IDS\|get_current_user\|permission_classes\|login_required\|role` |
| Webhook va tashqi kirish | 4 | `webhook\|callback\|signature\|sign\|hmac\|router\.(message\|callback_query)\|dp\.(message\|callback_query)` |
| Ma'lumotni o'zgartiruvchi | 3 | `\.(post\|put\|patch\|delete)\(\|def (create\|update\|delete)_\|\.save\(\|\.delete\(\|commit\(\)\|bulk_` |
| Fon vazifa | 3 | `add_job\|shared_task\|beat_schedule\|BaseCommand`. Django management command'lari yo'l bo'yicha ham olinadi: `git ls-files -- '*/management/commands/*.py'` (`git grep` yo'lni emas, mazmunni qidiradi) |
| Murakkab mantiq | 2 | ruff o'rnatilgan bo'lsa: `.venv/bin/ruff check --select C901 --exit-zero <qamrov>` |

O'tkazib yuboriladi: migratsiyalar, sozlamalar, avtomatik yaratilgan kod, `__init__.py`, oddiy admin ro'yxatdan o'tkazishlar.

## 3. Modul va test mosligi

- Python:
  - `app/services/payment.py` ↔ `tests/test_payment*.py` yoki `tests/services/test_payment.py`;
  - testlar ichida funksiya nomi qidiriladi: `git grep -n "<funksiya>" -- tests`.
- JS/TS: `Foo.tsx` ↔ `Foo.test.tsx`, `src/api/orders.ts` ↔ `orders.test.ts`.
- Natija: "yo'q" (hech qayerda chaqirilmaydi), "qisman" (bitta test bor, chegara yoki xato holati tekshirilmagan) yoki "bor".

## 4. Ball

`ball = toifa balli + 2 (test yo'q) yoki + 1 (qisman)`

Bir funksiya bir nechta toifaga kirsa, eng yuqori ball olinadi. Ro'yxat ball bo'yicha kamayish tartibida ko'rsatiladi. Teng bo'lsa, oxirgi o'zgargan kod oldinda turadi (`git log -1 --format=%cs -- <fayl>`).
