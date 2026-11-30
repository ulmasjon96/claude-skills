---
name: mavjud-bot
description: Tayyor Telegram bot ustida ishlaydi. docs/PROJECT_MAP.md ni o'qiydi yoki yaratadi, loyiha uslubiga moslashadi, eski komandalar va callback_data ni buzmaydi, migratsiya yozadi, matnlarni barcha tillarga qo'shadi, testlaydi va xaritani yangilaydi. Qachon: kodi bor botga funksiya qo'shish, uni o'zgartirish yoki undagi xatoni tuzatish kerak bo'lganda.
argument-hint: "[vazifa]"
disable-model-invocation: true
allowed-tools: Read(~/.claude/umumiy/**) Read(~/.claude/shablonlar/**) Bash(git status *) Bash(git diff *) Bash(git log *) Bash(git branch *) Bash(git switch *) Bash(git add *) Bash(git commit *) Bash(git rev-parse *) Bash(git ls-files *) Bash(git grep *)
---

# /mavjud-bot — tayyor bot ustida ishlash

Vazifa: $ARGUMENTS. Bo'sh bo'lsa, vazifani so'ra.

Qoidalar `~/.claude/umumiy/` da:
- `ish-tartibi.md`: branch, commit, vositalar, hisobot;
- `project-map.md`: loyiha xaritasi;
- `i18n.md`: matnlar;
- `fayllararo.md`: fayllararo tekshiruvlar;
- `xavfsizlik.md`: **Talab** qismlari, yangi va o'zgargan kodda majburiy.

Loyihaning o'z uslubi va `CLAUDE.md` fayli shablondan ustun.

## 1. Tayyorgarlik

- Branch oching: `ish-tartibi.md`, 1-bo'lim.
- Profilni o'qi (`ish-tartibi.md`, 5-bo'lim): `Bot: multibot` bo'lsa `multibot.md`, `Multi-tenant: ha` bo'lsa `multi-tenant.md`, `Tuzilma: monorepo` bo'lsa `monorepo.md` majburiy: OLDIN va KEYIN buyruqlari faqat tegishli qismlar uchun (4–5-bo'limlar), xarita `docs/map/<qism>.md`. Bitta botni multibot'ga o'tkazish katta o'zgarish: plan mode va kontrakt bo'yicha ruxsat (webhook yo'li o'zgaradi).
- `docs/AUDIT.md` yo'q bo'lsa, `/tahlil` ni taklif qil. Ishni to'xtatish yoki davom ettirishni foydalanuvchi hal qiladi.
- Lint va test buyruqlarini loyiha `CLAUDE.md` faylidan ol va ularni **o'zgarishdan oldin** ishga tushir. Natija bazaviy holat sifatida saqlanadi, jumladan yiqilgan testlar ro'yxati.

## 2. Xarita

- **`docs/PROJECT_MAP.md` bor bo'lsa,** uni o'qi va eskirganini `project-map.md` qoidasi bo'yicha tekshir. Vazifaga tegishli bo'limlarni yangila.
- **Yo'q bo'lsa,** koddan tuz:
  - komandalar: `Command(`, `CommandStart`, `F.text ==`;
  - `CallbackData` klasslari va `callback_data=` satrlari;
  - `StatesGroup` holatlari;
  - modellar va migratsiya head, i18n tizimi va tillar, env nomlari.
- Xaritani foydalanuvchiga ko'rsat. Faylga ruxsat bilan yoz, alohida commit: `docs: loyiha xaritasi`.

## 3. Uslubga moslashish

- Vazifaga eng yaqin 2–3 ta handler, keyboard va service'ni to'liq o'qi.
- Yangi kod ular bilan bir xil bo'lishi kerak:
  - nomlash va router tuzilishi;
  - sessiya olish usuli va qatlamlar (handler → service → repository);
  - matnlar tizimi va `CallbackData` uslubi;
  - xatolarni ushlash va loglash usuli.
- Shablon qoidasi loyiha uslubiga zid bo'lsa, loyiha uslubi ustun. Farqni hisobotda ayt.

## 4. Kontrakt

- [kontrakt.md](kontrakt.md) bo'yicha buzilmasligi kerak bo'lgan narsalar: komandalar, `callback_data`, FSM holatlari, baza ustunlari, webhook va matn kalitlari.
- Vazifa ulardan birini o'zgartirishni talab qilsa, to'xta. Ta'sirini tushuntir, xavfsiz yo'lni tavsiya qil va AskUserQuestion bilan ruxsat so'ra.

## 5. Reja

Katta o'zgarish bo'lsa (`CLAUDE.md` mezoni bo'yicha), plan mode'da reja tuz. Rejada:
- o'zgaradigan fayllar;
- yangi model va migratsiya;
- yangi matn kalitlari;
- testlar;
- kontraktga ta'siri.

## 6. Bajarish

- **Bug:** avval xatoni takrorlaydigan va hozir yiqiladigan test yoziladi.
- **Model o'zgarsa:**
  - migratsiya faqat qo'shuvchi bo'ladi, xavflar `~/.claude/umumiy/postgres.md` ning 4-bo'limida;
  - lokal bazada `upgrade` → `downgrade -1` → `upgrade`.
- **Yangi matn:** loyihadagi **barcha** tillarga bir vaqtda qo'shiladi. Tillar ro'yxati til fayllaridan olinadi.
- **Yangi env:** `.env.example` ga ham qo'shiladi.
- **Callback:** har bir yangi callback handler'da `callback.answer()` chaqiriladi.
- **Multi-tenant** (profil, `ish-tartibi.md`, 5-bo'lim): yangi yoki o'zgargan har kirish nuqtasida egasi tekshiruvi va A/B testi majburiy (`multi-tenant.md`, 3 va 8-bo'limlar). 7-qadamda o'zgargan kod MT tekshiruvlari bo'yicha ham ko'riladi.

## 7. Tekshiruv

- Lint va testlarni ishga tushir, natijani bazaviy holat bilan solishtir: yangi yiqilish bo'lmasligi kerak.
- Sintaksisni loyiha Python'i bilan tekshir: `uv run python -m compileall -q <bot paketi>` (tizimdagi `python` boshqa versiya bo'lishi yoki umuman bo'lmasligi mumkin).
- `fayllararo.md` ning 1, 4 va 8-bo'limlari bo'yicha: env, tarjima kalitlari, router'lar va `callback_data`. Testlar handler'ni to'g'ridan-to'g'ri chaqiradi, shuning uchun ulanmagan router yoki handler'siz tugma faqat shu tekshiruvda chiqadi.
- Telegram'da qo'lda sinash qadamlarini yoz. Ularga yangi oqim ham, eski tugma va komandalar ishlashi ham kiradi.

## 8. Yakunlash

- `docs/PROJECT_MAP.md` da o'zgargan bo'limlar va oxirgi commit yangilanadi.
- `docs/HOLAT.md` va `docs/CHANGELOG.md` (yangi yozuv) yangilanadi.
- Commit ruxsat bilan qilinadi.

## Misol

```text
/mavjud-bot buyurtmalar ro'yxatiga "Bekor qilish" tugmasini qo'sh
```

## Hisobot

`ish-tartibi.md`, 4-bo'lim. Qo'shimcha:
- bazaviy holat va yakuniy holat solishtiruvi (testlar);
- kontraktga ta'siri: "o'zgarmadi" yoki o'zgargan narsalar ro'yxati.
