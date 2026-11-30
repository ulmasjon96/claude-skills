# O'lchash usullari

## 1. Qoidalar

- O'lchov lokal yoki dev muhitda qilinadi. Production'da yuklama testi o'tkazilmaydi.
- Sharoit bir xil bo'ladi: bir xil ma'lumot hajmi, bir xil so'rov. Bir nechta o'lchov olinadi (3–5 marta), natijada median yoziladi.
- Raqam birligi bilan yoziladi: ms, so'rovlar soni, KB.
- Profiler, debug toolbar va bundle tahlilchisi kabi yangi vositalar faqat ruxsat bilan qo'shiladi.

## 2. Baza so'rovlari soni

**Django.** pytest-django fixture'lari (https://pytest-django.readthedocs.io/en/latest/helpers.html):

```python
import pytest


@pytest.mark.django_db  # usiz pytest-django bazaga murojaatni bloklaydi
def test_orders_list(client, django_assert_max_num_queries):
    with django_assert_max_num_queries(5) as captured:
        client.get("/api/v1/orders/")
    # captured.captured_queries[i]["sql"]: bajarilgan SQL
```

- `django_assert_num_queries(n)` aniq sonni tekshiradi. Ikkalasi ham `CaptureQueriesContext` ni o'raydi.
- `TestCase` da `with self.assertNumQueries(n):` ishlatiladi.

**SQLAlchemy.** `before_cursor_execute` hodisasi (https://docs.sqlalchemy.org/en/20/core/events.html):

```python
from sqlalchemy import event

sorovlar = []

def hisobla(conn, cursor, statement, parameters, context, executemany):
    sorovlar.append(statement)

event.listen(engine.sync_engine, "before_cursor_execute", hisobla)  # sinxron engine'da: engine
```

O'lchovdan keyin listener `event.remove(...)` bilan olib tashlanadi.

## 3. Javob vaqti va hajmi

Lokal server ishlab turgan holda:

```bash
for i in 1 2 3 4 5; do
  curl -s -o /dev/null -w '%{time_total}s %{size_download}B\n' "http://localhost:8000/<yo'l>"
done
```

Auth kerak bo'lsa, lokal test foydalanuvchisining tokeni ishlatiladi. Production tokeni ishlatilmaydi.

## 4. Python profili

- Standart kutubxona, loyiha Python'i bilan: `.venv/bin/python -m cProfile -s cumtime <skript yoki buyruq>`. Tizimdagi `python` loyiha bog'liqliklarini ko'rmaydi. Natijadagi eng yuqori 20 qator ko'riladi.
- Qisqa joyni o'lchash: `time.perf_counter()` bilan vaqtinchalik o'lchov. U commit'dan oldin olib tashlanadi.

## 5. Baza rejasi: `EXPLAIN`

Hujjat: https://www.postgresql.org/docs/current/sql-explain.html

- Faqat lokal yoki dev bazada: `EXPLAIN (ANALYZE, BUFFERS) <so'rov>;`.
- `ANALYZE` so'rovni **haqiqatan bajaradi**. `INSERT`, `UPDATE`, `DELETE` va `MERGE` uchun:

  ```sql
  BEGIN;
  EXPLAIN (ANALYZE, BUFFERS) <so'rov>;
  ROLLBACK;
  ```

- Nimaga qaraladi:
  - katta jadvalda `Seq Scan` va filter;
  - taxminiy va haqiqiy `rows` orasidagi katta farq;
  - `Sort` ning diskka tushishi;
  - eng qimmat tugun.
- So'rov matni 2-bo'limdagi `captured_queries` yoki `sorovlar` ro'yxatidan olinadi.

## 6. Frontend

- `npm run build` chiqishida har bir chunk hajmi ko'rinadi. Vite'ning `build.chunkSizeWarningLimit` standart qiymati 500 kB, siqilmagan hajm bo'yicha.
- `du -sh dist/assets` va `ls -lS dist/assets | head` bilan eng katta fayllar topiladi.
- Bundle tahlilchisi (masalan, `rollup-plugin-visualizer`) faqat ruxsat bilan qo'shiladi.
- Lighthouse va Network panelini foydalanuvchi Chrome DevTools'da o'zi ishga tushiradi va raqamlarni joylaydi.

## 7. Natija jadvali

```text
| # | Joy                   | Metrika          | OLDIN   | KEYIN  | Farq  |
| - | --------------------- | ---------------- | ------- | ------ | ----- |
| 1 | GET /api/v1/orders/   | so'rovlar soni   | 52      | 3      | -49   |
| 1 | GET /api/v1/orders/   | javob (median)   | 840 ms  | 95 ms  | -89%  |
```
