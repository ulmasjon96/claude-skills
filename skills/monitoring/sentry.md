# Sentry

Rasmiy hujjat:
- Python sozlamalari: https://docs.sentry.io/platforms/python/configuration/options/
- FastAPI: https://docs.sentry.io/platforms/python/integrations/fastapi/
- Django: https://docs.sentry.io/platforms/python/integrations/django/
- Integratsiyalar ro'yxati: https://docs.sentry.io/platforms/python/integrations/
- React: https://docs.sentry.io/platforms/javascript/guides/react/
- DSN haqida: https://docs.sentry.io/concepts/key-terms/dsn-explainer/

## 1. Python

- **Paket:** `sentry-sdk`, ruxsat bilan qo'shiladi.
- **Integratsiya:** FastAPI paketi o'rnatilgan bo'lsa, FastAPI integratsiyasi o'zi yoqiladi. Integratsiyalar ro'yxatida Django ham avtomatik yoqiladiganlar qatorida.
- **aiogram:** rasmiy ro'yxatda alohida integratsiya bormi, tekshiriladi. Bo'lmasa, xatolar umumiy error handler'da `sentry_sdk.capture_exception()` bilan yuboriladi.
- **`init`:** ilova yaratilishidan oldin chaqiriladi: Django'da settings'da, FastAPI'da `main.py` boshida.

```python
import sentry_sdk

sentry_sdk.init(
    dsn=settings.SENTRY_DSN or None,  # bo'sh bo'lsa SDK hech narsa yubormaydi
    environment=settings.APP_ENV,     # standart qiymati "production"
    release=settings.RELEASE,         # yoki SENTRY_RELEASE muhit o'zgaruvchisi
    traces_sample_rate=0.1,           # tracing kerak bo'lsa; production'da kichik qiymat
    before_send=tozalash,             # 3-bo'lim
)
```

## 2. Shaxsiy ma'lumot: SDK versiyasiga qarab

O'rnatilgan versiya `sentry_sdk.VERSION` yoki lock fayldan tekshiriladi:

| Versiya | Sozlama | Nima qilinadi |
| --- | --- | --- |
| 3.0 dan oldin | `send_default_pii` | `True` qilinmaydi (standart qiymati yoqilmagan) |
| 3.x | `data_collection` | Hujjatga ko'ra uning kalitlari standart bo'yicha **yoqilgan**: SDK foydalanuvchi va so'rov ma'lumotlarini yig'adi. Foydalanuvchi va so'rov ma'lumotiga oid kalitlar aniq o'chiriladi (masalan, `"user_info": False`). Kalitlar ro'yxati options sahifasidan olinadi |

Ikkalasi ham berilsa, 3.x da `send_default_pii` e'tiborga olinmaydi.

## 3. `before_send`

Hujjatga ko'ra, funksiya hodisani o'zgartirib qaytaradi yoki `None` qaytarib uni yubormaydi. Undan quyidagilar uchun foydalaniladi:

- `Authorization`, `Cookie` header'lari va so'rov tanasidagi `password`, `token`, `secret` kabi maydonlarni olib tashlash;
- kutilgan, keraksiz xatolarni (masalan, bot foydalanuvchisi botni bloklagani) yubormaslik.

## 4. React (frontend)

- **Paket:** `@sentry/react`, ruxsat bilan qo'shiladi.
- **Init:** `instrument.ts` faylida yoziladi va `main.tsx` da birinchi import bo'ladi.
- **DSN:** `VITE_SENTRY_DSN` dan olinadi. Hujjatga ko'ra, DSN'ni ochiq saqlash xavfsiz: u faqat yangi hodisa yuborishga ruxsat beradi.
- **Session Replay** ekran yozuvini yuboradi, shuning uchun faqat ruxsat bilan va matnni yashirish sozlamasi bilan yoqiladi.
- `tracesSampleRate` production'da kichik qiymat bilan beriladi.

## 5. Release va environment

- `RELEASE` deploy paytida git commit hash'idan olinadi (build argument yoki `.env`). Buyruq `docs/DEPLOY.md` ga yoziladi.
- Environment nomlari: `development`, `staging`, `production`.
- Testlarda DSN bo'sh bo'ladi, shuning uchun hech narsa yuborilmaydi.
