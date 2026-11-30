# Tashqi xizmatlar: to'lov, AI, monitoring va boshqa API'lar

Skill'lar shu qoidalarga tayanadi: `/tolov`, `/ai-qosh`, `/monitoring`, `/cron`, `/admin-panel`, `/sms`, `/rassilka`, `/xarita`, `/analitika`, `/fayl-yuklash` (S3). Loyiha `CLAUDE.md` faylidagi va shablondagi farqlar ustun turadi, lekin faqat format, buyruq va tilda: xavfsizlik va `.env` qoidalari bekor qilinmaydi.

## 1. Rasmiy hujjat: xotiradan yozilmaydi

- Metod nomlari, maydonlar, imzo formulasi, xato kodlari, model nomlari, narxlar va SDK parametrlari **kod yozishdan oldin** rasmiy sahifadan WebFetch bilan o'qiladi.
- O'qilgan sahifa manzili va sanasi `docs/ARXITEKTURA.md` ning "Tashqi xizmatlar" bo'limiga yoziladi.
- **Sahifa o'qilmasa** (bloklangan yoki JS bilan yuklanadigan sahifa): to'xta. Foydalanuvchidan sahifani brauzerda ochib, kerakli bo'limni chatga joylashini yoki provayder bergan spetsifikatsiya faylini berishini so'ra. Bo'sh joy taxmin bilan to'ldirilmaydi.
- Skill yordamchi fayllarida faqat barqaror tushunchalar turadi. Narx, model nomi va versiya kabi o'zgaruvchan faktlar har gal qayta o'qiladi.

| Xizmat | Rasmiy manba |
| --- | --- |
| Payme (Merchant API) | https://developer.help.paycom.uz/ |
| Click (Shop API) | https://docs.click.uz/ |
| Uzum Bank (Merchant, Checkout) | https://developer.uzumbank.uz/ |
| Telegram Payments | https://core.telegram.org/bots/payments |
| Telegram Bot API va cheklovlari | https://core.telegram.org/bots/api, https://core.telegram.org/bots/faq |
| Claude API | https://platform.claude.com/docs/en/ (SDK: `/cli-sdks-libraries/sdks/python`, modellar: `/models/overview`, narx: `/about-claude/pricing`, xatolar: `/api/errors`, limitlar: `/api/rate-limits`) |
| OpenAI API | https://github.com/openai/openai-python, https://developers.openai.com/api/docs/pricing, https://developers.openai.com/api/reference |
| Sentry | https://docs.sentry.io/ |
| UptimeRobot | https://uptimerobot.com/ |
| Eskiz (SMS) | https://eskiz.uz/, https://documenter.getpostman.com/view/663428/RzfmES4z. Sahifalar avtomatik o'qilmaydi (403 va faqat JS): spetsifikatsiya foydalanuvchidan so'raladi |
| Playmobile (SMS) | https://wiki.playmobile.uz/doku.php/ru/start, "Интеграция с сервисом API" → "Интеграция по HTTP" |
| Yandex Maps (JS API, Geocoder) | https://yandex.com/maps-api/docs/js-api/, https://yandex.com/maps-api/docs/geocoder-api/, kalit cheklovlari: https://yandex.ru/maps-api/docs/js-api/limit.html |
| Google Maps Platform | https://developers.google.com/maps/documentation/javascript/load-maps-js-api, https://developers.google.com/maps/documentation/geocoding/requests-geocoding, https://developers.google.com/maps/api-security-best-practices |
| Yandex Metrika | https://yandex.ru/support/metrica/code/counter-spa-setup.html, https://yandex.ru/support/metrica/objects/hit.html |
| Google Analytics 4 | https://developers.google.com/analytics/devguides/collection/ga4/single-page-applications, PII qoidalari: https://support.google.com/analytics/answer/6366371 |

## 2. Kalitlar va sozlamalar

- Kalit, token va maxfiy so'z faqat `.env` da turadi. `.env.example` ga **nomi** bo'sh qiymat va izoh bilan yoziladi: `PAYME_KEY=` `# kassa kaliti, kabinetdan`.
- Sozlama kodda `pydantic-settings`, Django `env(...)` yoki loyihadagi usul bilan o'qiladi. Kodda, logda va frontend'da (`VITE_`) maxfiy qiymat bo'lmaydi.
- Test (sandbox) va production kalitlari alohida o'zgaruvchilarda turadi.
- `.env` ga tegilmaydi: qaysi o'zgaruvchilar kerakligi hisobotda aytiladi, qiymatini foydalanuvchi o'zi yozadi.

## 3. Chiquvchi so'rovlar

- Har bir so'rovda timeout bor (ulanish va o'qish). Standart cheksiz yoki juda uzun timeout'ga ishonilmaydi.
- Retry faqat idempotent so'rovga yoki SDK'ning o'z mexanizmi bilan qilinadi: eksponensial backoff va jitter, ko'pi bilan 3 urinish. 429 da `retry-after` header'iga amal qilinadi. Header yo'q 429 limit tugaganini bildirishi mumkin: bunday holda retry qilinmaydi va foydalanuvchiga xabar beriladi.
- Bir vaqtdagi chaqiruvlar soni cheklanadi (semaphore yoki navbat), shunda bitta foydalanuvchi butun limitni egallab olmaydi.
- URL foydalanuvchidan yoki tenant sozlamasidan kelsa, so'rovdan oldin SSRF tekshiruvi: `xavfsizlik.md`, X-23.

## 4. Kiruvchi webhook

1. **Avval tekshiruv.** Imzo yoki auth birinchi qatorda tekshiriladi, `hmac.compare_digest` bilan. Xato bo'lsa, provayder protokolidagi xato javobi qaytadi va hech narsa o'zgarmaydi.
2. **Idempotentlik.** Provayder tranzaksiya ID'si bazada `UNIQUE`. Takroriy so'rovga birinchi so'rovdagi javob qaytadi, holat ikkinchi marta o'zgarmaydi.
3. **Server ma'lumotiga ishonch.** Summa, buyurtma va foydalanuvchi bazadagi qiymat bilan solishtiriladi. Klient yuborgan summaga ishonilmaydi.
4. **Bitta tranzaksiya.** Holat o'zgarishi bitta DB tranzaksiyasida, qator bloklanib (`select_for_update`, `with_for_update`) bajariladi.
5. **Tez javob.** Og'ir ish (xat, bildirishnoma, hisobot) fon vazifasiga o'tkaziladi.
6. **Audit.** Kiruvchi so'rov maxfiy maydonlarsiz saqlanadi yoki loglanadi: vaqt, metod, provayder ID, natija.
- Endpoint faqat HTTPS orqali ishlaydi. IP allowlist faqat provayder rasman e'lon qilgan ro'yxat bo'yicha qo'yiladi.
- Imzo tekshiruvining batafsil talablari (xom body, doimiy vaqtli solishtirish, replay, rotatsiya): `xavfsizlik.md`, X-24.

## 5. Test rejimi va testlar

- Sandbox yoki test kalitlari bilan qo'lda sinash qadamlari `docs/` ga yoziladi. Production kalitlari bilan sinov o'tkazilmaydi.
- Avtomatik testlarda tashqi xizmatga chiqilmaydi: [testlar.md](testlar.md), 5-bo'lim.
- Har bir metod, imzo xatosi, takroriy so'rov va noto'g'ri summa uchun alohida test yoziladi.

## 6. Loglash va foydalanuvchiga xabar

- Har chaqiruv loglanadi: xizmat, metod, status, davomiylik, provayder `request id`. Token, karta raqami, parol va `Authorization` header'i yozilmaydi. Shaxsiy ma'lumot minimal bo'ladi.
- Foydalanuvchiga texnik tafsilotsiz xabar ko'rsatiladi, loyihaning barcha tillarida (standart uz/ru/en, [i18n.md](i18n.md)). Masalan: "To'lov xizmati vaqtincha javob bermayapti. Birozdan keyin qayta urinib ko'ring."
