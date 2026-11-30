---
name: tenant-tekshir
description: Multi-tenant (SaaS) loyihada ma'lumot izolyatsiyasini tekshiradi - barcha endpoint, bot handler, WebSocket, fon vazifa va webhook'larni topadi, har birida tenant qayerdan olinishi va egasi tekshirilishini fayl:qator bilan jadvalga soladi, PostgreSQL RLS siyosatlari va rollarini tekshiradi, ruxsat bilan har kirish nuqtasiga "A foydalanuvchi B ma'lumotini so'raydi - rad" testini yozadi va natijani docs/TENANT.md ga yozadi. Kodni tuzatmaydi - yiqilgan test ruxsat bilan xfail(strict=True) bo'lib qoladi, tuzatish /xato orqali. Qachon: SaaS yoki multi-tenant loyihada deploy va topshirishdan oldin, /xavfsizlik X-26 topganda yoki yangi endpoint va handler'lar qo'shilgandan keyin.
argument-hint: "[papka yoki qism, ixtiyoriy]"
disable-model-invocation: true
allowed-tools: Read(~/.claude/umumiy/**) Bash(git status *) Bash(git diff *) Bash(git log *) Bash(git branch *) Bash(git switch *) Bash(git add *) Bash(git commit *) Bash(git rev-parse *) Bash(git ls-files *) Bash(git grep *)
---

# /tenant-tekshir — multi-tenant izolyatsiyasi

Qamrov: $ARGUMENTS. Bo'sh bo'lsa, butun loyiha tekshiriladi.

Qoidalar `~/.claude/umumiy/` da:
- `multi-tenant.md`: qoidalar, A/B matritsa (8-bo'lim) va MT tekshiruvlari (9-bo'lim);
- `ish-tartibi.md`: branch, commit, vositalar, profil (5-bo'lim), hisobot;
- `fayllararo.md`, 2-bo'lim: endpoint'lar ro'yxati;
- `testlar.md`: test qoidalari, `xfail` (7-bo'lim).

Tafsilotlar: [inventar.md](inventar.md), [rls.md](rls.md), [ab-testlar.md](ab-testlar.md), [tenant-formati.md](tenant-formati.md).

**Production kodi o'zgarmaydi.** Faqat test fayllari, test fixture'lari, `docs/TENANT.md`, `CLAUDE.md` dagi profil qatori va `docs/PROJECT_MAP.md` ning "Profil" bo'limi (7-bo'lim) yoziladi, ular ham ruxsat bilan. `.env` o'qilmaydi, production bazaga ulanilmaydi.

## 1. Profil

- Profilni `CLAUDE.md` va `docs/PROJECT_MAP.md` dan o'qi (`ish-tartibi.md`, 5-bo'lim).
- `Multi-tenant: ha` yo'q bo'lsa, belgilarni qidir (`multi-tenant.md`, 1-bo'lim). Topilsa, AskUserQuestion bilan so'ra: "Ha, multi-tenant" yoki "Yo'q, to'xta". Belgi yo'q bo'lsa, buni ayt va to'xta.
- Tenant modelini, ajratish ustunini va egasi zanjirini koddan aniqla. Noaniq joyni so'ra. Natijani foydalanuvchiga ko'rsat.

## 2. Inventar

[inventar.md](inventar.md) bo'yicha barcha kirish nuqtalari topiladi: HTTP endpoint'lar, bot handler'lari va FSM qadamlari, WebSocket, fon vazifalar va cron, kiruvchi webhook'lar, admin, eksport va fayl berish. Har biri `fayl:qator` bilan. Bitta ham tushib qolmasligi uchun ro'yxat naqshlar va router ulanishlari bo'yicha ikki tomondan tuziladi.

## 3. Jadval

Har kirish nuqtasi uchun kod o'qiladi (taxmin qilinmaydi) va jadval to'ldiriladi:

```text
| # | Kirish nuqtasi                        | Tenant qayerdan          | Egasi tekshiruvi        | Yozishda tenant | Natija   |
| 1 | GET /api/v1/orders/{id} orders.py:42  | token (deps.py:10)       | yo'q: session.get(id)   | —               | 🔴 MT-02 |
| 2 | callback OrderCb:cancel order.py:30   | from_user.id → a'zolik   | ha: repo.get(id, tid)   | —               | ✅        |
```

- Natija: ✅, 🔴, 🟡, 🟢 yoki ➖ (tenant ma'lumotiga tegmaydi, sababi bilan), MT ID bilan.
- Har 🔴 qatorni ikkinchi marta o'qib tasdiqla.
- Kesh kalitlari, fayl yo'llari va kanal nomlari ham ko'riladi (`multi-tenant.md`, 6-bo'lim).

## 4. RLS

[rls.md](rls.md) bo'yicha: tenant jadvallari, migratsiyalardagi `ENABLE`, `FORCE` va `POLICY`, ilova va migratsiya rollari, kontekst o'rnatish usuli. Lokal baza faqat ruxsat bilan va faqat o'qiydigan so'rovlar bilan tekshiriladi. PostgreSQL bo'lmasa, bo'lim `➖`.

## 5. Reja

- Foydalanuvchiga ko'rsat: jadval (avval 🔴), RLS natijasi, yoziladigan testlar ([ab-testlar.md](ab-testlar.md) holatlari bo'yicha), test fayllari va fixture'lar.
- Test vositasi yo'q bo'lsa, o'rnatishni taklif qil (`testlar.md`, 1-bo'lim) va to'xta.
- AskUserQuestion: "Testlarni yoz (tavsiya etiladi)", "Faqat hisobot (`docs/TENANT.md`)" yoki "To'xta".
- Branch: `chore/tenant-tekshir` (`ish-tartibi.md`, 1-bo'lim).

## 6. Testlar

1. [ab-testlar.md](ab-testlar.md) bo'yicha ikki tenant'li fixture va har kirish nuqtasi uchun A/B testlari, ro'yxat testlari, RLS testi va qamrov testi yoziladi. Loyihaning `conftest` uslubiga moslanadi.
2. Testlar ishga tushiriladi va natijasi jadvalga yoziladi.
3. **O'tgan test:** himoya bor, test oddiy regression test bo'lib qoladi.
4. **Yiqilgan test:** bu teshik. Unga T-ID beriladi ([tenant-formati.md](tenant-formati.md)). AskUserQuestion bilan so'ra: "`xfail(strict=True, reason=\"T-00N: ...\")` bilan commit (tavsiya etiladi)" yoki "Yiqilgan testlarni commit qilma". `xfail` faqat shu ruxsat bilan qo'yiladi (`testlar.md`, 7-bo'lim). U `strict` bo'lgani uchun teshik tuzatilgach test XPASS bo'lib yiqiladi va belgini olib tashlash esdan chiqmaydi.
5. Testning o'zi xato bo'lsa (fixture, import), uni tuzat. Ikki urinishda ham bo'lmasa, to'xta va sababini ayt.
6. Lint va barcha testlar: yangi yiqilish faqat T-ID'li `xfail` bo'lishi kerak.

## 7. Natija va commit

- `docs/TENANT.md` ruxsat bilan [tenant-formati.md](tenant-formati.md) bo'yicha yoziladi. Eski fayl bo'lsa, sanali nom bilan saqlanadi.
- Profil qatori `CLAUDE.md` da yo'q bo'lsa, ruxsat bilan qo'shiladi. `docs/PROJECT_MAP.md` ning "Profil" bo'limi yangilanadi.
- Commit'lar ruxsat bilan: `test(tenant): A/B izolyatsiya testlari` va `docs(tenant): izolyatsiya hisoboti`. Push qilinmaydi.

## Misol

```text
/tenant-tekshir
/tenant-tekshir backend/
```

## Hisobot

`ish-tartibi.md`, 4-bo'lim. Qo'shimcha:
- kirish nuqtalari soni va natijalari: ✅ / 🔴 / 🟡 / 🟢 / ➖;
- RLS holati va ilova roli;
- yozilgan testlar: o'tgan va `xfail`;
- T-ID ro'yxati va har biri uchun tayyor buyruq: `/xato T-00N <qisqa tavsif>`.
