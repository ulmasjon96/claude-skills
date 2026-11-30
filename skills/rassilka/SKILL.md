---
name: rassilka
description: Telegram bot foydalanuvchilariga ommaviy xabar (matn yoki rasm) qo'shadi - admin buyrug'i, avval test guruhiga yuborish, ikki bosqichli tasdiq, fon worker'i va navbat, rasmiy Bot FAQ limitlari bo'yicha tezlik, retry_after'ga amal qilish, pauza va davom ettirish (qayta ishga tushganda ham), botni bloklaganlarni belgilash, takroriy yuborishsiz va adminga natija hisoboti. Qachon: botga e'lon, aksiya yoki yangilik tarqatish funksiyasi kerak bo'lganda.
argument-hint: "[matn | rasm] [izoh]"
disable-model-invocation: true
allowed-tools: Read(~/.claude/umumiy/**) Read(~/.claude/skills/admin-panel/**) Read(~/.claude/skills/cron/**) Bash(git status *) Bash(git diff *) Bash(git log *) Bash(git branch *) Bash(git switch *) Bash(git add *) Bash(git commit *) Bash(git rev-parse *) Bash(git grep *) WebFetch(domain:core.telegram.org) WebFetch(domain:docs.aiogram.dev)
---

# /rassilka — bot foydalanuvchilariga ommaviy xabar

Argumentlar: $ARGUMENTS

Qoidalar `~/.claude/umumiy/` da:
- `ish-tartibi.md`: branch, commit, hisobot;
- `integratsiya.md`: rasmiy hujjat, Telegram cheklovlari;
- `redis.md`: worker qulfi (Redis bo'lsa);
- `testlar.md`: mock va testlar;
- `postgres.md`: migratsiya xavflari.

Modellar, oqim va worker: [oqim.md](oqim.md). Admin filtri: `~/.claude/skills/admin-panel/bot-admin.md`.

## 1. Loyiha

- O'qiladi: `CLAUDE.md`, shablon, `docs/PROJECT_MAP.md`.
- Aniqlanadi:
  - aiogram versiyasi;
  - foydalanuvchilar jadvali va unda `is_blocked` bormi;
  - admin router va `ADMIN_IDS`;
  - FSM storage;
  - fon vazifalari qanday ishlaydi;
  - Redis bormi.
- Admin buyruqlari yo'q bo'lsa, avval `/admin-panel bot` taklif qilinadi yoki minimal admin filtri shu ishda qo'shiladi (ruxsat bilan).

## 2. Rasmiy hujjat

- [oqim.md](oqim.md), 1-bo'limdagi sahifalar WebFetch bilan o'qiladi: limitlar, `retry_after`, `file_id` bilan yuborish, caption chegarasi, aiogram xato sinflari.
- Limit raqamlari va metod parametrlari faqat shu o'qishdan olinadi. Sahifa o'qilmasa: `integratsiya.md`, 1-bo'lim.

## 3. Reja

Plan mode'da reja tuziladi. Rejada bo'ladi:
- modellar va migratsiya;
- holatlar jadvali;
- admin oqimi (FSM qadamlari va tugmalar);
- worker qayerda ishlashi va qulfi;
- tezlik sozlamasi;
- `.env.example` nomlari (`TEST_CHAT_IDS`);
- testlar ro'yxati.

Tasdiqdan keyin branch ochiladi: `feat/rassilka`.

## 4. Qurish

1. Modellar va migratsiya ([oqim.md](oqim.md), 2-bo'lim).
2. Admin oqimi: qoralama → test guruhi → ikki bosqichli tasdiq → ro'yxat surati (3-bo'lim).
3. Worker: paketlar, tezlik cheklagichi, xatolarni qayta ishlash, pauza, qayta ishga tushganda davom etish, takroriy yuborishning oldini olish (4-bo'lim).
4. Progress va yakuniy hisobot (4- va 6-bo'limlar).
5. Matnlar (admin interfeysi) i18n orqali, loyihaning barcha tillarida (standart uz/ru/en, `~/.claude/umumiy/i18n.md`). Rassilka matnining o'zi tarjima qilinmaydi: uni admin yozadi.
6. Testlar (7-bo'lim). Har qadamdan keyin lint va testlar ishga tushiriladi.

## 5. Sinov

- Lokal sinov test bot tokeni va `TEST_CHAT_IDS` dagi chatlar bilan o'tkaziladi.
- Bloklash holati qo'lda sinaladi: ikkinchi akkauntda botni bloklab, rassilka yuboriladi.
- Production bot va haqiqiy foydalanuvchilarga sinov yuborilmaydi.

## 6. Yakunlash

- **`.env.example`:** `TEST_CHAT_IDS` va tezlik sozlamasi nomlari.
- **`docs/PROJECT_MAP.md`:** kontraktga `/rassilka` buyrug'i, `callback_data` formatlari va FSM holatlari yoziladi.
- **`docs/ADMIN.md`** (bo'lsa): rus tilida qisqa yo'riqnoma, `/topshir` uslubida.
- **`docs/CHANGELOG.md`:** yangi yozuv.
- Commit ruxsat bilan: `feat(rassilka): admin uchun ommaviy xabar`.

## Misol

```text
/rassilka matn
/rassilka rasm aksiya e'loni, tugma bilan
```

## Hisobot

`ish-tartibi.md`, 4-bo'lim. Qo'shimcha:
- o'qilgan limitlar va tanlangan tezlik;
- `.env` ga yoziladigan nomlar;
- qo'lda sinash qadamlari (test guruhi, bloklash);
- rasmiy hujjatdan tasdiqlanmagan joylar.
