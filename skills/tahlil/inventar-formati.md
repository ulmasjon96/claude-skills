# `docs/AUDIT-inventar.md` formati

`/tahlil` qamrovdagi har bir faylni shu yerda belgilaydi. Fayl `[x]` bo'lishi uchun `tekshiruvchi` uni oxirgi qatorigacha o'qiganini tasdiqlagan yoki bosh agent uni o'zi Read bilan oxirgi qatorigacha o'qigan bo'lishi kerak ([qamrov.md](qamrov.md), 4-bo'lim).

```markdown
# Audit inventari: <loyiha nomi>

- **Sana:** YYYY-MM-DD <!-- /tahlil qolgan: asl sana o'zgarmaydi, oxiriga ", to'ldirildi YYYY-MM-DD" -->
- **Git:** `<qisqa hash>` (`<branch>`) yoki "git yo'q"
- **Qamrov:** <o'qilgan> / <jami> fayl (<foiz>%), <jami qator> qator
- **Qismlar:** <N> ta

## Fayllar

| Holat | Fayl | Qatorlar | Qism | Natija |
| --- | --- | --- | --- | --- |
| [x] | `backend/app/main.py` | 120 | 1 · backend/app | 120/120 o'qildi |
| [~] | `frontend/src/generated.ts` | 5400 | 4 · frontend | 3000/5400: <sabab> |
| [ ] | `scripts/import.py` | 210 | 5 · scripts | 0/210: <sabab> |

## Ulanishlar

| # | Tur | A tomoni | B tomoni | Holat | Izoh yoki ID |
| --- | --- | --- | --- | --- | --- |
| 1 | 2 · API | `frontend/src/api/users.ts:12` `GET /users/{id}` | `backend/app/api/v1/users.py:40` | ✅ mos | |
| 2 | 8 · callback | `bot/keyboards/order.py:18` `ord:<id>:pay` | — | ❌ mos emas | A-003 |
| 3 | 2 · API | `frontend/src/api/report.ts:30` | — | ❔ tekshirib bo'lmadi | yo'l satrlardan yasalgan |
| — | 9 · import | ✅ 214 ta | | | ❌ va ❔ alohida qatorlarda |

## Qamrovdan tashqari

| Fayl yoki naqsh | Sabab |
| --- | --- |
| `node_modules/` | uchinchi tomon kodi |
| `frontend/package-lock.json` | lock fayl |
| `public/img/*.png` (12 ta) | binar fayl |
```

## Qoidalar

- **Ro'yxat manbasi:** `git ls-files --cached --others --exclude-standard` (yangi, hali `git add` qilinmagan fayllar ham), git bo'lmasa Glob. Qamrovdagi har bir fayl alohida qatorda turadi. Qamrovdan tashqaridagilar naqsh bo'yicha guruhlanishi mumkin.
- **Qatorlar soni** `wc -l` bilan olinadi. Oxirgi qatorda yangi qator belgisi bo'lmasa, Read 1 ta ko'p qator ko'rsatadi. Bu faqat +1 farq normal holat: `(N+1)/N` ham `[x]`. Kam (`(N-1)/N`) qisman `[~]`. Bo'sh fayl `0/0` — `[x]` ([qamrov.md](qamrov.md), 2-bo'lim).
- **`[x]` o'qildi:** `tekshiruvchi` javobida `N/N` tasdiqlangan yoki bosh agent faylni o'zi oxirgi qatorigacha o'qigan ("Natija" ustunida: "bosh agent o'qidi").
- **`[~]` qisman:** `k/N` qator o'qilgan, 0 < k < N. "Natija" ustunida qancha o'qilgani va sababi yoziladi.
- **`[ ]` o'qilmadi:** fayl javobda yo'q yoki `0/N`. "Natija" ustunida sababi yoziladi.
- **Sabab:** faqat texnik, aniq xato matni bilan ([qamrov.md](qamrov.md), 4-bo'lim).
- **Modul:** 150+ faylli loyihada "Qism" ustunida modul ham yoziladi: `7 · orders (2/3)`.
- **Qamrov foizi:** `[x]` qatorlar soni / jadvaldagi barcha qatorlar soni, butun songacha **pastga** yaxlitlanadi: 199/200 = 99%. 100% faqat barcha qatorlar `[x]` bo'lsa. 100% bo'lmasa, `AUDIT.md` dagi "Qamrov" qatorida ham ko'rsatiladi.
- **Ulanishlar:** `~/.claude/umumiy/fayllararo.md` dagi "Ulanishlar xaritasi" qoidasi bo'yicha. "Tur" ustunida bo'lim raqami va qisqa nomi turadi. Har tomon `fayl:qator` bilan, tomon yo'q bo'lsa `—`. ❌ qatorida topilma ID'si, ❔ qatorida sabab yoziladi. Ko'p elementli bo'limlarda (4, 5, 9, 11) ✅ lar bitta qatorda soni bilan.
