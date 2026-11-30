---
name: go-servis
description: Kichik Go servis yoki serverda ishlaydigan agent quradi - modul tuzilmasi, gofmt, go vet va golangci-lint, table-driven testlar (-race), linux amd64 va arm64 uchun bitta statik binar va checksum, cheklangan huquqli systemd unit. Agent uchun xavfsizlik majburiy - faqat whitelist amallar, ixtiyoriy shell yo'q, Ed25519 bilan imzolangan buyruqlar (nonce va muddat bilan) va imzolangan yangilanishlar, aloqa uzilganda xavfsiz xulq. Serverga ulanmaydi. Qachon: /yangi-loyiha go (yoki monorepo'dagi agent qismi) skeletidan keyin Go servis yoki agent kerak bo'lganda.
argument-hint: "[servis | agent] [qisqa tavsif, ixtiyoriy]"
disable-model-invocation: true
allowed-tools: Read(~/.claude/umumiy/**) Read(~/.claude/shablonlar/**) Bash(git status *) Bash(git diff *) Bash(git log *) Bash(git branch *) Bash(git switch *) Bash(git add *) Bash(git commit *) Bash(git rev-parse *) WebFetch(domain:go.dev) WebFetch(domain:pkg.go.dev) WebFetch(domain:golangci-lint.run) WebFetch(domain:github.com) WebFetch(domain:www.freedesktop.org)
---

# /go-servis — Go servis yoki agent

Argumentlar: $ARGUMENTS

Qoidalar `~/.claude/umumiy/` da:
- `ish-tartibi.md`: branch, commit, vositalar (3-bo'lim), profil, hisobot;
- `xavfsizlik.md`: **Talab** qismlari (X-16, X-23, X-24, X-25);
- `integratsiya.md`: rasmiy hujjat, timeout va retry;
- `testlar.md`: testlar.

Stek, buyruqlar va qoidalar: `~/.claude/shablonlar/go.md`. Tafsilotlar: [tuzilma.md](tuzilma.md), [agent-xavfsizlik.md](agent-xavfsizlik.md). systemd andozasi: [andozalar/servis.service](andozalar/servis.service).

**Serverda hech narsa bajarilmaydi** (`prod.md`). Binar, unit va buyruqlar ro'yxati tayyorlanadi, ularni foydalanuvchi o'zi qo'llaydi.

## 1. Skelet va tur

- **Skelet bor** degani: `CLAUDE.md` da (monorepo'da qism papkasidagi `CLAUDE.md` da) `@~/.claude/shablonlar/go.md` importi bor. Yo'q bo'lsa, to'xta va `/yangi-loyiha go <nom>` ni taklif qil.
- **Tur** argumentdan olinadi, bo'lmasa AskUserQuestion bilan so'raladi:
  - "Servis": HTTP API yoki fon ishchisi;
  - "Agent": serverda o'rnatiladi va markaziy serverdan buyruq oladi. Agentda [agent-xavfsizlik.md](agent-xavfsizlik.md) to'liq majburiy.
- Go kodi allaqachon bo'lsa (`cmd/` va paketlar), yangi skelet yaratilmaydi: mavjud uslubga moslashiladi.

## 2. Talablar: bitta xabarda

1. Nima qiladi (1–3 jumla) va kim bilan aloqa qiladi: server manzili, protokol (HTTPS, WebSocket).
2. Agent bo'lsa: amallar ro'yxati, har biri uchun argumentlar va natija.
3. Platformalar: amd64, arm64 yoki ikkalasi.
4. Konfiguratsiya va maxfiy qiymatlar: nomlari (qiymatlari emas).
5. O'z-o'zini yangilash kerakmi.
6. Serverda qaysi foydalanuvchi bilan va qaysi papkalarga yozadi.

Noaniq bandni bitta AskUserQuestion bilan aniqlashtir. Taxmin qilma.

## 3. Rasmiy hujjat

WebFetch bilan o'qiladi: Go'ning joriy barqaror versiyasi (https://go.dev/dl/), golangci-lint'ni o'rnatish va config formati (https://golangci-lint.run/), systemd direktivalari (https://www.freedesktop.org/software/systemd/man/latest/systemd.exec.html). O'qilmagan sahifa: `integratsiya.md`, 1-bo'lim.

## 4. Reja

Plan mode'da reja tuziladi. Rejada bo'ladi:
- paketlar va ularning vazifasi;
- agent bo'lsa: amallar whitelist jadvali, buyruq formati, imzo va kalitlar, yangilanish oqimi, aloqa uzilgandagi xulq ([agent-xavfsizlik.md](agent-xavfsizlik.md));
- tashqi modullar: har biri uchun nomi, nega kerakligi va standart kutubxonadagi muqobili;
- systemd unit va server papkalari;
- test rejasi.

Tasdiqdan keyin branch: `feat/go-asos` (`ish-tartibi.md`, 1-bo'lim).

## 5. Asos

[tuzilma.md](tuzilma.md) bo'yicha: `go.mod`, `cmd/<nom>`, config, `slog`, muloyim to'xtash, versiya, `Makefile`, `.golangci.yml`. Agent bo'lsa, `internal/imzo` va whitelist dispatcher. Keyin format, lint va testlar, so'ng commit (ruxsat bilan).

## 6. Funksiyalar: birma-bir

Har funksiya (agentda har amal) uchun: kod → table-driven test → `gofmt`, `go vet`, `golangci-lint`, `go test -race` → commit ruxsat bilan: `feat(<qamrov>): <funksiya>`. Agentda har amalga [agent-xavfsizlik.md](agent-xavfsizlik.md) ning 7-bo'limidagi testlar ham yoziladi.

## 7. Build va systemd

- Build: [tuzilma.md](tuzilma.md), 3-bo'lim. Ikkala arxitektura uchun binar va `SHA256SUMS`.
- Unit: [andozalar/servis.service](andozalar/servis.service) dan `deploy/systemd/<nom>.service`. Loyihaga keraksiz huquq qo'shilmaydi.
- `docs/DEPLOY.md` ga foydalanuvchi bajaradigan buyruqlar yoziladi: foydalanuvchi yaratish, binar va unit'ni o'rnatish, `systemctl enable --now`, `systemd-analyze security <nom>`, loglar. Agentda root talab qiladigan amal (`servis_qayta`) bo'lsa, polkit versiyasini tekshirish (`pkaction --version`) va polkit qoidasini o'rnatish ham yoziladi ([agent-xavfsizlik.md](agent-xavfsizlik.md), 2-bo'lim).

## 8. Yakunlash

- `docs/PROJECT_MAP.md`: paketlar, amallar ro'yxati (agent) va "O'zgarmas kontrakt" ga buyruq formati va amal nomlari.
- `docs/` yangilanadi, `.env.example` ga nomlar qo'shiladi.
- Taklif qilinadi: CI uchun `/ci`, reliz, checksum va imzo uchun `/reliz`.

## Misol

```text
/go-servis agent server holatini yig'ib, ruxsat berilgan servislarni qayta ishga tushiradi
/go-servis servis webhook'larni qabul qilib navbatga yozadi
```

## Hisobot

`ish-tartibi.md`, 4-bo'lim. Qo'shimcha:
- amallar whitelist jadvali (agent);
- build natijasi: fayllar va SHA-256;
- serverda bajariladigan buyruqlar va `systemd-analyze security` natijasini tekshirish eslatmasi;
- kalitlar qayerda turishi, ikki xil kalit alohida:
  - buyruq imzolash kaliti (agent): maxfiy kalit markaziy serverda (KMS yoki alohida xizmat), agentda faqat ochiq kalit, binarda yoki config'da ([agent-xavfsizlik.md](agent-xavfsizlik.md));
  - reliz imzolash kaliti: maxfiy kalit faqat foydalanuvchida (`~/.claude/skills/reliz/imzo.md`).
