# OpenAI API

Rasmiy manbalar:

| Nima | Manzil |
| --- | --- |
| Python SDK (README: client, timeout, retry, xatolar) | https://github.com/openai/openai-python |
| API reference | https://developers.openai.com/api/reference |
| Narxlar | https://developers.openai.com/api/docs/pricing |

Pastdagi faktlar SDK README'sidan o'qilgan. "Tekshirilmagan" bandlar kod yozishdan oldin albatta o'qiladi.

## Python SDK

- **Client:** `OpenAI()`, async: `AsyncOpenAI()`. Kalit `OPENAI_API_KEY` muhit o'zgaruvchisidan olinadi.
- **Retry:**
  - ba'zi xatolar standart bo'yicha 2 marta, qisqa eksponensial backoff bilan qayta uriniladi;
  - qayta uriniladigan xatolar: ulanish xatosi, 408, 409, 429 va 500 dan yuqori;
  - `OpenAI(max_retries=0)` yoki `client.with_options(max_retries=5)` bilan sozlanadi.
- **Xatolar:**
  - hammasi `openai.APIError` dan meros oladi;
  - `APIConnectionError`: javob yo'q;
  - `APIStatusError`: `status_code` va `response` bilan;
  - status bo'yicha: `BadRequestError` (400), `AuthenticationError` (401), `PermissionDeniedError` (403), `NotFoundError` (404), `UnprocessableEntityError` (422), `RateLimitError` (429), `InternalServerError` (500 dan yuqori).
- **Request ID:** `_request_id` (`x-request-id` header'idan). U logga yoziladi.
- **Timeout (tekshirilmagan):** standart qiymati va timeout'dagi xato turi. README'ning "Timeouts" bo'limidan o'qiladi. Qiymat baribir client'da aniq yoziladi (`qoidalar.md`, 3-bo'lim).

## Token va narx

- **`usage` maydonlari (tekshirilmagan):** qaysi API (Responses yoki Chat Completions) ishlatilsa, o'sha javob obyektining `usage` tavsifi API reference'dan o'qiladi. Maydon nomlari kodga shu sahifaga qarab yoziladi.
- **Narx:** narxlar sahifasidan olinadi va `costs.py` ga manba sanasi bilan yoziladi.
- **Model:** rasmiy hujjatdagi joriy modellardan tanlanadi va `.env` dagi `AI_MODEL` da turadi.

## `.env.example`

```text
# OpenAI API
OPENAI_API_KEY=
# Joriy model: https://developers.openai.com/api/docs/pricing va API reference
AI_MODEL=
AI_TIMEOUT_SECONDS=60
AI_MAX_PARALLEL=5
AI_DAILY_LIMIT=20
# Har so'rov chegaralari: kiruvchi matn (belgi) va javob (token)
AI_MAX_INPUT_CHARS=4000
AI_MAX_OUTPUT_TOKENS=1024
# Barcha foydalanuvchilar uchun kunlik umumiy xarajat chegarasi (costs.py dagi valyutada)
AI_GLOBAL_DAILY_BUDGET=
```
