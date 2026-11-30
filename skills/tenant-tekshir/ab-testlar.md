# A/B izolyatsiya testlari: andozalar

Holatlar ro'yxati: `~/.claude/umumiy/multi-tenant.md`, 8-bo'lim. Quyidagi kod namunalar: nomlar, fixture'lar va handler imzolari loyihaning `conftest` va kod uslubiga moslanadi. Haqiqiy tarmoq va production baza ishlatilmaydi (`~/.claude/umumiy/testlar.md`, 5–6-bo'limlar).

## 1. Fixture: ikki tenant

- Ikki tenant (A, B), har birida bitta foydalanuvchi va har resursdan kamida bitta yozuv.
- A uchun autentifikatsiyalangan klient: token, sessiya yoki tekshirilgan `initData`.
- B yozuvlarining ID'lari lug'atda, masalan `{"order_b": ..., "product_b": ...}`. A'ning ham: `order_a`.
- **Ijobiy nazorat:** har "B ko'rinmaydi" tekshiruvi juft "A'ning o'zinikisi ko'rinadi" bilan. Busiz yo'l xato, fixture bo'sh yoki ma'lumot ko'rinmay qolsa ham test o'tadi va hech narsani isbotlamaydi.
- Baza RLS sinovi uchun **ilova roli** bilan ulanadi, superuser bilan emas. RLS testi alohida ulanish ochadi: fixture yozuvlari **commit qilingan** bo'ladi (commit qilinmagan tranzaksiyani boshqa ulanish RLS'siz ham ko'rmaydi), test oxirida o'chiriladi.

## 2. FastAPI: begona obyekt (matritsa)

```python
import pytest
from httpx import ASGITransport, AsyncClient

BEGONA = [  # (metod, yo'l ilovadagidek, tana)
    ("GET", "/api/v1/orders/{order_id}", None),
    ("PATCH", "/api/v1/orders/{order_id}", {"status": "cancelled"}),
    ("DELETE", "/api/v1/orders/{order_id}", None),
]


@pytest.fixture
async def client_a(app, token_a):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test",
                           headers={"Authorization": f"Bearer {token_a}"}) as c:
        yield c


TESHIKLAR = {}  # (metod, yo'l): "T-00N: sabab". Faqat ruxsat bilan, tuzatilgach olib tashlanadi


@pytest.mark.parametrize("metod,yol,tana", BEGONA)
async def test_tenant_b_obyekti_rad_etiladi(request, client_a, session, order_b, metod, yol, tana):
    if (metod, yol) in TESHIKLAR:  # belgi faqat salbiy testda: BEGONA oddiy kortejlar
        request.applymarker(pytest.mark.xfail(strict=True, reason=TESHIKLAR[(metod, yol)]))
    oldingi = order_b.status
    javob = await client_a.request(metod, yol.format(order_id=order_b.id), json=tana)
    assert javob.status_code in (403, 404)
    await session.refresh(order_b)  # DELETE o'tib ketgan bo'lsa, shu yerda yiqiladi
    assert order_b.status == oldingi  # B'ning ma'lumoti o'zgarmagan


@pytest.mark.parametrize("metod,yol,tana", BEGONA)
async def test_oz_obyekti_ochiladi(client_a, order_a, metod, yol, tana):  # ijobiy nazorat
    javob = await client_a.request(metod, yol.format(order_id=order_a.id), json=tana)
    assert javob.status_code in (200, 204)  # aks holda yuqoridagi 404 yo'l xatosidan ham bo'lishi mumkin
```

Har resurs (buyurtma, mahsulot, fayl) uchun o'z `BEGONA` ro'yxati, A va B obyekti fixture'lari bo'ladi.

Yiqilgan holat T-ID bilan belgilanadi (faqat ruxsat bilan): `BEGONA` o'zgarmaydi, yozuv `TESHIKLAR` ga qo'shiladi.

```python
TESHIKLAR = {("GET", "/api/v1/orders/{order_id}"): "T-001: orders detail egasini tekshirmaydi"}
```

`pytest.param(..., marks=pytest.mark.xfail(strict=True))` ni `BEGONA` ichiga qo'yma: shu ro'yxat bilan parametrlangan ijobiy nazorat (`test_oz_obyekti_ochiladi`) 200 oladi va strict xfail XPASS bo'lib yiqiladi, 4-bo'limdagi `for m, y, _ in BEGONA` esa `ParameterSet` da buziladi. Teshik tuzatilgach (`/xato`), yozuv `TESHIKLAR` dan olib tashlanadi.

## 3. Ro'yxat, qidiruv, eksport

```python
async def test_buyurtmalar_royxatida_b_yoq(client_a, order_a, b_idlar):
    javob = await client_a.get("/api/v1/orders", params={"limit": 1000})
    assert javob.status_code == 200
    idlar = {str(x["id"]) for x in javob.json()["items"]}  # str: int ID'da ham solishtirish ishlaydi
    assert str(order_a.id) in idlar  # ijobiy nazorat: A'ning o'zinikisi ro'yxatda
    assert str(b_idlar["order_b"]) not in idlar
```

Yaratishda tanadagi begona tenant:

```python
async def test_yaratishda_tanadagi_tenant_inobatga_olinmaydi(client_a, tenant_a, tenant_b):
    javob = await client_a.post("/api/v1/orders", json={"tenant_id": str(tenant_b.id), "items": []})
    assert javob.status_code in (201, 400, 403, 422)
    if javob.status_code == 201:
        assert javob.json()["tenant_id"] == str(tenant_a.id)
```

## 4. Qamrov testi

Ilovadagi barcha marshrutlar matritsa yoki ochiq marshrutlar ro'yxatida bo'lishi kerak. Yangi endpoint qo'shilib, testga kiritilmasa, test yiqiladi.

```python
from fastapi.routing import APIRoute

ROYXAT_TESTLARI = [("GET", "/api/v1/orders")]  # 3-bo'limdagi ro'yxat testlari
OCHIQ = {("GET", "/health"): "monitoring", ("POST", "/api/v1/auth/login"): "kirish"}


def test_har_marshrut_tenant_testida(app):
    tekshirilgan = {(m, y) for m, y, _ in BEGONA} | set(ROYXAT_TESTLARI) | set(OCHIQ)
    yetishmaydi = [(m, r.path) for r in app.routes if isinstance(r, APIRoute)
                   for m in r.methods if (m, r.path) not in tekshirilgan]
    assert not yetishmaydi, f"tenant testi yo'q: {yetishmaydi}"
```

Django/DRF'da marshrutlar `get_resolver().url_patterns` orqali yig'iladi. Usul loyihadagi Django versiyasi hujjatidan tekshiriladi.

## 5. aiogram: begona `callback_data`

```python
from unittest.mock import AsyncMock


async def test_b_buyurtmasini_bekor_qilib_bolmaydi(session, user_a, order_b):
    cb = AsyncMock()
    cb.from_user.id = user_a.tg_id
    data = OrderCb(action="cancel", order_id=order_b.id)
    await cancel_order(cb, callback_data=data, session=session)
    await session.refresh(order_b)
    assert order_b.status == "new"  # o'zgarmagan
    cb.answer.assert_awaited()       # foydalanuvchiga javob berildi
```

## 6. RLS

```python
from sqlalchemy import text


# order_a va order_b fixture'lari commit qilingan (1-bo'lim): aks holda app_engine ulanishi ularni
# RLS'siz ham ko'rmaydi va `== 0` hech narsani isbotlamaydi.
async def test_rls_begona_qatorlar_korinmaydi(app_engine, tenant_a, order_a, order_b):
    soni = text("SELECT count(*) FROM orders WHERE id = :id")
    async with app_engine.begin() as conn:  # ilova roli, superuser emas
        await conn.execute(text("SELECT set_config('app.tenant_id', :t, true)"), {"t": str(tenant_a.id)})
        assert await conn.scalar(soni, {"id": order_a.id}) == 1  # ijobiy nazorat
        assert await conn.scalar(soni, {"id": order_b.id}) == 0


async def test_rls_kontekstsiz_hech_narsa_korinmaydi(app_engine, tenant_a, order_a):
    async with app_engine.begin() as conn:  # ijobiy nazorat: kontekst bilan qatorlar bor
        await conn.execute(text("SELECT set_config('app.tenant_id', :t, true)"), {"t": str(tenant_a.id)})
        assert await conn.scalar(text("SELECT count(*) FROM orders")) > 0
    async with app_engine.begin() as conn:  # yangi tranzaksiya: kontekst yo'q (pool'dagi o'sha ulanish ham)
        assert await conn.scalar(text("SELECT count(*) FROM orders")) == 0
```

## 7. Nomlar va joylashuv

- Fayl: `tests/test_tenant_izolyatsiya.py` yoki loyiha uslubidagi joy, bot uchun `tests/test_tenant_bot.py`.
- Nom: `test_<kirish_nuqtasi>_tenant_b_rad_etiladi`. Matritsadagi har qator `pytest` hisobotida alohida ko'rinadi.
- `xfail` faqat T-ID va ruxsat bilan, doim `strict=True`.
