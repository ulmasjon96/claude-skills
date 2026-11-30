# CI qoidalari: GitHub Actions

## 1. Rasmiy manbalar

| Nima | Manba |
| --- | --- |
| Workflow sintaksisi (`on`, `permissions`, `concurrency`, `paths`) | https://docs.github.com/en/actions/writing-workflows/workflow-syntax-for-github-actions |
| PostgreSQL service container | https://docs.github.com/en/actions/use-cases-and-examples/using-containerized-services/creating-postgresql-service-containers |
| Action'lar va versiyalari | https://github.com/actions/checkout, https://github.com/actions/setup-node, https://github.com/actions/setup-python, https://github.com/astral-sh/setup-uv (har birining `/releases/latest` sahifasi) |
| uv buyruqlari (`--locked`) | https://docs.astral.sh/uv/reference/cli/ |
| Rulesets (branch himoyasi) | https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/creating-rulesets-for-a-repository, qoidalar: `.../available-rules-for-rulesets` |
| Workflow linter | https://github.com/rhysd/actionlint |
| Go: `setup-go`, golangci-lint | https://github.com/actions/setup-go, https://github.com/golangci/golangci-lint-action, https://golangci-lint.run/ |

## 2. Qaysi qadamlar qo'shiladi

Faqat loyihada **sozlangan** vosita qo'shiladi. CI lokal buyruqlarni takrorlaydi, yangi vosita qo'shmaydi.

| Belgi | Qadam |
| --- | --- |
| `ruff` bog'liqliklarda yoki `ruff.toml`, `[tool.ruff]` | `ruff check .`, `ruff format --check .` |
| `pytest` bog'liqliklarda va `tests/` | `pytest` |
| `manage.py` | `python manage.py check` |
| `eslint.config.*` yoki `.eslintrc*` | `eslint .` |
| `tsconfig.json` | `tsc --noEmit` |
| `vitest` devDependencies'da | `vitest run` |
| `scripts.build` | `npm run build` |
| `go.mod` | `test -z "$(gofmt -l .)"`, `go vet ./...`, `go test -race ./...` |
| `.golangci.yml` yoki `.golangci.yaml` | golangci-lint rasmiy action'i (`ci.yml` dagi izohli qadam): parametrlar README'dan, SHA pin 3-bo'lim bo'yicha |

- `package.json` da `lint`, `test` yoki `typecheck` skripti bo'lsa, `npm run <skript>` ishlatiladi: CI va lokal bir xil ishlaydi.
- Python `requirements.txt` bilan bo'lsa (uv'siz), `actions/setup-python` (`cache: pip`) va `pip install -r requirements.txt` ishlatiladi.
- Testlar PostgreSQL talab qilsa, rasmiy service container namunasi qo'llanadi. `DATABASE_URL` workflow `env` ga test qiymati bilan yoziladi: bu vaqtinchalik konteyner, maxfiy emas.
- Go'da `actions/setup-go` `go-version-file` bilan ishlatiladi: Go versiyasi `go.mod` dan olinadi. Kesh parametrlari action README'sidan.
- Testlar tashqi API kalitini talab qilsa, CI'ga kalit qo'shilmaydi: test mock bilan yoziladi (`~/.claude/umumiy/testlar.md`, 5-bo'lim).

## 3. Versiyalar

- Versiya xotiradan yozilmaydi. Har bir action uchun README va `/releases/latest` WebFetch bilan o'qiladi.
- `actions/*` (GitHub'ning o'z action'lari) uchun README'dagi major teg ishlatiladi (`@vN`).
- **Qolgan barcha action'lar** (`astral-sh/setup-uv`, `golangci/golangci-lint-action` va boshqalar) README teg ko'rsatsa ham to'liq 40 belgili commit SHA bilan pinlanadi, yonida `# vX.Y.Z` izohi. Sabab: teg ko'chirilsa yoki action repo'si buzilsa, o'zgaruvchan teg begona kodni CI'da repo huquqlari bilan ishga tushiradi.
- SHA `/releases/latest` dagi teg commit'i: `git ls-remote https://github.com/<owner>/<repo> 'refs/tags/<teg>' 'refs/tags/<teg>^{}'`. Annotated tegda `^{}` qatoridagi hash olinadi.
- Loyihada boshqa workflow bo'lsa (masalan, `/deploy` ning `pages.yml`), versiyalar solishtiriladi va farq foydalanuvchiga aytiladi.
- O'qilgan versiyalar hisobotda manbasi bilan beriladi.

## 4. Trigger, `paths` va kesh

- **Trigger:** `pull_request` va `main` ga `push`. `pull_request_target` ishlatilmaydi: u fork'dan kelgan kodni repo huquqlari bilan bajaradi.
- **Huquqlar:** `permissions: contents: read`. Rasmiy hujjatga ko'ra, bitta huquq yozilsa, qolganlari `none` bo'ladi.
- **Concurrency:** PR'ga yangi push kelganda eski tekshiruv bekor qilinadi, `main` ga push'da emas: `group: ci-${{ github.event_name == 'pull_request' && github.ref || github.sha }}`, `cancel-in-progress: ${{ github.event_name == 'pull_request' }}`. `main` push'lari `github.sha` bo'yicha alohida guruhda, chunki bir guruhda faqat bitta pending run turadi va yangisi uni bekor qiladi (rasmiy concurrency sahifasi). Aks holda ketma-ket merge'larda o'rtadagi commit tekshirilmaydi.
- **`paths` filtri** standart holatda qo'yilmaydi. Rasmiy hujjat ogohlantiradi: workflow `paths` sababli o'tkazib yuborilsa, uning tekshiruvi "Pending" holatida qoladi va shu tekshiruvni talab qiladigan PR merge qilinmaydi. Filtr faqat foydalanuvchi so'rasa qo'yiladi, va u holda o'sha tekshiruv majburiy qilinmaydi.
- **Kesh:**
  - setup-uv: `enable-cache`;
  - setup-node: `cache: npm` va `cache-dependency-path` (u faqat `cache` bilan ishlaydi);
  - setup-python: `cache: pip`.

## 5. Tekshirish

1. Workflow'dagi buyruqlar avval lokal ishga tushiriladi (`~/.claude/umumiy/ish-tartibi.md`, 3-bo'lim): ular yashil bo'lishi kerak.
2. `actionlint` o'rnatilgan bo'lsa: `actionlint .github/workflows/ci.yml`. O'rnatilmagan bo'lsa, `⏭️` deb yoziladi, o'zi yuklab olinmaydi.
3. Birinchi haqiqiy ishga tushish branch push qilingandan keyin GitHub'da ko'rinadi. Push'ni foydalanuvchi qiladi.

## 6. Branch himoyasi: foydalanuvchi o'zi yoqadi

Rasmiy sahifadagi qadamlar (har gal qayta o'qiladi, nomlar o'zgarishi mumkin):

1. Repo → **Settings** → chap menyuda "Code, planning, and automation" ostida **Rules** → **Rulesets**.
2. **New ruleset** → **New branch ruleset**. Ruleset'ga nom bering va uni yoqing. Maqsad sifatida `main` branch'ini tanlang. Maydon nomlari rasmiy sahifadagidek bo'ladi.
3. Qoidalar:
   - **Require a pull request before merging**;
   - **Require status checks to pass before merging**: ro'yxatdan workflow'da bor CI job'lari tanlanadi (`python`, `frontend`, `go`; monorepo'da faqat `ci-ok`). Ular ro'yxatda ko'rinishi uchun workflow kamida bir marta ishlagan bo'lishi kerak.
4. Saqlash.

- Private repo'da bepul tarifda rulesets ishlashini rasmiy sahifadan tekshir. Cheklov bo'lsa, foydalanuvchiga ayt: muqobili — PR orqali ishlash va CI natijasini qo'lda kuzatish.
- Mahalliy himoya baribir ishlaydi: `pre-himoya` hook'i Claude'ga `main` ga yozishni taqiqlaydi.

## 7. Monorepo

Profilda `Tuzilma: monorepo` bo'lsa, qoidalar: `~/.claude/umumiy/monorepo.md`, 6-bo'lim. Andoza: [andozalar/ci-monorepo.yml](andozalar/ci-monorepo.yml).

| Nima | Rasmiy manba |
| --- | --- |
| Job'ni shart bilan o'tkazib yuborish va uning statusi | https://docs.github.com/en/actions/writing-workflows/choosing-when-your-workflow-runs/using-conditions-to-control-job-execution |
| Majburiy tekshiruvlar: "Pending", o'tkazib yuborilgan va bog'liq job'lar | https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/collaborating-on-repositories-with-code-quality-features/troubleshooting-required-status-checks |
| Job `outputs` va `needs` | https://docs.github.com/en/actions/writing-workflows/workflow-syntax-for-github-actions |

- Trigger 4-bo'limdagidek, `paths` siz.
- `changes` job qismlarni "Qismlar" jadvalidagi papkalar va "Bog'liq" ustuni bo'yicha aniqlaydi. Taqqoslash nuqtasi: PR'da `pull_request.base.sha`, push'da `before`. Nuqta yo'q bo'lsa (yangi branch, birinchi push) yoki workflow faylining o'zi o'zgargan bo'lsa, barcha qismlar `true`.
- Event qiymatlari `run:` matniga to'g'ridan-to'g'ri qo'yilmaydi, `env:` orqali beriladi.
- Har qism job'i o'z papkasida, 2-bo'limdagi qadamlar bilan ishlaydi.
- Yig'uvchi `ci-ok` job'i `if: always()` bilan ishlaydi, `needs` dagi natijalarda `failure` yoki `cancelled` bo'lsa yiqiladi. Branch himoyasida (6-bo'lim) faqat `ci-ok` majburiy qilinadi. Yangi qism qo'shilsa, u `ci-ok` ning `needs` ro'yxatiga ham qo'shiladi.

