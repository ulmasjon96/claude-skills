# Kesh, rate limit va sessiyalar: naqshlar

Asos: `~/.claude/umumiy/redis.md` (kalitlar, TTL, atomik naqshlar, Redis ishlamasa). O'lchov: `~/.claude/skills/tezlik/olchov.md`.

Rasmiy manbalar:
- Django kesh: https://docs.djangoproject.com/en/stable/topics/cache/;
- Django sessiyalar: https://docs.djangoproject.com/en/stable/topics/http/sessions/;
- `on_commit`: https://docs.djangoproject.com/en/stable/topics/db/transactions/;
- Redis `SET`: https://redis.io/docs/latest/commands/set/;
- redis-py: https://redis.readthedocs.io/en/stable/.

## 1. Nimani keshlash mumkin

| Mos | Mos emas |
| --- | --- |
| Ko'p o'qiladigan, kam o'zgaradigan ma'lumot: katalog, sozlamalar, kurslar ro'yxati | Pul, balans, to'lov holati, ombor qoldig'i |
| Qimmat hisob-kitob: statistika, agregatlar | Ruxsatlar va rollar (qisqa TTL bilan, o'zgarganda darhol tozalanadigan bo'lsagina) |
| Tashqi API javobi, agar provayder siyosati ruxsat bersa (`/xarita`) | Foydalanuvchiga xos ma'lumot, agar kalitida user ID bo'lmasa |

Har kesh uchun yoziladi: kalit, TTL, qachon tozalanadi, eskirgan ma'lumot qancha vaqt ko'rinishi mumkin. Bu `/tezlik` naqshlari talabi.

## 2. Cache-aside

```python
import json
import logging
import random
from contextlib import suppress

from redis.exceptions import RedisError

log = logging.getLogger(__name__)


async def katalog(kesh, db, kategoriya_id: int):
    kalit = f"dokon:kesh:v1:katalog:{kategoriya_id}"
    try:
        qiymat = await kesh.get(kalit)
    except RedisError:                      # fail-open: kesh ishlamasa, bazadan
        log.warning("kesh o'qilmadi", exc_info=True)
        return await db_katalog(db, kategoriya_id)
    if qiymat is not None:
        return json.loads(qiymat)
    natija = await db_katalog(db, kategoriya_id)
    ttl = 300 + random.randint(0, 60)       # jitter: hamma kalit bir vaqtda eskirmasin
    with suppress(RedisError):
        await kesh.set(kalit, json.dumps(natija), ex=ttl)
    return natija
```

- **Django:** `cache.get(key)` va `cache.set(key, value, timeout)`. Backend: `django.core.cache.backends.redis.RedisCache`.
- **Format:** JSON, ya'ni o'qiladigan va versiyalanadigan. `pickle` faqat Django keshining ichki formati sifatida.
- **"Topilmadi" natijasi** ham keshlanadi, lekin qisqa TTL bilan va alohida belgi bilan, `None` bilan aralashtirilmaydi.

## 3. Invalidatsiya

- **Yozishdan keyin.** Ma'lumot o'zgarsa, tegishli kalitlar tranzaksiya muvaffaqiyatli tugagandan keyin o'chiriladi (Django'da `transaction.on_commit`). Aks holda eski ma'lumot keshga qaytib tushishi mumkin.
- **Ro'yxatlar.** Kalitlarni qidirib o'chirish o'rniga nom maydoni versiyasi ishlatiladi: `dokon:kesh:katalog:versiya` hisoblagichi oshiriladi va kalit `...:v{versiya}:...` ko'rinishida yasaladi. `KEYS` ishlatilmaydi.
- **Kesh tozalanadigan joylar ro'yxati** kalit yasaydigan funksiya yonida turadi. Yangi yozish yo'li qo'shilsa, shu ro'yxat yangilanadi.

## 4. Bir vaqtdagi qayta hisoblash (stampede)

Qimmat hisobda kesh eskirganda bir vaqtda ko'p so'rov kelsa, faqat bittasi qayta hisoblaydi. Bu `SET <qulf> <token> NX EX <soniya>` qulfi bilan qilinadi (`redis.md`, 4-bo'lim). Qolgan so'rovlar qisqa kutadi yoki eski qiymatni oladi. TTL jitter ham shu muammoni kamaytiradi.

## 5. Rate limit

- Naqsh va javob: `redis.md`, 5-bo'lim. Loyihada tayyor vosita (`django-ratelimit`, DRF throttling, `slowapi`) bo'lsa, o'sha ishlatiladi.
- **Qayerga qo'yiladi:** login, ro'yxatdan o'tish, parol tiklash, OTP (`/sms`), qidiruv va boshqa qimmat endpoint'lar (`xavfsizlik.md`, X-08).
- **Kalit:** autentifikatsiya qilingan foydalanuvchi uchun user ID, boshqalar uchun IP. IP nginx orqasida to'g'ri olinishi kerak: proksi header'iga faqat ishonchli proksidan kelganda ishoniladi.

## 6. Sessiyalar

- **Django:** `SESSION_ENGINE` qiymatlari `"django.contrib.sessions.backends.cache"` yoki `"django.contrib.sessions.backends.cached_db"`.
  - Hujjat ogohlantiradi: keshga asoslangan sessiya faqat Memcached yoki Redis bilan ishlatiladi.
  - `cached_db` ma'qulroq: Redis tozalansa ham, sessiya bazada qoladi.
  - Faqat `cache` tanlansa, Redis'dagi chiqarib yuborish siyosati sessiyalarni o'chirmasligi kerak.
- **FastAPI:** sessiya ID `secrets.token_urlsafe(32)` bilan yaratiladi va cookie'da turadi: `HttpOnly`, `Secure`, `SameSite`. Ma'lumot Redis'da TTL bilan saqlanadi.
  - Login'da ID yangilanadi (session fixation'dan himoya).
  - Logout'da kalit o'chiriladi.
- Sessiyada parol va token saqlanmaydi.

## 7. O'lchov va testlar

- KEYIN o'lchovi OLDIN bilan bir xil usulda qilinadi (`tezlik/olchov.md`). Kesh hit va miss hisoblagichi loglanadi. Yaxshilanmagan o'zgarish bekor qilinadi.
- **Testlar** (Redis soxta client bilan, vaqt soxtalashtiriladi):
  - hit va miss;
  - yozishdan keyin eski qiymat qaytmasligi;
  - TTL tugashi;
  - A foydalanuvchi B ning ma'lumotini ko'rmasligi;
  - Redis ishlamaganda bazadan o'qilishi;
  - rate limit `429`;
  - logout'dan keyin sessiya yaroqsizligi.
