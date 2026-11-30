# `docs/AUDIT.md` formati

`/tahlil` faylni aynan shu tuzilishda yozadi, `/tuzat` esa ID va `Holat` qatorlariga tayanadi.

```markdown
# Audit: <loyiha nomi>

- **Sana:** YYYY-MM-DD <!-- /tahlil qolgan bilan to'ldirilsa: YYYY-MM-DD, to'ldirildi YYYY-MM-DD -->
- **Git:** `<qisqa hash>` (`<branch>`) yoki "git yo'q"
- **Qamrov:** <o'qilgan> / <jami> fayl (<foiz>%); qismlar: <qism 1>, <qism 2>, ... To'liq ro'yxat: `docs/AUDIT-inventar.md`
- **Natija:** 🔴 N · 🟡 N · 🟢 N

## Qamrov hisoboti

**QAMROV: TO'LIQ EMAS (X/Y).** Qolgan qismni tekshirish: `/tahlil qolgan`
<!-- 100% bo'lsa: **QAMROV: TO'LIQ (Y/Y).** -->

- **Fayllar:** X/Y fayl to'liq o'qildi (Z%); <N> qism, <M> modul. Qamrovdan tashqari: <N> fayl, ro'yxati inventarda.

| Holat | Fayl | O'qilgan | Sabab |
| --- | --- | --- | --- |
| [~] | `frontend/src/generated.ts` | 3000/5400 | <aniq xato matni> |
| [ ] | `scripts/import.py` | 0/210 | <aniq xato matni> |

### Ulanishlar

| Bo'lim | ✅ | ❌ | ❔ |
| --- | --- | --- | --- |
| 1 · env | 12 | 1 | 0 |
| 2 · API | 40 | 2 | 1 |

| Tur | A tomoni | B tomoni | Holat | ID yoki sabab |
| --- | --- | --- | --- | --- |
| 8 · callback | `bot/keyboards/order.py:18` | — | ❌ | A-003 |
| 2 · API | `frontend/src/api/report.ts:30` | — | ❔ | yo'l satrlardan yasalgan |

### Asboblar

| Asbob | Buyruq | Natija |
| --- | --- | --- |
| ruff | `.venv/bin/ruff check .` | ❌ 4 xato |
| tsc | `node_modules/.bin/tsc --noEmit` | ✅ 0 xato |
| mypy | — | ⏭️ o'rnatilmagan |
| pytest | `.venv/bin/pytest -q -p no:cacheprovider` | 🚫 ruxsat berilmadi |

## 🤖 Yaqinda qo'shilgan kirish nuqtalari

Davr: YYYY-MM-DD – YYYY-MM-DD, <N> commit, shundan 🤖 <N>. Tartib: `~/.claude/umumiy/xavfsizlik.md`, X-27.

| Kirish nuqtasi | Fayl | Commit | AI | Huquq | Egasi | Validatsiya | Topilma |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `POST /api/v1/orders` | `app/api/v1/orders.py:40` | `a1b2c3d` | 🤖 | ✅ | 🔴 | 🟡 | A-001, A-007 |

## 🔴 Kritik

### A-001 · <qisqa sarlavha>

- **Fayl:** `yo'l/fayl.py:42-48`
- **Turi:** xavfsizlik
- **Sabab:** <nima noto'g'ri va nega xavfli>
- **Yechim:** <aniq taklif>
- **Holat:** ⬜ ochiq

## 🟡 O'rta

### A-00N · ...

## 🟢 Past

### A-00N · ...

## Tuzatishlar tarixi

<!-- /tuzat shu yerga yangi yozuv qo'shadi, eng yangisi tepada -->

### YYYY-MM-DD · `<branch>` · <daraja va guruhlar yoki ID'lar>

- **1-guruh (A-00N, A-00M):** `<commit>` <nima tuzatildi>
```

## Qoidalar

- **"Tuzatishlar tarixi" yozuvi** har doim `### ` sarlavhasi bilan boshlanadi, ro'yxat bandi bilan emas: `/tahlil qolgan` Write'dan oldin va keyin shu sarlavhalarni sanaydi (`qamrov.md`, 6-bo'lim). Sarlavhasiz yozuv nazoratda 0 = 0 bo'lib, o'chib ketsa ham sezilmaydi.
- **ID'lar:** yozilgandan keyin o'zgarmaydi va bitta audit ichida qayta ishlatilmaydi. Yangi to'liq audit yana `A-001` dan boshlanadi, eskilari arxivda (`docs/AUDIT-<sana>.md`) qoladi. Commit xabari va CHANGELOG'dagi ID qaysi auditga tegishli ekani commit sanasidagi `AUDIT.md` ning `Sana` qatoridan aniqlanadi.
- **Dalil:** har bir topilmada `Fayl` qatori `yo'l:qator` yoki `yo'l:qator-qator` ko'rinishida bo'ladi. Fayllararo topilmada ikkala tomon yoziladi: `frontend/src/api/users.ts:12 ↔ backend/app/api/v1/users.py:40`. Dalilsiz topilma yozilmaydi.
- **`Turi` qiymatlari:** `xavfsizlik`, `xato`, `baza`, `unumdorlik`, `konfiguratsiya`, `test`, `sifat`, `imlo`, `fayllararo`.
- **`Holat` qiymatlari:** `⬜ ochiq`, `✅ tuzatildi (<commit>, YYYY-MM-DD)`, `⏭️ qoldirildi (<sabab>)`.
- **Ishonchi past topilma:** `Sabab` oxiriga `(ishonch past: qo'lda tekshiring)` qo'shiladi.
- **Maxfiy qiymatlar** (kalit, parol, token) yozilmaydi, ular `***` bilan yashiriladi.
- **Bo'sh daraja:** topilmasi yo'q daraja bo'limida `Topilma yo'q.` deb yoziladi.
- **"Qamrov hisoboti" bo'limi** har doim yoziladi, tartibi [qamrov.md](qamrov.md), 5-bo'limda. Qisman va o'qilmagan fayllar bo'lmasa, jadval o'rniga `Yo'q.` yoziladi. Ulanishlarning ikkinchi jadvalida faqat ❌ va ❔ qatorlari turadi, ✅ lar faqat inventarda. "Asboblar" jadvalida ishga tushirilgan, o'tkazib yuborilgan va ishlamagan har bir vosita bo'ladi. Belgilar: [asboblar.md](asboblar.md), 5-bo'lim.
- **"🤖 Yaqinda qo'shilgan" bo'limi** jadval, unda ID yo'q. Har 🔴 yoki 🟡 katak oddiy topilma sifatida daraja bo'limlarida A-ID bilan yoziladi va jadvaldagi "Topilma" ustunida shu ID turadi. Shunda `/tuzat` o'zgarishsiz ishlaydi. Davrda yangi kirish nuqtasi bo'lmasa: `Yangi kirish nuqtasi yo'q.`
