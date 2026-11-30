---
name: ci
description: GitHub Actions CI workflow'ini yaratadi yoki yangilaydi - loyiha turiga qarab faqat sozlangan vositalar (ruff, pytest, manage.py check, eslint, tsc, vitest, build, gofmt, go vet, go test, golangci-lint), uv, npm va pip keshi, kerak bo'lsa PostgreSQL service, faqat pull_request va main'ga push trigger'lari, contents read huquqi. Action versiyalarini har gal rasmiy manbadan o'qiydi. Branch himoyasini (rulesets) qanday yoqishni aytadi, o'zi yoqmaydi. Qachon: loyihada CI yo'q bo'lsa, topshirishdan oldin yoki /qabul CI yo'qligini ko'rsatganda.
argument-hint: "[auto | python | node | web-app | go] [izoh]"
disable-model-invocation: true
allowed-tools: Read(~/.claude/umumiy/**) Bash(git status *) Bash(git diff *) Bash(git log *) Bash(git branch *) Bash(git switch *) Bash(git add *) Bash(git commit *) Bash(git rev-parse *) Bash(git ls-files *) Bash(actionlint *) WebFetch(domain:github.com) WebFetch(domain:docs.github.com) WebFetch(domain:docs.astral.sh) WebFetch(domain:golangci-lint.run)
---

# /ci — GitHub Actions: lint, test, build

Argumentlar: $ARGUMENTS. Bo'sh yoki `auto` bo'lsa, tur loyihadan aniqlanadi.

Qoidalar `~/.claude/umumiy/` da:
- `ish-tartibi.md`: branch, commit, vositalar (3-bo'lim: qaysi buyruqlar), hisobot;
- `testlar.md`: tashqi xizmatlarsiz testlar.

Batafsil: [qoidalar.md](qoidalar.md). Andoza: [andozalar/ci.yml](andozalar/ci.yml).

**CI faqat tekshiradi.** Deploy uchun `/deploy` bor. Workflow'ga maxfiy kalit yozilmaydi va `secrets.` ishlatilmaydi.

## 1. Loyihani o'qish

- O'qiladi: `CLAUDE.md`, shablon, manifestlar (`pyproject.toml`, `requirements*.txt`, `package.json`), lint va test config'lari, `docker-compose.yml` (PostgreSQL versiyasi).
- `web-app` turida `backend/` va `frontend/` alohida job bo'ladi. `go.mod` bo'lsa, `go` job qo'shiladi.
- **Monorepo** (profil `Tuzilma: monorepo`): [qoidalar.md](qoidalar.md), 7-bo'lim va [andozalar/ci-monorepo.yml](andozalar/ci-monorepo.yml). Faqat o'zgargan qismlar tekshiriladi, branch himoyasida faqat `ci-ok` majburiy.
- Mavjud `.github/workflows/` ko'rib chiqiladi:
  - `ci.yml` bor bo'lsa, ustidan yozilmaydi. Farq ko'rsatiladi va ruxsat so'raladi;
  - boshqa workflow'lar (`pages.yml`) o'zgartirilmaydi.

## 2. Qadamlar ro'yxati

- Qadamlar [qoidalar.md](qoidalar.md), 2-bo'lim bo'yicha faqat sozlangan vositalardan tanlanadi.
- Har bir qadam lokal ham ishga tushiriladi (`ish-tartibi.md`, 3-bo'lim). Lokal yiqilgan qadam CI'ga yashil deb qo'shilmaydi:
  - foydalanuvchiga aytiladi;
  - avval tuzatish (`/xato`) yoki qadamni vaqtincha qo'shmaslik taklif qilinadi.
- Testlar PostgreSQL talab qilsa, service container qo'shiladi.

## 3. Versiyalar

[qoidalar.md](qoidalar.md), 3-bo'lim. Har action uchun README va `/releases/latest` WebFetch bilan o'qiladi. O'qib bo'lmasa, foydalanuvchidan versiyani so'raladi. Xotiradan yozilmaydi.

## 4. Reja va yozish

1. Reja ko'rsatiladi:
   - job'lar va qadamlar;
   - trigger'lar;
   - kesh;
   - action versiyalari va manbalari;
   - lokal natija.
2. Tasdiqdan keyin branch: `chore/ci` (`ish-tartibi.md`, 1-bo'lim).
3. `.github/workflows/ci.yml` andozadan yoziladi. Loyihada yo'q qadamlar va job'lar olib tashlanadi, o'rinbosarlar to'ldiriladi.
4. `actionlint` o'rnatilgan bo'lsa, u bilan tekshiriladi ([qoidalar.md](qoidalar.md), 5-bo'lim).

## 5. Branch himoyasi

[qoidalar.md](qoidalar.md), 6-bo'lim bo'yicha qadam-baqadam yo'riqnoma beriladi. Rulesets sahifasi WebFetch bilan qayta o'qiladi. Sozlamani foydalanuvchi GitHub'da o'zi qiladi: skill GitHub API va `gh` orqali hech narsa o'zgartirmaydi.

## 6. Yakunlash

- `README.md` ga CI haqida bir qator yoziladi: nima tekshiriladi.
- `docs/CHANGELOG.md` ga yozuv qo'shiladi.
- Commit ruxsat bilan: `ci: GitHub Actions lint va testlar`.
- Push'ni foydalanuvchi qiladi. Keyin GitHub'dagi **Actions** sahifasida birinchi natija tekshiriladi.

## Misol

```text
/ci
/ci web-app backend testlari PostgreSQL bilan
```

## Hisobot

`ish-tartibi.md`, 4-bo'lim. Qo'shimcha:
- job'lar va qadamlar jadvali;
- action versiyalari va manbalari;
- branch himoyasi yo'riqnomasi;
- lokal yiqilgan va CI'ga qo'shilmagan qadamlar.
