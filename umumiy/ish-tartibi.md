# Ish tartibi: branch, commit, vositalar va hisobot

Skill'lar shu qoidalarga tayanadi. Loyiha `CLAUDE.md` faylidagi va u import qilgan shablondagi farqlar ustun turadi, lekin faqat format, buyruq va tilda: xavfsizlik, git himoyasi va `.env` qoidalari bekor qilinmaydi.

## 1. Branch

1. `git rev-parse --show-toplevel`. Git repo bo'lmasa, to'xta: yangi loyihada `/yangi-loyiha` ni taklif qil. Tayyor loyihada `git init -b main` ni taklif qil va ruxsat bilan shu tartibda bajar (`/qabul` va qo'llanma 9-bo'limida ham shu tartib):
   - `.gitignore` ([git.md](git.md), 8-bo'lim) va `for p in .env node_modules/x .venv/x; do git check-ignore -q --no-index "$p" || echo "ignore emas: $p"; done` (hech narsa chiqmasligi kerak: natija faqat `-q` kodidan, `-v` faqat qoidani ko'rsatadi);
   - `git add -A`, keyin `python3 ~/.claude/hooks/maxfiy-tekshir.py --hammasi`: u indeksdagi fayllarni ko'radi, shuning uchun `git add` dan keyin turadi. Sandbox ichida `git add -A` placeholder'larga urilib yiqiladi: uni foydalanuvchi `! git add -A` bilan bajaradi ([git.md](git.md), 9-bo'lim);
   - topilma bo'lsa (kod 1 yoki 2), to'xta va ko'rsat: fayl `git rm --cached` bilan indeksdan chiqarilib `.gitignore` ga yoziladi yoki kalit `.env` ga ko'chiriladi, keyin `git add -A` va tekshiruv qayta;
   - `python3 ~/.claude/hooks/git-toza.py` ni ko'rsat;
   - boshlang'ich commit (`chore: boshlang'ich holat`) `main` ga faqat foydalanuvchi ro'yxatni tasdiqlagach qilinadi.
2. `python3 ~/.claude/hooks/git-toza.py`: sandbox placeholder'larisiz `git status --short` ([git.md](git.md), 9-bo'lim). Toza bo'lmasa, o'zgarishlarni ko'rsat va AskUserQuestion bilan so'ra: "Davom et" yoki "To'xta".
3. `git branch --show-current`:
   - `main` yoki `master` bo'lsa, `git switch -c <tur>/<nom>` bilan yangi branch och. Tur va nom: [git.md](git.md), 1-bo'lim;
   - boshqa branch'da bo'lsang, AskUserQuestion bilan so'ra: "Shu branch'da davom et" yoki "Yangi branch och".

## 2. Commit

- Commit faqat ruxsat bilan qilinadi. Fayllar ro'yxati va xabarni ko'rsat, keyin AskUserQuestion bilan so'ra: "Ha", "Xabarni o'zgartiraman", "Hozir commit qilma".
- Fayllar nomi bilan stage qilinadi: `git add <fayllar>`. `git add -A` va `git add .` ishlatilmaydi. Yagona istisno: 1-bo'limdagi boshlang'ich commit, u yerda `git add -A` dan keyin `maxfiy-tekshir --hammasi` va `git status --short` keladi. `.env` fayllari hech qachon stage qilinmaydi.
- Xabar formati, turlar va taqiqlangan bo'sh xabarlar: [git.md](git.md), 2-bo'lim. Commit'dan oldin lint va testlar o'tadi (4-bo'lim).
- Push va `main` ga merge qilinmaydi. Ularni foydalanuvchi o'zi qiladi ([git.md](git.md), 6–7-bo'limlar).

## 3. Vositalar

Buyruqlar loyiha `CLAUDE.md` faylidan va u import qilgan shablondan olinadi. Ikki rejim bor:

| Rejim      | Qaysi skill'larda                                   | Qoida                                                                                                                                                  |
| ---------- | --------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Tekshirish | `/tahlil`, `/topshir`, `/xavfsizlik`                | Faqat loyihada allaqachon o'rnatilgan vosita. `npx`, `uvx` va `uv run` taqiqlangan: ular paket yuklashi yoki `.venv` yaratishi mumkin. `--fix` va `--write` taqiqlangan |
| Ish        | Kodni o'zgartiradigan skill'lar                     | Har bir o'zgarishdan keyin lint va testlar ishga tushiriladi. Vosita yo'q bo'lsa, o'rnatishni taklif qil, o'zing yuklab olma                         |

Tekshirish rejimidagi buyruqlar:

| Nima                 | Buyruq                                                                                              | Qachon                                   |
| -------------------- | --------------------------------------------------------------------------------------------------- | ---------------------------------------- |
| Python lint va format | `.venv/bin/ruff check .`, `.venv/bin/ruff format --check .`                                        | `.venv/bin/ruff` bo'lsa                  |
| Python testlar       | `.venv/bin/pytest`                                                                                  | `.venv/bin/pytest` bo'lsa                |
| Django               | `.venv/bin/python manage.py check`                                                                  | `manage.py` bo'lsa                       |
| JS/TS                | `node_modules/.bin/eslint .`, `node_modules/.bin/tsc --noEmit`, `node_modules/.bin/prettier --check .` | ular bo'lsa                              |
| JS testlar           | `npm test` yoki `node_modules/.bin/vitest run`                                                      | `package.json` da `test` skripti bo'lsa  |
| PHP                  | har bir `.php` faylga `php -l`, `vendor/bin/php-cs-fixer fix --dry-run`, `vendor/bin/phpunit`         | ular bo'lsa                              |
| Go                   | `test -z "$(gofmt -l .)"`, `go vet ./...`, `go test ./...`, `golangci-lint run`. Modul yuklanmasligi uchun `GOPROXY=off` bilan | `go.mod` bo'lsa. Keshda modul bo'lmasa `⏭️` |
| Bog'liqliklar        | `npm audit --omit=dev`, `.venv/bin/pip-audit`, `composer audit`, `govulncheck ./...`                | lock fayl va vosita bo'lsa               |

- `web-app` turida `backend/` va `frontend/` alohida, har biri o'z papkasida tekshiriladi. Monorepo'da qaysi qismlar tekshirilishi: [monorepo.md](monorepo.md), 4–5-bo'limlar.
- Vosita yo'q bo'lsa, natijada `⏭️ o'rnatilmagan` deb yoz va o'tkazib yubor.
- Testlardan keyin `python3 ~/.claude/hooks/git-toza.py` ni qayta ishga tushir. Ishchi daraxt o'zgargan bo'lsa (kesh fayllardan tashqari), buni ayt: testlar repo ichiga yozyapti.
- Qidiruvda `node_modules`, `vendor`, `.venv`, `dist`, `build`, `.git` va lock fayllar o'tkazib yuboriladi. `.env` o'qilmaydi.

## 4. Hisobot

Har bir skill oxirida:

1. **Nima o'zgardi:** fayllar va har biri bo'yicha bir jumla, commit hash.
2. **Nimani tekshirish kerak:** qo'lda sinash qadamlari.
3. **Qanday xavflar bor:** buzilishi mumkin bo'lgan joylar va ochiq savollar.

Kod o'zgargan bo'lsa, vazifani yopish uchun `/yakunla` ni taklif qil.

## 5. Loyiha profili

Ba'zi qoidalar faqat ma'lum turdagi loyihada majburiy. Profil loyiha `CLAUDE.md` faylining "Loyihaga xos" bo'limiga va `docs/PROJECT_MAP.md` ning "Profil" bo'limiga yoziladi, har biri alohida qatorda:

```text
- Multi-tenant: ha (tenant: Organization, ajratish: tenant_id, RLS: ha)
- Bot: multibot (kirish rejimi standarti: owner)
- Tuzilma: monorepo
```

| Profil qatori | Majburiy qoidalar |
| --- | --- |
| `Multi-tenant: ha` | [multi-tenant.md](multi-tenant.md): har kirish nuqtasida egasi tekshiruvi, RLS, A/B testlari va MT tekshiruvlari |
| `Tuzilma: monorepo` | [monorepo.md](monorepo.md): qismlar, har qismda o'z `CLAUDE.md` va shablon, lint va testlar faqat o'zgargan va bog'liq qismlar uchun, xarita qismlarga bo'lingan |
| `Bot: multibot` | [multibot.md](multibot.md): bitta jarayon ko'p tokenga webhook orqali, shifrlangan tokenlar, kirish rejimi; odatda `Multi-tenant: ha` bilan birga |

- **Har skill ish boshida profilni o'qiydi.** Profil qatori bo'lsa, jadvaldagi fayl skill'ning o'z qoidalari bilan birga qo'llanadi va hisobotda "Profil: ..." deb aytiladi.
- **Profil yozilmagan, lekin belgilari bor** (masalan, `multi-tenant.md`, 1-bo'lim): foydalanuvchidan so'raladi, profil qatori ruxsat bilan qo'shiladi. Taxmin qilinmaydi.
- **Profil yo'q loyihada** bu qoidalar qo'llanmaydi.
