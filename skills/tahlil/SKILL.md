---
name: tahlil
description: Tayyor loyihani faqat o'qib, har bir faylini oxirgi qatorigacha tekshiradigan audit. Fayllar o'qildi, qisman yoki o'qilmadi deb belgilanadi, 150+ faylli loyiha modullarga bo'linadi, fayllararo ulanishlar xaritasi tuziladi. Natija docs/AUDIT.md va docs/AUDIT-inventar.md ga yoziladi (majburiy qamrov hisoboti, 🔴/🟡/🟢, fayl:qator dalili). Qachon: tayyor loyihada ish boshlashdan oldin yoki docs/AUDIT.md yo'q bo'lsa, plan mode'da; qamrov TO'LIQ EMAS bo'lsa, /tahlil qolgan.
argument-hint: "[papka | qolgan, ixtiyoriy]"
disable-model-invocation: true
disallowed-tools: Edit NotebookEdit
allowed-tools: Read(~/.claude/umumiy/**) Bash(git check-ignore *) Bash(python3 ~/.claude/hooks/git-toza.py *)
---

# /tahlil — to'liq audit

Bu skill faqat o'qiydi. Kod, konfiguratsiya, bog'liqliklar va git holati o'zgarmaydi, hech narsa tuzatilmaydi. Faqat `docs/AUDIT.md` va `docs/AUDIT-inventar.md` yoziladi, eski audit bo'lsa ularning sanali arxivi ham (7-bo'lim). Ular ham reja tasdiqlangandan keyin yoziladi. `disallowed-tools` cheklovi foydalanuvchining keyingi xabarida bekor bo'ladi (0-qadam javob kutadi): Edit taqiqi shu qoidaga tayanadi va skill oxirigacha amal qiladi. Yagona istisno: pytest va `alembic check` bazaga yozishi mumkin, shuning uchun ular plan mode'da ham faqat ruxsat bilan va faqat lokal test bazasi tasdiqlansa ishga tushadi ([asboblar.md](asboblar.md), 4-bo'lim).

Qamrov: $ARGUMENTS. Bo'sh bo'lsa, butun loyiha tekshiriladi. `qolgan` bo'lsa, oldingi auditda o'qilmagan va qisman o'qilgan fayllar: [qamrov.md](qamrov.md), 6-bo'lim. Maqsad: qamrovdagi **har bir fayl oxirgi qatorigacha o'qilgan** bo'lsin (100%).

Umumiy qoidalar:
- vositalar: `~/.claude/umumiy/ish-tartibi.md`, 3-bo'lim;
- fayllararo tekshiruvlar va ulanishlar xaritasi: `~/.claude/umumiy/fayllararo.md`;
- xavfsizlik: `~/.claude/umumiy/xavfsizlik.md`.

## 0. Rejim

- Plan mode'da bo'lmasang, unga o'tishni taklif qil (`Shift+Tab` yoki `/plan`) va javobni kut.
- Foydalanuvchi plan mode'siz davom etishni aytsa, davom et. Lekin 7-qadamdagi tasdiqqacha hech narsa yozma.

## 1. Loyihani tanish

- O'qi: `CLAUDE.md`, `README*`, `docs/` (jumladan `docs/PROJECT_MAP.md`), manifest fayllar. Loyiha turini (`~/.claude/skills/yangi-loyiha/turlar.md`, 1-bo'lim: `sayt`, `tg-bot`, `web-app`, `node`, `go`, `monorepo`) va profilini (`~/.claude/umumiy/ish-tartibi.md`, 5-bo'lim) aniqla.
- Git holati: `git rev-parse --short HEAD`, `git branch --show-current`, `python3 ~/.claude/hooks/git-toza.py` (sandbox placeholder'larisiz `git status --short`). Git bo'lmasa, buni auditga yoz.

## 2. Inventar

- **Fayllar ro'yxati:** `git ls-files --cached --others --exclude-standard` (hali `git add` qilinmaganlar ham), git bo'lmasa Glob ([qamrov.md](qamrov.md), 1-bo'lim). **Qamrovdan chiqariladi** (sababi bilan inventarga yoziladi): `node_modules`, `vendor`, `.venv`, `dist`, `build`, lock fayllar, binar, minify qilingan yoki generatsiya qilingan fayllar, avtomatik yaratilgan migratsiyalar, `.env`.
- **Qatorlar soni:** `git ls-files -z --cached --others --exclude-standard | xargs -0 wc -l`. Qamrov papka bilan berilgan bo'lsa, faqat shu papka.
- **Inventar** [inventar-formati.md](inventar-formati.md) bo'yicha xotirada tuziladi, hamma fayl `[ ]` holatida. Holatlar: `[x]` o'qildi, `[~]` qisman, `[ ]` o'qilmadi. Faylga u 7-qadamda yoziladi.
- **Yaqinda qo'shilgan kirish nuqtalari** (`~/.claude/umumiy/xavfsizlik.md`, X-27): ularning fayllari birinchi qismlarga kiradi va topshiriqda "ustuvor" deb belgilanadi. Natija `AUDIT.md` ning alohida bo'limiga yoziladi ([audit-formati.md](audit-formati.md)).

## 3. Avtomatik tekshiruvlar

- Faqat loyihada o'rnatilgan vositalar, tekshirish rejimida, hech narsa o'zgartirilmaydi: [asboblar.md](asboblar.md). Ro'yxat: `tsc --noEmit`, eslint, mypy yoki pyright, ruff yoki flake8 (loyiha config'iga qarab), `manage.py check`, `go vet`, `go build ./...`.
- pytest va `alembic check` bazaga yoki tashqi xizmatga ulanishi mumkin. Avval ular nimaga ulanishini (env o'zgaruvchi nomlari, mock'lar) va test bazasi ajratilganini ko'rsat, AskUserQuestion bilan ruxsat va "baza lokal test bazasi" tasdig'ini so'ra. Ruxsat bo'lmasa `🚫 ruxsat berilmadi`, testlar faqat bor-yo'qligi bo'yicha baholanadi.
- Yo'q yoki ishlamagan vosita sababi bilan yoziladi.

## 4. Qismlar va tekshiruvchilar

- **150 tadan kam fayl:** fayllarni modul yoki papka bo'yicha qismlarga bo'l, har bir qismda ~3000 qatorgacha. 3000 qatordan katta fayl alohida qism bo'ladi.
- **150+ fayl:** loyihani modullarga bo'l, har modulni alohida subagent to'liq o'qiydi, modul xaritasi rejada ko'rsatiladi ([qamrov.md](qamrov.md), 3-bo'lim).
- Har bir qismga `tekshiruvchi` subagent'ini [topshiriq-andozasi.md](topshiriq-andozasi.md) bo'yicha ishga tushir. Topshiriqda **aniq fayl ro'yxati va har bir faylning qatorlar soni** bo'ladi. Multi-tenant loyihada topshiriqqa `~/.claude/umumiy/multi-tenant.md` ning 9-bo'limidagi MT ro'yxati va egasi zanjiri qo'shiladi.
- Qismlar parallel tekshiriladi, bir vaqtda ko'pi bilan 6 ta. Qolganlari keyingi to'lqinlarda, lekin shu ishga tushirishning o'zida.
- `tekshiruvchi` mavjud bo'lmasa, xuddi shu topshiriqni `Explore` subagent'iga ber, unga `tekshiruvchi.md` dagi "Ish tartibi", "Nimani tekshirasan", "Darajalar", "Qat'iy qoidalar" va "Javob formati" bo'limlarini to'liq qo'shib ([topshiriq-andozasi.md](topshiriq-andozasi.md), "Explore fallback").

## 5. Qamrovni tekshirish

- Har bir javobdagi `## O'qilgan fayllar` ro'yxatini topshiriq bilan solishtir ([qamrov.md](qamrov.md), 2-bo'lim jadvali): `N/N` va `(N+1)/N` (oxirgi qatorda yangi qator yo'q), bo'sh fayl `0/0`, bir qatorli fayl `1/0` → `[x]`; `k/N`, 0 < k < N → `[~]`; javobda yo'q yoki `0/N` (N > 0) → `[ ]`.
- `[ ]` va `[~]` fayllarni yangi topshiriq bilan qayta yubor, ko'pi bilan 2 marta. Shundan keyin ham qolganini o'zing Read bilan bo'laklab o'qi.
- Hech bir fayl "keyinroq" yoki "muhim emas" deb qoldirilmaydi. `[ ]` va `[~]` faqat texnik sabab bilan, aniq xato matni bilan qoladi ([qamrov.md](qamrov.md), 4-bo'lim).
- Qamrov foizi: `[x]` fayllar soni / qamrovdagi barcha fayllar soni.

## 6. Fayllararo tekshiruvlar va birlashtirish

- `~/.claude/umumiy/fayllararo.md` dagi barcha tekshiruvlarni (1–11) o'zing bajar. Har bir juftni ✅ mos / ❌ mos emas / ❔ tekshirib bo'lmadi deb, `fayl:qator` bilan ulanishlar xaritasiga yoz ([inventar-formati.md](inventar-formati.md)). ❌ lar topilma bo'ladi, turi `fayllararo`.
- `.gitignore`: `~/.claude/umumiy/git.md`, 8-bo'limdagi har namunani `git check-ignore -q --no-index` bilan tekshir. Ignore yoki yo'qligi faqat shu kod: 0 — ignore, 1 — ignore emas. Yo'q qatorlar bitta topilma bo'ladi, turi `konfiguratsiya`, Fayl `.gitignore:<oxirgi qator>` (fayl yo'q bo'lsa `.gitignore:0`), ro'yxati sababda. `.env` qatorlari yo'q bo'lsa 🟡 (X-02 bilan birlashtir), qolganlari 🟢. Teskari namunalar ham tekshiriladi: ignore bo'lmasligi kerak bo'lganlar (`.env.example`, `internal/build/x.go`) uchun 0 kod ham topilma. Sababi `git check-ignore -v --no-index <namuna>` chiqargan qoida bilan yoziladi, masalan `.gitignore:12:build/`. `-v` ning kodi natija emas: `.env.example` uchun u `!.env.example` inkor qoidasini chiqarib 0 qaytaradi, `-q` esa 1 (git.md, 8-bo'lim). `.env.example` ignore bo'lsa 🟡: shablon repo'ga tushmaydi.
- Multi-tenant bo'lsa, MT topilmalari (turi `xavfsizlik`, sababida MT ID) birlashtiriladi va yakuniy hisobotda `/tenant-tekshir` taklif qilinadi.
- Dublikat topilmalarni birlashtir.
- Har bir 🔴 topilmani tegishli qatorlarni o'zing o'qib tasdiqla. Tasdiqlanmaganini olib tashla yoki darajasini pasaytir.
- `fayl:qator` dalili yo'q topilma yozilmaydi.
- ID'lar `A-001` dan boshlanadi: avval 🔴, keyin 🟡, keyin 🟢. Format: [audit-formati.md](audit-formati.md).

## 7. Reja va yozish

- **Reja sifatida ko'rsat:**
  - qamrov hisoboti ([qamrov.md](qamrov.md), 5-bo'lim): `QAMROV: TO'LIQ` yoki `QAMROV: TO'LIQ EMAS` qatori, qisman va o'qilmagan fayllar sababi bilan, ulanishlar va asboblar;
  - har bir daraja bo'yicha topilmalar soni;
  - barcha 🔴 va 🟡 topilmalarning ID va sarlavhasi;
  - 🟢 topilmalar soni;
  - oxirgi qadam: "Tasdiqlasangiz, `docs/AUDIT.md` va `docs/AUDIT-inventar.md` ni yozaman".
- **Eski audit bo'lsa,** rejada buni ayt. Tasdiqdan keyin eskilarini sanali nom bilan saqla: `docs/AUDIT-<eski sana>.md` va `docs/AUDIT-inventar-<eski sana>.md`. Shu nom band bo'lsa (bir kunda ikkinchi audit), oxiriga `-2`. `qolgan` rejimida arxiv olinmaydi, audit to'ldiriladi.
- **Tasdiqdan keyin** faqat shu ikki faylni va (eski audit bo'lsa) arxivlarni yoz. Kerak bo'lsa `docs/` papkasini yarat.

## 8. Tuzatishni so'rash

- AskUserQuestion bilan so'ra: "Qaysilarini tuzatamiz?" Variantlar: "Barcha 🔴", "🔴 va 🟡", "ID'larni o'zim tanlayman", "Hozircha hech qaysi".
- Javobga mos buyruqni ko'rsat, masalan `/tuzat kritik` yoki `/tuzat A-001 A-004`.
- `/tuzat` ni o'zing ishga tushirma.

## Misol

```text
/tahlil              # butun loyiha
/tahlil backend/     # faqat backend papkasi
/tahlil qolgan       # oldingi auditda o'qilmagan va qisman o'qilgan fayllar
```

## Yakuniy hisobot

- **Qamrov hisoboti, majburiy** ([qamrov.md](qamrov.md), 5-bo'lim): `QAMROV: TO'LIQ (Y/Y)` yoki `QAMROV: TO'LIQ EMAS (X/Y)` va keyingi buyruq `/tahlil qolgan`; `X/Y fayl to'liq o'qildi`, qisman va o'qilmaganlar sababi bilan; ulanishlar ✅ N · ❌ N · ❔ N; asboblar natijasi, o'tkazib yuborilganlari sababi bilan.
- Jami: 🔴 N · 🟡 N · 🟢 N.
- Eng muhim 3 ta xavf.
