---
name: xarita
description: Yandex yoki Google xaritasini qo'shadi - saytda xarita va markerlar, brauzer geolokatsiyasi va botda joylashuv tugmasi, masofa hisoblash (haversine, ko'p nuqtada bounding box), manzil qidirish va geocoding (server proksisi orqali). Koordinata tartibi va kalit cheklovlari rasmiy hujjatdan olinadi. Joylashuv shaxsiy ma'lumot sifatida himoyalanadi. Qachon: filiallar xaritasi, yetkazib berish manzili, eng yaqin nuqta yoki kuryer masofasi kerak bo'lganda.
argument-hint: "[yandex | google] [web | bot] [vazifa]"
disable-model-invocation: true
allowed-tools: Read(~/.claude/umumiy/**) Bash(git status *) Bash(git diff *) Bash(git log *) Bash(git branch *) Bash(git switch *) Bash(git add *) Bash(git commit *) Bash(git rev-parse *) Bash(git grep *) WebFetch(domain:yandex.com) WebFetch(domain:yandex.ru) WebFetch(domain:developers.google.com) WebFetch(domain:core.telegram.org) WebFetch(domain:developer.mozilla.org)
---

# /xarita — xarita, geolokatsiya, masofa va manzil qidirish

Argumentlar: $ARGUMENTS

Qoidalar `~/.claude/umumiy/` da:
- `ish-tartibi.md`: branch, commit, hisobot;
- `integratsiya.md`: rasmiy hujjat, kalitlar, chiquvchi so'rovlar;
- `frontend.md`: holatlar, mobil ko'rinish;
- `i18n.md`: matnlar;
- `testlar.md`: mock va testlar.

Provayderlar va manbalar: [provayderlar.md](provayderlar.md). Saqlash, masofa, bot va web: [geo.md](geo.md).

## 1. Loyiha va talab

- O'qiladi: `CLAUDE.md`, shablon, `docs/PROJECT_MAP.md`, `docs/TZ.md`.
- Aniqlanadi:
  - qayerda kerak: saytda xarita, botda joylashuv yoki ikkalasi;
  - masofa: to'g'ri chiziq bo'yicha yoki yo'l bo'yicha;
  - manzil qidirish kerakmi;
  - nuqtalar soni.
- Provayder argumentda bo'lmasa, AskUserQuestion bilan so'raladi: Yandex yoki Google. Farqlari aytiladi: kalit cheklovi, til, narx va siyosat (narx hujjatdan o'qiladi).
- Mijozdan kerak bo'ladi: provayder kabineti va kalitlar, dev va production domeni (kalit cheklovi uchun).

## 2. Rasmiy hujjat

- [provayderlar.md](provayderlar.md) dagi sahifalar WebFetch bilan o'qiladi: script ulash, koordinata tartibi, geocoder parametrlari, til, kalit cheklovi, kesh siyosati, narx.
- O'qilmagan sahifa uchun: `integratsiya.md`, 1-bo'lim. **Taxmin bilan kod yozilmaydi.** Ayniqsa koordinata tartibi taxmin qilinmaydi.

## 3. Reja

Plan mode'da reja tuziladi. Rejada bo'ladi:
- komponentlar, endpoint'lar va bot handler'lari;
- modeldagi `lat` va `lon` ustunlari (migratsiya bilan);
- geocoding proksisi va keshi;
- `.env.example` nomlari;
- testlar ro'yxati;
- kabinetda qilinadigan ishlar.

Tasdiqdan keyin branch: `feat/xarita-<provayder>`.

## 4. Qurish

1. Koordinata saqlash va tekshiruvi, provayder chegarasidagi konvertatsiya ([geo.md](geo.md), 1-bo'lim).
2. Masofa funksiyasi va testlari (2-bo'lim).
3. Geocoding va qidiruv uchun server proksisi: timeout, limit, kesh (3-bo'lim).
4. Web: xarita komponenti, geolokatsiya tugmasi, xatolar va muqobil yo'l (5-bo'lim). Loading, error va empty holatlari bor (`frontend.md`).
5. Bot: joylashuv tugmasi, matnli manzil muqobili, FSM (4-bo'lim).
6. Matnlar i18n orqali, uz/ru/en tillarida.
7. Testlar: masofa, tartib testi, koordinata tekshiruvi, proksi (provayder mock bilan). Har qadamdan keyin lint va testlar ishga tushiriladi.

## 5. Sinov

- Lokal sinov kabinetda `localhost` ruxsat etilgan kalit bilan o'tkaziladi.
- 360px ekranda xarita va tugmalar tekshiriladi.
- Geolokatsiyani rad etish holati sinaladi.
- Botda joylashuv yuborish telefon orqali sinaladi.

## 6. Yakunlash

- **`.env.example`:** frontend va server kalitlari nomlari.
- **`docs/PROJECT_MAP.md`:** proksi endpoint'lari va bot holatlari.
- **`docs/ARXITEKTURA.md`:** "Tashqi xizmatlar" ga provayder, o'qilgan sahifalar va sanasi.
- **`docs/CHANGELOG.md`:** yangi yozuv.
- Commit ruxsat bilan: `feat(xarita): <provayder> xaritasi va <vazifa>`.

## Misol

```text
/xarita yandex web filiallar xaritasi va eng yaqin filial
/xarita google bot yetkazib berish manzili
```

## Hisobot

`ish-tartibi.md`, 4-bo'lim. Qo'shimcha:
- kabinetda kalit cheklovlari (domenlar, IP);
- tanlangan til va koordinata tartibi (manbasi bilan);
- kesh siyosati;
- rasmiy hujjatdan tasdiqlanmagan joylar.
