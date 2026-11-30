# Claude API (Anthropic)

Rasmiy hujjat: https://platform.claude.com/docs/en/. Pastdagi faktlar Python SDK sahifasidan o'qilgan. Kod yozishdan oldin ular yana bir bor tekshiriladi.

| Nima | Sahifa |
| --- | --- |
| Python SDK | `/cli-sdks-libraries/sdks/python` |
| Boshqa tillar (TypeScript, PHP ...) | `/cli-sdks-libraries/overview` |
| Joriy modellar va ID'lari | `/models/overview` |
| Narxlar (USD) | `/about-claude/pricing` |
| Xatolar va `request-id` | `/api/errors` |
| Rate limit va xarajat chegarasi | `/api/rate-limits` |
| Token sanash | `/build-with-claude/token-counting` |

## Python SDK

- **Paket:** `anthropic`. Client: `Anthropic()`, async: `AsyncAnthropic()`. Kalit `ANTHROPIC_API_KEY` muhit o'zgaruvchisidan olinadi.
- **Chaqiruv:** `client.messages.create(model=..., max_tokens=..., messages=[...])`. Javob matni `content` bloklaridagi `type == "text"` elementlardan olinadi.
- **Token:** `message.usage.input_tokens` va `message.usage.output_tokens`. Yuborishdan oldin sanash: `client.messages.count_tokens(...)`.
- **Timeout:**
  - standart qiymati 10 daqiqa;
  - `Anthropic(timeout=30.0)` yoki `client.with_options(timeout=...)` bilan o'rnatiladi;
  - timeout'da `APITimeoutError` chiqadi.
- **Retry:**
  - standart bo'yicha 2 marta, qisqa eksponensial backoff bilan;
  - qayta uriniladigan xatolar: ulanish xatosi, 408, 409, 429 va 500 dan yuqori;
  - `max_retries` bilan sozlanadi.
- **Xatolar:**
  - umumiy ota sinf: `APIError`;
  - `APIConnectionError`: serverga ulanib bo'lmadi;
  - `RateLimitError`: 429;
  - `APIStatusError`: boshqa 4xx/5xx, `status_code` va `response` bilan;
  - status bo'yicha: `BadRequestError` (400), `AuthenticationError` (401), `PermissionDeniedError` (403), `NotFoundError` (404), `ConflictError` (409), `UnprocessableEntityError` (422), `InternalServerError` (500 dan yuqori).
- **Request ID:** javobdagi `_request_id` xususiyati. U logga yoziladi.
- **Uzun so'rovlar:** katta `max_tokens` bilan streaming ishlatiladi (`client.messages.stream(...)`).
- **Mock:** SDK `httpx2` ishlatadi. `respx` kabi `httpx` mock'lari uning so'rovlarini sukut bo'yicha ko'rmaydi, shuning uchun testda client obyekti almashtiriladi.

## Rate limit

- 429 da `retry-after` header'i bo'lsa, SDK o'zi kutadi va qayta urinadi.
- Xarajat chegarasiga yetilganda 429 `retry-after` siz keladi va kirish tiklanmaguncha qayta urinishlar ham muvaffaqiyatsiz bo'ladi. Bu holat alohida ushlanadi (`qoidalar.md`, 3-bo'lim).

## Model va narx

- Model ID rasmiy `/models/overview` sahifasidan olinadi va `.env` dagi `AI_MODEL` da turadi. Kodga qattiq yozilmaydi.
- Narx `/about-claude/pricing` dan olinadi va `costs.py` ga manba sanasi bilan yoziladi.

## `.env.example`

```text
# Claude API
ANTHROPIC_API_KEY=
# Joriy model ID: https://platform.claude.com/docs/en/models/overview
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
