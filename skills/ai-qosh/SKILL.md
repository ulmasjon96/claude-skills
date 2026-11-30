---
name: ai-qosh
description: Loyihaga Claude yoki OpenAI API ni qo'shadi - promptlar alohida faylda, timeout va retry, rate limit, foydalanuvchi limiti (kunlik kvota), har chaqiruv xarajatini logga yozish va loyiha tillaridagi (standart uz/ru/en) xato xabarlari. SDK, model va narxni har gal rasmiy hujjatdan o'qiydi. Qachon: botga yoki saytga AI funksiyasi (javob berish, matn yaratish, tasniflash) qo'shilganda.
argument-hint: "[claude | openai] [vazifa]"
disable-model-invocation: true
allowed-tools: Read(~/.claude/umumiy/**) Bash(git status *) Bash(git diff *) Bash(git log *) Bash(git branch *) Bash(git switch *) Bash(git add *) Bash(git commit *) Bash(git rev-parse *) WebFetch(domain:platform.claude.com) WebFetch(domain:developers.openai.com) WebFetch(domain:github.com)
---

# /ai-qosh — Claude yoki OpenAI API

Argumentlar: $ARGUMENTS

Qoidalar `~/.claude/umumiy/` da:
- `ish-tartibi.md`: branch, commit, hisobot;
- `integratsiya.md`: rasmiy hujjat, kalitlar, timeout va retry;
- `testlar.md`: testlar va mock;
- `i18n.md`: xabarlar loyihaning barcha tillarida (standart uz/ru/en).

Tuzilma va qoidalar: [qoidalar.md](qoidalar.md). Provayderlar: [claude.md](claude.md), [openai.md](openai.md).

## 1. Vazifa

- O'qiladi: `CLAUDE.md`, shablon, `docs/PROJECT_MAP.md`, `docs/TZ.md`.
- Aniqlanadi (noaniq bo'lsa, so'raladi):
  - AI nima qiladi va qayerda chaqiriladi: bot handler, endpoint yoki fon vazifasi;
  - kirish va chiqish: matn, JSON yoki rasm;
  - foydalanuvchi limiti (kunlik so'rov yoki token);
  - API xarajatini kim to'laydi;
  - AI'ga yuboriladigan ma'lumotda shaxsiy ma'lumot bormi.
- Provayder argumentda bo'lmasa, AskUserQuestion bilan so'raladi: Claude yoki OpenAI.

## 2. Rasmiy hujjat

- Provayder faylidagi havolalar orqali o'qiladi:
  - SDK o'rnatish, client, timeout, `max_retries`, xato turlari;
  - `usage` maydonlari;
  - joriy modellar ro'yxati;
  - narx sahifasi.
- Model AskUserQuestion bilan tanlanadi: rasmiy ro'yxatdagi joriy modellar, vazifaga mos tavsiya birinchi turadi.
- Sahifa o'qilmasa: `integratsiya.md`, 1-bo'lim.

## 3. Reja

- Plan mode'da reja tuziladi. Rejada bo'ladi:
  - fayllar (`qoidalar.md`, 1-bo'lim) va promptlar;
  - limitlar va xarajat jadvali;
  - `.env.example` dagi nomlar;
  - testlar ro'yxati.
- **SDK** (`anthropic` yoki `openai`) faqat ruxsat bilan qo'shiladi: nomi, nega kerakligi va muqobili (to'g'ridan-to'g'ri HTTP) aytiladi.
- Branch: `feat/ai-<vazifa>` (`ish-tartibi.md`, 1-bo'lim).

## 4. Qurish

[qoidalar.md](qoidalar.md) bo'yicha, tartib bilan:

1. Sozlamalar va client: model `.env` dan, timeout va `max_retries` aniq yoziladi.
2. Prompt fayli (`prompts/<vazifa>.md`): foydalanuvchi matni ajratilgan holda.
3. Servis funksiyasi: chaqiruv, javobni tekshirish, xatolarni loyiha tillaridagi xabarga o'girish.
4. Limitlar: global parallel chaqiruvlar, foydalanuvchi kvotasi, umumiy kunlik xarajat chegarasi, kiruvchi matn va javob hajmi.
5. Xarajatni loglash: token, narx, davomiylik, `request id`. Prompt va javob matni loglanmaydi.
6. Chaqiruv joyiga ulash: bot handler yoki endpoint.

Har qadamdan keyin lint va testlar ishga tushiriladi.

## 5. Testlar

`qoidalar.md`, 8-bo'lim. Haqiqiy API chaqirilmaydi: client obyekti mock qilinadi.

## 6. Yakunlash

- **`.env.example`:** API kaliti, `AI_MODEL`, `AI_TIMEOUT_SECONDS`, `AI_DAILY_LIMIT`, `AI_GLOBAL_DAILY_BUDGET`, `AI_MAX_INPUT_CHARS`, `AI_MAX_OUTPUT_TOKENS` va boshqalar, faqat nomlari.
- **`docs/ARXITEKTURA.md`:** "Tashqi xizmatlar" ga provayder, model, o'qilgan hujjat URL'i va sanasi, narx manbasi.
- **`docs/CHANGELOG.md`:** yangi yozuv.
- Commit ruxsat bilan: `feat(ai): <vazifa>`.

## Misol

```text
/ai-qosh claude botda savollarga javob berish
/ai-qosh openai mahsulot tavsifini yaratish
```

## Hisobot

`ish-tartibi.md`, 4-bo'lim. Qo'shimcha:
- tanlangan model va narx manbasi (sana bilan);
- `.env` ga yoziladigan o'zgaruvchilar nomlari;
- bitta chaqiruvning taxminiy xarajati va kunlik limitdagi maksimal xarajat;
- rasmiy hujjatdan o'qilmay qolgan joylar.
