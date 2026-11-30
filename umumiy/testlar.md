# Testlar: vositalar, ustuvorlik va qoidalar

Skill'lar shu qoidalarga tayanadi: `/test-yoz`, `/refaktor`, `/tezlik`, `/yangilash`, `/tolov`, `/ai-qosh`, `/cron`. Ishga tushirish buyruqlari loyiha `CLAUDE.md` faylida va shablonda turadi. Vositalarni ishlatish rejimi: [ish-tartibi.md](ish-tartibi.md), 3-bo'lim.

## 1. Vositalar

| Stek | Vosita | Izoh |
| --- | --- | --- |
| Python | `pytest` | Asosiy vosita |
| Python, async (aiogram, FastAPI) | `pytest-asyncio` | `async def` testlar uchun |
| Django | `pytest-django` | Test bazasi, `client`, `django_assert_num_queries` |
| FastAPI | `httpx.AsyncClient` va ilova transporti | Server ishga tushirilmaydi |
| React, TS | `vitest` + Testing Library | Komponent va hook'lar |
| PHP | `phpunit` | Faqat composer bo'lsa |

Vosita o'rnatilmagan bo'lsa, uni o'rnatish ruxsat bilan taklif qilinadi: nomi, nega kerakligi va muqobili aytiladi.

## 2. Ustuvorlik: avval nima test qilinadi

1. **Pul:** to'lov, balans, hisob-kitob, chegirma, narx, yaxlitlash.
2. **Kirish va ruxsatlar:** login, token, rollar, begona obyektga kirish (IDOR).
3. **Tashqaridan keladigan so'rovlar:** webhook, callback, Telegram update handler'lari.
4. **Ma'lumotni o'zgartiradigan kod:** POST/PUT/DELETE endpoint'lari, admin amallari, fon vazifalari.
5. **Murakkab biznes mantiq:** shartlar ko'p bo'lgan funksiyalar, holat mashinalari.
6. Qolgan kod.

## 3. Yaxshi test

- Bitta test bitta xulqni tekshiradi. Tuzilishi: tayyorlash, bajarish, tekshirish.
- Nomi xulqni aytadi: `test_payme_create_rejects_wrong_amount`.
- Chegara holatlari: 0, manfiy, juda katta, bo'sh, `None`, takroriy so'rov, boshqa foydalanuvchi.
- Testlar bir-biriga bog'liq emas va istalgan tartibda o'tadi.
- Mock faqat tizim chegarasida ishlatiladi (tarmoq, vaqt, tashqi SDK). Ichki funksiyalar mock qilinmaydi.

## 4. Xulqni qotiruvchi test

Refaktor, yangilash yoki tezlashtirishdan oldin, kod testsiz bo'lsa yoziladi:

- kodning **hozirgi** natijasi yozib qo'yiladi, hatto u xato ko'rinsa ham;
- xato ko'ringan natija `# HOZIRGI XULQ: ... (xato bo'lishi mumkin)` izohi bilan belgilanadi va hisobotda aytiladi. U shu vazifada tuzatilmaydi;
- test o'zgarishdan oldin o'tishi va keyin ham o'tishi kerak.

## 5. Tashqi xizmatlar, vaqt va tasodif

- **Haqiqiy tarmoqqa chiqilmaydi.**
  - `httpx` uchun `httpx.MockTransport` ishlatiladi; `respx` faqat ruxsat bilan.
  - SDK (Anthropic, OpenAI, Sentry) HTTP darajasida emas, client obyektini almashtirib (dependency) mock qilinadi.
  - aiogram uchun `Bot` obyektining metodlari mock qilinadi.
- **Vaqt:** joriy vaqt funksiyaga parametr yoki dependency sifatida beriladi. `time-machine` kabi kutubxona faqat ruxsat bilan. Vaqt mintaqasi testda aniq yoziladi (`Asia/Tashkent`).
- **Tasodif:** seed qo'yiladi yoki generator parametr qilib beriladi.

## 6. Baza

- Test faqat alohida test bazasida ishlaydi:
  - `pytest-django` o'zi yaratadi;
  - SQLAlchemy uchun alohida `DATABASE_URL` va har testdan keyin rollback qiladigan fixture.
- Dev yoki production bazada test ishga tushirilmaydi.
- **Testlarni ishga tushirishdan oldin** (har skill'da birinchi test chaqiruvidan oldin, bir marta) test sozlamasi o'qiladi va baza ajratilgani tekshiriladi. Qiymat emas, faqat o'zgaruvchi nomlari ko'rsatiladi:
  - pytest: `conftest.py`, `pytest.ini` yoki `pyproject.toml` (`TEST_DATABASE_URL`, `test_` prefiksi, `sqlite://`, testcontainers);
  - JS (vitest, jest): `vitest.config.*`, `jest.config.*`, `setupFiles` va `package.json` dagi test skripti: qaysi `DATABASE_URL`;
  - PHP (phpunit): `phpunit.xml` dagi `<env name="DB_DATABASE">` yoki `DB_CONNECTION=sqlite`;
  - Go: testdagi `TEST_DATABASE_URL`, testcontainers, baza bo'lmasa `t.Skip`.
- Ajratilmagan bo'lsa yoki aniqlab bo'lmasa, testlar ishga tushirilmaydi: AskUserQuestion "`<ENV nomi>` lokal test bazasiga qaraydimi?". `.env` o'qilmaydi, javobni foydalanuvchi beradi. Sababi: `.env` dev yoki production bazaga qarasa, fixture'dagi `drop_all` yoki `TRUNCATE` ma'lumotni o'chiradi. `/tahlil` va `/topshir` dagi tartib: `~/.claude/skills/tahlil/asboblar.md`, 4-bo'lim.
- So'rovlar sonini tekshirish:
  - Django: `django_assert_num_queries` (pytest-django) yoki `assertNumQueries`;
  - SQLAlchemy: `before_cursor_execute` hodisasi bilan hisoblagich.

## 7. Qoidalar

- Testni o'chirib, `skip` yoki `xfail` qilib yoki assert'ni bo'shatib natija "yashil" qilinmaydi. `xfail(strict=True)` faqat sabab izohi va foydalanuvchi ruxsati bilan qo'yiladi.
- Ba'zan o'tib, ba'zan yiqiladigan (flaky) test topilsa, u alohida aytiladi. Takroriy ishga tushirish bilan yashirilmaydi.
- **Coverage** faqat vosita o'rnatilgan bo'lsa o'lchanadi:
  - Python: `pytest --cov` (`pytest-cov`);
  - JS: `vitest run --coverage` (coverage provider).
  O'rnatish ruxsat bilan.
- Testdan keyin `python3 ~/.claude/hooks/git-toza.py` tekshiriladi (sandbox placeholder'larisiz `git status --short`). Testlar repo ichiga fayl yozmasligi kerak.
