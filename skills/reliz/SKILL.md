---
name: reliz
description: Reliz tayyorlaydi - oxirgi tag'dan beri commit'lar bo'yicha semver versiyasini taklif qiladi, versiya fayllari va CHANGELOG yozuvini commit qiladi, binar fayllar uchun SHA-256 checksum va Ed25519 raqamli imzo (/go-servis agenti bilan bir xil format) tayyorlaydi, o'z-o'zini yangilaydigan dasturda imzolangan manifest va bosqichma-bosqich chiqarish rejasini beradi. Imzosiz yangilanish tarqatilmaydi. Push, tag, tag push va GitHub Release'ni foydalanuvchi qiladi - skill faqat buyruqlarni tayyorlaydi, maxfiy kalitni o'qimaydi. Qachon: versiya chiqarish, binarni tarqatish yoki agentlarni yangilash kerak bo'lganda.
argument-hint: "[patch | minor | major | v<versiya>] [izoh]"
disable-model-invocation: true
allowed-tools: Read(~/.claude/umumiy/**) Read(~/.claude/skills/go-servis/**) Bash(git status *) Bash(python3 ~/.claude/hooks/git-toza.py *) Bash(git diff *) Bash(git log *) Bash(git branch *) Bash(git switch *) Bash(git add *) Bash(git commit *) Bash(git rev-parse *) Bash(git describe *) Bash(git tag --list *) Bash(sha256sum *) Bash(go run ./cmd/imzo verify *) Bash(python3 ~/.claude/hooks/maxfiy-tekshir.py *)
---

# /reliz — versiya, checksum va imzo

Argumentlar: $ARGUMENTS. Versiya berilmasa, commit'lar bo'yicha taklif qilinadi.

Qoidalar:
- `~/.claude/umumiy/ish-tartibi.md`: branch, commit, vositalar, profil (monorepo), hisobot;
- `~/.claude/umumiy/testlar.md`: testlar.

Tafsilotlar: [semver.md](semver.md), [imzo.md](imzo.md). Andozalar: [andozalar/imzo.go](andozalar/imzo.go), [andozalar/manifest.json](andozalar/manifest.json). Agent tomoni: `~/.claude/skills/go-servis/agent-xavfsizlik.md`.

**Skill qilmaydi:** push, tag yaratish va push, GitHub Release, `main` ga merge. Ular uchun buyruqlar raqamlangan ro'yxatda beriladi. Maxfiy kalit o'qilmaydi va so'ralmaydi: imzolash buyrug'ini foydalanuvchi o'zi bajaradi.

## 1. Holat

- `python3 ~/.claude/hooks/git-toza.py` toza bo'lishi kerak, aks holda to'xta (sandbox placeholder'lari hisobga olinmaydi). Joriy branch va `main` bilan farq ko'rsatiladi.
- Oxirgi tag: `git describe --tags --abbrev=0`. Undan beri commit'lar va `docs/CHANGELOG.md` yozuvlari o'qiladi.
- Loyiha turi: versiya fayllari ([semver.md](semver.md), 2-bo'lim), binar tarqatiladimi (`Makefile`, `dist/`), o'z-o'zini yangilaydigan agent bormi.

## 2. Versiya

[semver.md](semver.md), 1-bo'lim bo'yicha taklif: yangi versiya, sababi bo'lgan commit'lar ro'yxati bilan. AskUserQuestion bilan tasdiq yoki boshqa versiya.

## 3. Relizdan oldingi tekshiruv

- Lint va testlar (`ish-tartibi.md`, 3-bo'lim). Yiqilsa, to'xta.
- `python3 ~/.claude/hooks/maxfiy-tekshir.py --hammasi`. Topilma bo'lsa, to'xta.
- Oxirgi `/xavfsizlik` natijasi yo'q yoki eski bo'lsa, uni taklif qil (majburiy emas).
- **O'z-o'zini yangilaydigan dastur:** agent kodi [imzo.md](imzo.md), 6-bo'lim (R-01–R-05) bo'yicha o'qib tekshiriladi. R-01–R-03 dan birortasi yo'q bo'lsa, 🔴: reliz to'xtatiladi va avval tuzatish (`/xato`) taklif qilinadi. Imzosiz yangilanish tarqatilmaydi.

## 4. Commit

- Branch: `chore/reliz-v<versiya>` (`ish-tartibi.md`, 1-bo'lim).
- Versiya fayllari yangilanadi, `docs/CHANGELOG.md` ga yangi yozuv qo'shiladi ([semver.md](semver.md), 2–3-bo'limlar).
- Commit ruxsat bilan: `chore(reliz): v<versiya>`.

## 5. Binar, checksum va imzo (binar tarqatilsa)

1. `cmd/imzo` yo'q bo'lsa, [andozalar/imzo.go](andozalar/imzo.go) dan ruxsat bilan qo'shiladi. Kalit juftligi yo'q bo'lsa, `keygen` buyrug'i foydalanuvchiga beriladi ([imzo.md](imzo.md), 1-bo'lim).
2. Build ruxsat bilan: `make build VERSION=v<versiya>` → `dist/` va `SHA256SUMS`.
3. Imzolash buyrug'i foydalanuvchiga beriladi ([imzo.md](imzo.md), 3-bo'lim). Natijani u xabar qiladi.
4. Imzo ochiq kalit bilan tekshiriladi: `go run ./cmd/imzo verify ...` va `sha256sum -c`. O'tmasa, to'xta.

## 6. Yangilanish manifesti (agent bo'lsa)

[andozalar/manifest.json](andozalar/manifest.json) dan `dist/manifest.json` to'ldiriladi: `ulush` boshlanishi 5, `raqam` oldingi manifestdan +1 (`docs/DEPLOY.md`, "Relizlar"), `muddati` ([imzo.md](imzo.md), 4-bo'lim). Foydalanuvchi uni imzolaydi, skill imzoni tekshiradi. Bosqichlar jadvali va to'xtatish, orqaga qaytarish usuli [imzo.md](imzo.md), 5-bo'limdan hisobotga yoziladi.

## 7. Foydalanuvchi bajaradigan buyruqlar

`text` blokida, raqamlangan:
1. branch'ni ko'rib chiqish va `main` ga merge;
2. `git tag -a v<versiya> -m "v<versiya>"` (`main` dagi merge commit'ida), `git push origin v<versiya>`;
3. `gh release create v<versiya> dist/* --title v<versiya> --notes-file <CHANGELOG yozuvi>` yoki GitHub web sahifasi;
4. agent bo'lsa: manifestni joylash va bosqichlar.

## Misol

```text
/reliz
/reliz minor yangi amal: servis_holati
```

## Hisobot

`ish-tartibi.md`, 4-bo'lim. Qo'shimcha:
- versiya va sababi;
- `dist/` fayllari, SHA-256 va imzo tekshiruvi natijasi;
- R-01–R-05 natijasi (agent bo'lsa);
- 7-qadamdagi buyruqlar va rollout bosqichlari.
