---
name: yangi-bot
description: Yangi Telegram bot, Mini App yoki multibot platformani (bitta jarayon ko'p bot tokeniga webhook orqali xizmat qiladi) noldan quradi (aiogram 3, SQLAlchemy 2 async, PostgreSQL, Alembic, Docker). Talablarni bitta xabarda so'raydi, rejani tasdiqlatadi, funksiyalarni birma-bir test va commit bilan quradi, oxirida docs/PROJECT_MAP.md ni yaratadi. Qachon: /yangi-loyiha tg-bot (Mini App uchun web-app) bilan skelet yaratilgandan keyin.
argument-hint: "[bot | mini-app | multibot] [qisqa tavsif, ixtiyoriy]"
disable-model-invocation: true
allowed-tools: Read(~/.claude/umumiy/**) Read(~/.claude/shablonlar/**) Bash(git status *) Bash(git diff *) Bash(git log *) Bash(git branch *) Bash(git switch *) Bash(git add *) Bash(git commit *) Bash(git rev-parse *)
---

# /yangi-bot — yangi Telegram bot yoki Mini App

Argumentlar: $ARGUMENTS

Qoidalar:
- branch, commit, vositalar va hisobot: `~/.claude/umumiy/ish-tartibi.md`;
- matnlar: `~/.claude/umumiy/i18n.md`;
- loyiha xaritasi: `~/.claude/umumiy/project-map.md`;
- xavfsizlik: `~/.claude/umumiy/xavfsizlik.md` dagi **Talab** qismlari, qurishda majburiy (Telegram HTML, initData, log, webhook).

Stek, papka tuzilmasi va xavfsizlik loyiha shablonida: `tg-bot.md`, Mini App uchun qo'shimcha `web-app.md`.

## 1. Skelet tekshiruvi

- **Tur** argumentdan olinadi. Bo'lmasa, AskUserQuestion bilan so'ra: "Oddiy bot" (shablon `tg-bot`), "Mini App" (bot va web sahifa, shablon `web-app`) yoki "Multibot" (foydalanuvchilar o'z bot tokenini qo'shadi, shablon `tg-bot`).
- **Skelet bor** degani: `CLAUDE.md` da (monorepo'da qism papkasidagi `CLAUDE.md` da) `@~/.claude/shablonlar/<tur>.md` import qatori va `docs/HOLAT.md` bor.
- **Skelet yo'q bo'lsa,** to'xta va shu qadamlarni ko'rsat:

  ```text
  1. /yangi-loyiha tg-bot <nom>     (Mini App uchun: /yangi-loyiha web-app <nom>)
  2. Claude Code'ni qayta oching va shablon importini tasdiqlang
  3. /yangi-bot ni qayta yozing
  ```

- **Bot kodi allaqachon bo'lsa** (handler'lar bor), bu yangi loyiha emas. `/mavjud-bot` ni taklif qil va to'xta.

## 2. Talablar: bitta xabarda

- [talablar.md](talablar.md) dagi andozani ko'rsat va uni **bitta xabarda** to'ldirib berishni so'ra. Javobni kut.
- Bo'sh yoki noaniq band qolsa, uni bitta AskUserQuestion bilan aniqlashtir (ko'pi bilan 4 ta savol). Taxmin qilma.

## 3. Reja

- Plan mode'da bo'lmasang, unga o'tishni taklif qil (`Shift+Tab`).
- **Rejada bo'ladi:**
  - funksiyalar ro'yxati, qurilish tartibida;
  - har bir funksiya uchun model, handler, keyboard, FSM va matn kalitlari;
  - baza jadvallari;
  - kutubxonalar: har biri uchun nomi, nega kerakligi va muqobili;
  - multi-tenant bo'lsa (talablar, 13-band): tenant modeli, egasi zanjiri, RLS va A/B testlari (`~/.claude/umumiy/multi-tenant.md`);
  - test rejasi.
- Kutubxonalar faqat tasdiqdan keyin o'rnatiladi. Tasdiqsiz boshlama.

## 4. Asos

- Branch: `ish-tartibi.md`, 1-bo'lim. Nomi: `feat/bot-asos`.
- [qurish.md](qurish.md) ning 1-bo'limi bo'yicha asos yaratiladi:
  - `config`, baza ulanishi, Alembic;
  - i18n;
  - umumiy error handler, throttling, admin filtri;
  - lokal `docker-compose.yml` (faqat PostgreSQL).
- Mini App bo'lsa, qo'shimcha [mini-app.md](mini-app.md) va `~/.claude/umumiy/telegram-webapp.md` bo'yicha. Bot kodi `backend/bot/` da, baza ulanishi, modellar va Alembic `bot/db/` va ildizdagi `migrations/` da emas, `backend/` da bo'ladi, ishga tushirish `cd backend && uv run python -m bot` (mini-app.md boshidagi "Bitta Alembic muhiti", "Ishga tushirish", "Deploy"). Multibot bo'lsa, `~/.claude/umumiy/multibot.md`, 1–5-bo'limlar: bot modeli, shifrlangan token, webhook handler, kirish rejimi (`owner` yoki `public`). Profil qatorlari `Bot: multibot` va `Multi-tenant: ha` `CLAUDE.md` ga ruxsat bilan yoziladi.
- Keyin lint va testlar, so'ng commit (ruxsat bilan).

## 5. Funksiyalar: birma-bir

Har bir funksiya [qurish.md](qurish.md) ning 2-bo'limidagi tartibda quriladi:

1. model → Alembic migratsiya (qo'lda ko'rib chiqiladi) → lokal bazada `upgrade`, `downgrade -1`, `upgrade`;
2. service → handler → keyboard (`CallbackData`) → kerak bo'lsa FSM;
3. matnlar uz/ru/en kalitlari bilan;
4. testlar. Multi-tenant'da har handler va callback uchun A/B testi (`~/.claude/umumiy/multi-tenant.md`, 8-bo'lim);
5. lint va testlar → commit ruxsat bilan: `feat(<qamrov>): <funksiya>`.

Bitta funksiyada test ikki urinishda ham o'tmasa, to'xta va vaziyatni tushuntir.

## 6. Yakunlash

- `docs/PROJECT_MAP.md` ni yarat. Komandalar, `callback_data` formatlari va FSM holatlari "O'zgarmas kontrakt" bo'limiga yoziladi.
- `docs/` ni yangila:
  - `HOLAT.md` va `ARXITEKTURA.md` joyida yangilanadi;
  - `QARORLAR.md` va `CHANGELOG.md` ga yangi yozuv qo'shiladi.
- Production uchun Docker va server fayllari kerak bo'lsa, `/deploy` ni taklif qil.

## Misol

```text
/yangi-bot bot do'kon uchun buyurtma qabul qiladigan bot
/yangi-bot mini-app
```

## Hisobot

`ish-tartibi.md`, 4-bo'lim. Qo'shimcha:
- qurilgan funksiyalar va ularning commit'lari;
- har bir funksiya uchun Telegram'da qo'lda sinash qadamlari;
- `.env` ga qo'shilishi kerak bo'lgan o'zgaruvchilar nomlari. Qiymatlarini foydalanuvchi o'zi yozadi.
