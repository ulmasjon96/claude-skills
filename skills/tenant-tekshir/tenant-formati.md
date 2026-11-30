# `docs/TENANT.md` formati

`/tenant-tekshir` faylni shu tuzilishda yozadi. `/xato` T-ID bo'yicha tuzatgach, `Holat` qatorini va "Tuzatishlar tarixi" bo'limini yangilaydi.

```markdown
# Tenant izolyatsiyasi: <loyiha nomi>

- **Sana:** YYYY-MM-DD
- **Git:** `<qisqa hash>` (`<branch>`)
- **Profil:** tenant `<Model>`, ajratish ustuni `<ustun>`, RLS <ha | yo'q | qisman>
- **Qamrov:** <N> ta kirish nuqtasi: ✅ N · 🔴 N · 🟡 N · 🟢 N · ➖ N (yig'indi N ga teng)
- **Testlar:** <N> ta: o'tdi N, xfail N

## Kirish nuqtalari

| # | Kirish nuqtasi | Tenant qayerdan | Egasi tekshiruvi | Test | Natija |
| --- | --- | --- | --- | --- | --- |
| 1 | `GET /api/v1/orders/{id}` `app/api/v1/orders.py:42` | token | yo'q | `test_tenant_izolyatsiya.py::...` (xfail T-001) | 🔴 MT-02 |

## RLS

| Jadval | Tenant ustuni | ENABLE | FORCE | Siyosat | Natija |
| --- | --- | --- | --- | --- | --- |

- Ilova roli: `<rol>`, superuser <ha | yo'q>, BYPASSRLS <ha | yo'q>
- Kontekst: <qayerda va qanday o'rnatiladi, `fayl:qator`>

## Topilmalar

### T-001 · <qisqa sarlavha>

- **Fayl:** `yo'l/fayl.py:42-48`
- **MT:** MT-02
- **Sabab:** <nima noto'g'ri va qanday oqish mumkin>
- **Test:** `tests/test_tenant_izolyatsiya.py::test_...` (xfail strict)
- **Yechim:** <aniq taklif>
- **Holat:** ⬜ ochiq

## Tuzatishlar tarixi

<!-- /xato shu yerga yangi yozuv qo'shadi, eng yangisi tepada -->
```

## Qoidalar

- **ID'lar:** `T-001` dan boshlanadi, avval 🔴, keyin 🟡, keyin 🟢. Yozilgandan keyin o'zgarmaydi va qayta ishlatilmaydi. Qayta tekshiruvda eski fayl `docs/TENANT-<eski sana>.md` bo'lib saqlanadi, ochiq qolgan topilmalar eski ID'si bilan ko'chiriladi.
- **Dalil:** har topilmada `yo'l:qator`. Dalilsiz topilma yozilmaydi.
- **`Holat`:** `⬜ ochiq`, `✅ tuzatildi (<commit>, YYYY-MM-DD)` yoki `⏭️ qoldirildi (<sabab>)`.
- **Maxfiy qiymat** (kalit, token, parol, ulanish satri) yozilmaydi: `***`.
- **Test ustuni:** test yozilmagan bo'lsa, sababi yoziladi: "faqat hisobot tanlangan", "test vositasi yo'q".
