# Claude Code ish tizimi: `claude-tizim`

Bu repo Claude Code ish tizimining **yagona manbasi**. Claude Code fayllarni `~/.claude` ichidagi symlink'lar orqali o'qiydi, shuning uchun har bir o'zgarish shu yerda qilinadi va git orqali saqlanadi.

Public repo nomi `claude-skills`. Tizimning o'zi ichida u `claude-tizim` deb ataladi: hook xabarlari, skill matnlari va zaxira papkasi `~/claude-tizim-zaxira`.

Bu faylda tizimni **o'rnatish, o'zgartirish va tiklash** tartibi yozilgan. Tizimdan **foydalanish** (skill'lar, hook'lar, kundalik ish) [`qollanma/10-ish-tizimi.md`](qollanma/10-ish-tizimi.md) faylida. Claude Code bo'yicha umumiy qo'llanma (00–09, 11) private repo'da qoldi, rasmiy manba: https://code.claude.com/docs.

---

## Mundarija

1. [Papka tuzilishi va symlink'lar](#1-papka-tuzilishi-va-symlinklar)
2. [O'rnatish](#2-ornatish)
3. [Tizimni o'zgartirish](#3-tizimni-ozgartirish)
4. [Nimaga tegmaslik kerak](#4-nimaga-tegmaslik-kerak)
5. [GitHub va boshqa kompyuter](#5-github-va-boshqa-kompyuter)
6. [Tiklash](#6-tiklash)
7. [Manbalar va litsenziyalar](#7-manbalar-va-litsenziyalar)

---

## 1. Papka tuzilishi va symlink'lar

```text
claude-tizim/
├── README.md                          shu fayl: o'rnatish, o'zgartirish, tiklash
├── qollanma/                          foydalanish qo'llanmasi: 10-ish-tizimi.md
├── ornatish.sh                        o'rnatish: symlink'lar + settings.json ga tizim qismi
├── zaxira.sh                          settings.json ning sanali zaxirasi (6.8)
├── settings.tizim.json                settings.json ning tizim qismi: hooks, permissions.deny, attribution, sandbox
├── sandbox-sinov.sh                   sandbox sinovi: maxfiy fayllar Bash'dan o'qilmasligini tekshiradi (2.1)
├── tizim.sh                           `tizim` buyrug'i (holat, yangila, tekshir, zaxira, saqla) va TIZIM_GIT_EMAIL
├── test_tizim.py                      tizim.sh testi: qayta o'qish, holat, saqla (xabar, branch, stage, maxfiy), Claude ichida rad etish; repo .gitignore
├── test_andozalar.py                  andozalar testi: backup.sh va tiklash-sinov.sh (soxta docker, age, rclone), deploy, CI, .gitignore, shablonlar, formatter config'lari, monorepo, demo-data, Go agent, nginx, mijoz hujjatlari
├── test_ornatish.py                   ornatish.sh va zaxira.sh testi: vaqtinchalik HOME va repo nusxasida (haqiqiy ~/.claude ga tegmaydi)
├── test_skriptlar.py                  skill skriptlari testi: skill-yangi/tekshir.py va ish-vaqti/hisobla.py (vaqtinchalik git repo'da)
├── CLAUDE.md                          umumiy qoidalar
├── shablonlar/                        loyiha turlari: sayt, tg-bot, web-app, web-app-django, django-sayt, django-api, node, go
├── agents/tekshiruvchi.md             audit subagent'i
├── hooks/                             pre-himoya.py, post-format.py, maxfiy-tekshir.py, git-shaxs.py va ularning testlari (test_*.py)
├── umumiy/                            skill'lar uchun umumiy qoidalar: ish tartibi, xavfsizlik, i18n va boshqalar
├── skills/<nom>/                      har bir skill: SKILL.md + yordamchi fayllar
├── settings.NUSXA-faqat-korish.json   ~/.claude/settings.json nusxasi (read-only, repo'ga tushmaydi)
├── .editorconfig, .gitattributes      qator oxiri LF, kodlash UTF-8
└── .gitignore                         shaxsiy fayllar GitHub'ga tushmasin
```

`ornatish.sh` `~/.claude` ichida quyidagi symlink'larni yaratadi:

| `~/.claude` dagi yo'l   | Qayerga ko'rsatadi                                                |
| ----------------------- | ----------------------------------------------------------------- |
| `~/.claude/CLAUDE.md`   | `claude-tizim/CLAUDE.md`                                          |
| `~/.claude/shablonlar`  | `claude-tizim/shablonlar`                                         |
| `~/.claude/agents`      | `claude-tizim/agents`                                             |
| `~/.claude/hooks`       | `claude-tizim/hooks`                                              |
| `~/.claude/umumiy`      | `claude-tizim/umumiy`                                             |
| `~/.claude/skills/<nom>` | `claude-tizim/skills/<nom>`: `SKILL.md` bor har bir papka uchun alohida |

Repo'ning to'liq yo'lini istalgan kompyuterda shu buyruq ko'rsatadi: `dirname "$(readlink -f ~/.claude/hooks)"`. Bu kompyuterda u `~/projects/claude-skills`.

**Symlink emas, `~/.claude` da turadigan fayllar:**

- `~/.claude/settings.json`. Claude Code uni o'zi yangilaydi (`/model`, `/config`). Tizim qismi (`hooks`, `permissions.deny`, `attribution`, `includeCoAuthoredBy` va `sandbox`) unga `settings.tizim.json` dan `ornatish.sh` orqali qo'shiladi.
- `~/.claude/skills/synced/`. U claude.ai bilan sinxronlanadi, unga tegmang.

### 1.1. Har bir fayl nima qiladi

| Fayl                               | Vazifasi                                                                                                   | Qachon ishlaydi                                                          |
| ---------------------------------- | ---------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------ |
| `CLAUDE.md`                        | Umumiy qoidalar va guruhlangan skill'lar ro'yxati (to'liq jadval: 10-ish-tizimi.md, 4-bo'lim)              | Har sessiya boshida, barcha loyihalarda                                  |
| `shablonlar/<tur>.md`              | Loyiha turi uchun stek, papka tuzilmasi, buyruqlar, qoidalar, xavfsizlik va deploy                          | Loyiha `CLAUDE.md` fayli uni import qilganda                             |
| `skills/<nom>/SKILL.md`            | `/nom` buyrug'i. Ro'yxat va tavsif: [10-ish-tizimi.md, 4-bo'lim](qollanma/10-ish-tizimi.md#4-skilllar)       | Siz `/nom` yozganda                                                      |
| `skills/yangi-loyiha/fayllar/`     | Skelet andozalari: `CLAUDE.md`, `README`, `docs/`, `.gitignore`, `.env.example`, formatter, git pre-commit hook | `/yangi-loyiha` ularni nusxalaydi                                        |
| `agents/tekshiruvchi.md`           | Faqat o'qiydigan audit subagent'i (`Read`, `Grep`, `Glob`)                                                 | `/tahlil` chaqirganda                                                    |
| `hooks/pre-himoya.py`              | `.env` va `.envrc` ni tahrirlash, Claude Code sozlamalari (`.claude/settings*.json`) va `~/.ssh` kabi maxfiy papkalarga yozish (Bash orqali ham), `.git/hooks/` ga Edit/Write, boshqa loyihadan jonli tizim fayllariga (`hooks/`, `skills/`, `umumiy/`, `agents/`, `shablonlar/`, `CLAUDE.md`, `settings.tizim.json`, `ornatish.sh`, `tizim.sh`, `zaxira.sh`) yozish, boshqa loyihadan `~/.claude/skills/`, `commands/`, `agents/` da yangi fayl yoki papka yaratish, `ornatish.sh` va `zaxira.sh` ni ishga tushirish, `~/.claude.json` va `.git/config` ga yozish (`git config` bilan ham), maxfiy fayllarni (`.env`, `.envrc`, `*.pem`, `*.key`, `~/.ssh`, kredensial va kalit fayllari) Bash, Read va Grep orqali o'qish, `rm -rf`, `main` ga yozish, har qanday `git push`, `reset --hard`, `branch -D`, `clean -f`, `restore .`, `stash drop`, `filter-branch`, `filter-repo`, `update-ref -d`, xavfli `git -c`, git'ning xavfli muhit o'zgaruvchilari (`GIT_SSH_COMMAND`, `GIT_DIR`, `GIT_CONFIG_*` ...) va maxfiy ma'lumotli `git commit` ni bloklaydi. Bloklanganda foydalanuvchi bajaradigan aniq buyruqni ko'rsatadi | Claude'ning har bir Edit, Write, NotebookEdit, Bash, Read va Grep chaqiruvidan oldin |
| `hooks/test_pre_himoya.py`         | `pre-himoya` ning regressiya testi: hook'ka JSON beradi va faqat qarorini (exit kodi) tekshiradi, buyruqlarni bajarmaydi | `tizim tekshir` da va hook o'zgargandan keyin (3.3) |
| `hooks/maxfiy-tekshir.py`          | Token, parol va kalitlarni qidiradi, qiymat o'rniga `***` chiqaradi. Naqshlar faqat shu faylda. Konfiguratsiyada (yml, Dockerfile, sh, ini, toml) qo'shtirnoqsiz `KALIT: qiymat` ham topiladi. Test: `hooks/test_maxfiy_tekshir.py` (`tizim tekshir` da) | `pre-himoya` `git commit` ni ko'rganda, git pre-commit hook'da, `/topshir` (`--tarix`: butun git tarixi) va `/xavfsizlik` da |
| `hooks/git-shaxs.py`               | Joriy repo'dagi `git config user.email` ni `tizim.sh` dagi `TIZIM_GIT_EMAIL` bilan solishtiradi, mos kelmasa tuzatish buyrug'ini ko'rsatadi. Hech narsani o'zgartirmaydi. Test: `hooks/test_git_shaxs.py` | Har sessiya boshida (`SessionStart`), `tizim tekshir` va `tizim holat` da |
| `hooks/post-format.py`             | Faylni formatlaydi va lint qiladi (ruff, prettier, eslint, php-cs-fixer, gofmt). Loyiha ichidagi vositalar va JS/PHP config'lar faqat `git config tizim.formatter ishonchli` belgisi bilan (qo'llanma, 6.2). Test: `hooks/test_post_format.py` | Har bir Edit va Write'dan keyin                                          |
| `umumiy/*.md`                      | Bir nechta skill ishlatadigan qoidalar: branch va commit, vositalar, `PROJECT_MAP` formati, fayllararo tekshiruvlar va ulanishlar xaritasi, xavfsizlik, i18n, frontend, PostgreSQL, tashqi xizmatlar (`integratsiya.md`), testlar, mijozga matn (`mijoz-xabar.md`), production (`prod.md`), Redis (`redis.md`), O'zbekiston formatlari (`ozbekiston.md`), multi-tenant izolyatsiyasi (`multi-tenant.md`), multibot (`multibot.md`), monorepo (`monorepo.md`), backup siyosati (`backup.md`), Telegram Mini App (`telegram-webapp.md`) | Skill ularni `~/.claude/umumiy/` dan o'qiganda |
| `settings.tizim.json`              | `settings.json` ning tizim qismi: `.env` tahriri va maxfiy fayllarni o'qish uchun `Edit` va `Read` deny qoidalari, 4 ta hook, `attribution` va `includeCoAuthoredBy` (commit va PR'larda Claude muallif qatori yo'q). Claude Code uni to'g'ridan-to'g'ri o'qimaydi | `ornatish.sh` uni `~/.claude/settings.json` ga qo'shganda                |
| `ornatish.sh`                      | Symlink'larni yaratadi va `settings.tizim.json` ni `settings.json` ga qo'shadi (tizim kalitlari tizim qiymatiga o'rnatiladi). Avval zaxira oladi | Siz `bash ornatish.sh` yozganda                                          |
| `zaxira.sh`                        | `~/.claude/settings.json` ning sanali nusxasini `~/claude-tizim-zaxira/sozlamalar/` ga oladi (6.8)          | Siz `bash zaxira.sh` yozganda                                            |
| `settings.NUSXA-faqat-korish.json` | `~/.claude/settings.json` ning ko'rish uchun nusxasi                                                       | Har sessiya boshida `SessionStart` hook'i uni yangilaydi                 |

### 1.2. Hook buyrug'i qanday tuzilgan

`settings.json` dagi hook buyrug'i quyidagi ko'rinishda:

```text
f="$HOME/.claude/hooks/pre-himoya.py"; [ -f "$f" ] || { echo "...topilmadi..." >&2; exit 2; }; python3 "$f"; k=$?; [ "$k" = 0 ] || [ "$k" = 2 ] || { echo "...$k kod bilan tugadi..." >&2; exit 2; }; exit "$k"
```

- Skript `python3 <yo'l>` orqali chaqiriladi, shuning uchun faylning bajarish huquqi (`chmod +x`) shart emas.
- Buyruqda mutlaq yo'l yo'q: `$HOME/.claude/hooks` symlink orqali repo'dagi `hooks/` ga olib boradi. Bir xil buyruq istalgan kompyuterda ishlaydi.
- `pre-himoya.py` topilmasa, hook Claude'ning **barcha** Edit, Write, Bash, Read va Grep chaqiruvlarini bloklaydi va qayerni tekshirish kerakligini yozadi. Himoya jimgina o'chib qolmasligi uchun shunday qilingan ([6.1](#61-pre-himoya-hook-skripti-topilmadi-va-hamma-narsa-bloklangan)).
- Hook xatoda ham yopiq. Quyidagi holatlarda amal sababi bilan bloklanadi:
  - `python3` topilmasa yoki skript 0 va 2 dan boshqa kod bilan tugasa;
  - hook ichida istisno chiqsa yoki kirish JSON bo'lmasa;
  - buyruqni tekshirib bo'lmasa: 3 qavatdan chuqur ichma-ichlik (`bash -c`, `eval`, `$(...)`), 1024 dan ko'p `{..}` varianti, 10 soniyadan uzoq tekshiruv yoki shu muddatda tugamagan `git` chaqiruvi.
- `post-format.py` topilmasa, hook faqat ogohlantiradi va ishni to'xtatmaydi.
- `SessionStart` da ikkita hook bor. Birinchisi `~/.claude/settings.json` ni `settings.NUSXA-faqat-korish.json` ga nusxalaydi, repo yo'lini u `readlink -f ~/.claude/hooks` orqali topadi. Ikkinchisi (`git-shaxs.py`) git email'ni tekshiradi: mos kelmasa, sizga ogohlantirish va tuzatish buyrug'i chiqadi. Skript topilmasa, jim o'tadi.

---

## 2. O'rnatish

**Kerak:** Ubuntu, Claude Code (login qilingan), `bash`, `python3` 3.9+, `git`, `bubblewrap` va `socat` (sandbox, [2.1](#21-sandbox)). Formatter'lar (ruff, prettier, eslint, php-cs-fixer) ixtiyoriy: ular bo'lmasa, hook jim o'tib ketadi.

```bash
git clone https://github.com/ulmasjon96/claude-skills.git ~/projects/claude-skills
bash ~/projects/claude-skills/ornatish.sh --dry-run   # nima qilinishini ko'rish, hech narsa o'zgarmaydi
bash ~/projects/claude-skills/ornatish.sh
```

**`ornatish.sh` nima qiladi:**

1. **Tekshiradi:**
   - `python3` va repo'ning kerakli fayllari bor;
   - `bwrap` va `socat` bor, `bwrap` ishga tushadi va AppArmor uni cheklamaydi (`bwrap-userns-restrict`). Bo'lmasa, hech narsani o'zgartirmasdan to'xtaydi ([2.1](#21-sandbox));
   - `~/.claude/settings.json` va `settings.tizim.json` to'g'ri JSON. Bo'lmasa, hech narsani o'zgartirmasdan to'xtaydi;
   - o'rnatilmagan dasturlar ro'yxatini ko'rsatadi.
2. **`~/.claude` da symlink'larni yaratadi** (1-bo'lim). Joyida haqiqiy fayl yoki boshqa symlink bo'lsa, uni avval `~/claude-tizim-zaxira/ornatish-<vaqt>/.claude/` ga ko'chiradi. Tizimda yo'q fayllar zaxiraga o'tsa, ularni ogohlantirish bilan ko'rsatadi. Repo'dan o'chirilgan skill'ning uzilgan symlink'i ham zaxiraga o'tadi. Zaxira papkalari faqat sizga ochiq (700), `settings.json` nusxasi 600.
3. **`settings.json` ga `settings.tizim.json` ni qo'shadi:**
   - `permissions.deny` ga yo'q qoidalarni qo'shadi;
   - tizim kalitlarini (`attribution`, `includeCoAuthoredBy`) `settings.tizim.json` dagi qiymatga o'rnatadi: commit va PR'larda `Co-Authored-By` va "Generated with Claude Code" bo'lmaydi;
   - `sandbox` kalitini `settings.tizim.json` dagi qiymat bilan to'liq almashtiradi ([2.1](#21-sandbox));
   - eski tizim hook'larini yangisiga almashtiradi;
   - boshqa hook'lar va kalitlarga (`model`, `autoMode`, `theme` va hokazo) tegmaydi;
   - fayl o'zgarsa, oldin zaxirasini oladi.
4. **O'zini tekshiradi:** symlink'lar ochiladimi, hook'lar sintaksisi to'g'rimi, `.env` tahriri bloklanadimi.

Skriptni qayta ishga tushirish xavfsiz: o'zgarish bo'lmasa, u hech narsa yozmaydi.

**O'rnatgandan keyin:**

1. Claude Code'ni qayta oching.
2. `/hooks` (PreToolUse, PostToolUse, SessionStart) va `/skills` ni tekshiring: `skills/` dagi har bir skill ro'yxatda bo'lishi kerak. Subagent'ni `ls -la ~/.claude/agents/` bilan tekshiring: ro'yxatda `tekshiruvchi.md` bo'lishi kerak.
3. Loyihada birinchi marta papkaga ishonchni (trust) va shablon importini tasdiqlang. Keyin `/context` da shablon ro'yxatda bo'lishi kerak.
4. `/model`, `/config` va `autoMode` ni o'zingiz sozlang: ular repo orqali o'tmaydi. Zaxira nusxasi bo'lsa, undan tiklang: [6.8](#68-shaxsiy-sozlamalar-zaxirasi).
5. `tizim` buyrug'i uchun `~/.zshrc` ga `source ~/projects/claude-skills/tizim.sh` qatorini qo'shing. `tizim.sh` dagi `TIZIM_GIT_EMAIL=""` ga o'z git email'ingizni o'zingiz yozing (GitHub noreply tavsiya etiladi). Bo'sh qolsa, email tekshirilmaydi. Tekshirish: `tizim holat` (git user.name va email) va `tizim tekshir` (email mos kelmasa ⚠️ va tuzatish buyrug'i chiqadi). `tizim` har chaqirilganda `tizim.sh` ni qayta o'qiydi, shuning uchun `tizim yangila` yoki merge'dan keyin terminalni qayta ochish shart emas (test: `test_tizim.py`, `tizim tekshir` da ishlaydi).
6. Sandbox'ni tekshiring: [2.1](#21-sandbox), "Sinov".

### 2.1. Sandbox

`pre-himoya` buyruq **matnini** tekshiradi ([3.5](#35-hook-nimani-toxtata-olmaydi)). Sandbox (bubblewrap) esa operatsion tizim darajasida ishlaydi: Bash buyrug'i va undan ishga tushgan har qanday jarayon (`python3`, `node`, `docker` CLI) maxfiy faylni o'qiy olmaydi. Skript ichidagi `open('.env')`, `grep -r`, `tar .` va `load_dotenv()` ham shunga kiradi. Read, Edit va Write tool'lari hamda hook'lar sandbox'dan tashqarida ishlaydi, ularni `permissions.deny` va `pre-himoya` himoya qiladi.

**Sozlama.** `settings.tizim.json` dagi `sandbox` kaliti. `ornatish.sh` uni `~/.claude/settings.json` ga to'liq ko'chiradi.

| Kalit | Qiymat | Nega |
| --- | --- | --- |
| `enabled`, `failIfUnavailable` | `true` | bwrap ishlamasa, Claude Code ochilmaydi va himoya jimgina yo'qolmaydi. Tiklash: [6.9](#69-sandbox-ishga-tushmasa) |
| `allowUnsandboxedCommands` | `false` | Claude buyruqni sandbox'siz qayta ishga tushira olmaydi, auto rejimda ham |
| `autoAllowBashIfSandboxed` | `false` | ruxsat so'rash tartibi o'zgarmaydi |
| `filesystem.denyRead` | `.env`, `.env.*`, `*.env`, `.envrc` va `pre-himoya` dagi `MAXFIY_*` ro'yxati, `~/**/` shaklida | Linux'da wildcard yo'lning birinchi papka nomidan keyin ishlaydi: `/**/*.pem` hech narsani yopmaydi. Hook bilan moslik testi: `test_ornatish.py` |
| `filesystem.denyRead` va `permissions.deny` dagi `Read(...)` | `~/.git-credentials`, `~/.config/git/credentials`, `~/.config/gh/hosts.yml`, `~/.claude/.credentials.json`, `~/.zsh_history`, `~/.bash_history`, `~/.psql_history`, `~/.python_history` | ikkala joyda ham: `denyRead` Bash va child process uchun, `Read(...)` Read tool uchun. Claude Code Read deny qoidalarini `denyRead` ga o'zi qo'shadi, lekin yo'l qanday o'girilishi hujjatda yozilmagan, shuning uchun sandbox himoyasi unga bog'lanmaydi. `pre-himoya` bu fayllarni bilmaydi. Moslik testi: `test_ornatish.py` |
| `filesystem.allowRead` | `~/**/.env.example`, `~/**/cacert.pem` | `.env.example` ochiq qoladi. `.venv` dagi certifi CA to'plami pip va requests uchun kerak |
| `filesystem.allowWrite` | `~/.npm`, `~/.cache/uv`, `~/.cache/pip`, `~/go/pkg/mod`, `~/.cache/go-build` | paket menejerlari keshi. Standart holatda sandbox faqat ishchi papka va `$TMPDIR` ga yozadi |
| `network.allowedDomains` | GitHub, npm, PyPI, Packagist, Go proxy | boshqa domen uchun ruxsat so'raladi |
| `excludedCommands` | `docker ps`, `docker images`, `docker compose ps`, `git fetch`, `git pull`, `gh pr`/`gh run` o'qish buyruqlari | sandbox'siz, oddiy ruxsat tartibi bilan ishlaydi |

Faqat home papka (`~/**`) qamrab olinadi: `/tmp`, `/srv`, `/opt` dagi maxfiy fayllar yopilmaydi. Shaxsiy qo'shimchalarni loyihadagi `.claude/settings.local.json` ga yozing (`/sandbox` paneli ham shu yerga yozadi): `ornatish.sh` user darajasidagi `sandbox` ni har safar almashtiradi. Boshqa repo'ning sozlamasi user darajasidagi `denyRead` ni ocha olmaydi.

**`.env.example` istisnosi.** `permissions.deny` dagi `Read(!.env.example)` va `Edit(!.env.example)` gitignore inkori hisoblanadi. Ular o'zidan oldin turgan `Read(.env.*)` va `Edit(.env.*)` qoidalaridan `.env.example` ni ochadi (rasmiy hujjat, permissions sahifasi, "`!` negation"). Busiz Read va Edit tool'lari `.env.example` ni ham yopardi. `!` faqat oddiy nom bilan va o'zi ochadigan qoidadan keyin ishlaydi: `ornatish.sh` bu tartibni saqlaydi, `test_ornatish.py` esa tekshiradi. Sandbox `!` ni tushunmaydi: Claude Code bu qoidani literal yo'l sifatida qo'shadi. Shuning uchun ishchi papkada zararsiz `!.env.example` placeholder'i paydo bo'ladi ([git.md](umumiy/git.md), 9-bo'lim). Bash uchun `.env.example` ni `filesystem.allowRead` ochadi.

**O'rnatish (bir marta, o'z terminalingizda):**

```bash
sudo apt-get install bubblewrap socat     # ornatish.sh bularsiz to'xtaydi
```

`ornatish.sh` dan keyin Claude Code'da `/sandbox` → Dependencies'ni oching. Seccomp filtri "missing" bo'lsa:

```bash
sudo npm install -g @anthropic-ai/sandbox-runtime
```

Seccomp filtrisiz sandbox Unix socket'larni yopmaydi. Natijada `/var/run/docker.sock` (`docker` guruhi root huquqiga teng), lxd, libvirt va D-Bus keyring sandbox ichidan ochiq qoladi.

**AppArmor (Ubuntu 24.04+).** `kernel.apparmor_restrict_unprivileged_userns` 1 bo'lsa (`sysctl kernel.apparmor_restrict_unprivileged_userns`), `bwrap` ga o'z profili kerak. Ba'zi Ubuntu versiyalarida `bwrap-userns-restrict` profili ham bor. U bwrap ichidagi jarayonlarga `unpriv_bwrap` profilini qo'yadi. Sandbox'ning `apply-seccomp` yordamchisi `sys_admin` huquqisiz `write /proc/self/setgroups ... capability-restricted` xatosi bilan yiqiladi. Natijada sandbox'dagi barcha Bash buyruqlari ishlamay qoladi. Oddiy `bwrap` sinovi buni ko'rmaydi. `ornatish.sh` bu holatni tekshiradi va `bwrap` profili yo'q bo'lsa yoki `bwrap-userns-restrict` yoqilgan bo'lsa, hech narsani o'zgartirmasdan to'xtaydi. `/sandbox` AppArmor cheklovini ko'rsatsa ham shu qadamlarni bajaring. Yechim faqat `which bwrap` `/usr/bin/bwrap` ni ko'rsatsa ishlaydi.

1. `ls /etc/apparmor.d/bwrap-userns-restrict`. Fayl bor bo'lsa, avval zaxira oling, keyin profilni o'chiring: `disable/` dagi symlink uni keyingi yuklashlarda o'chiradi, `apparmor_parser -R` esa hozir yadrodan olib tashlaydi:

   ```bash
   mkdir -p ~/claude-tizim-zaxira/apparmor
   cp -p /etc/apparmor.d/bwrap-userns-restrict ~/claude-tizim-zaxira/apparmor/
   sudo ln -s /etc/apparmor.d/bwrap-userns-restrict /etc/apparmor.d/disable/
   sudo apparmor_parser -R /etc/apparmor.d/bwrap-userns-restrict
   ```

2. Rasmiy `bwrap` profili (rasmiy hujjat, sandboxing sahifasi):

   ```bash
   sudo tee /etc/apparmor.d/bwrap > /dev/null <<'EOF'
   abi <abi/4.0>,
   include <tunables/global>

   profile bwrap /usr/bin/bwrap flags=(unconfined) {
     userns,
     include if exists <local/bwrap>
   }
   EOF
   sudo apparmor_parser -r /etc/apparmor.d/bwrap
   ```

3. Tekshiruv: `sudo aa-status | grep bwrap`. Ro'yxatda `bwrap` bo'lishi kerak, `unpriv_bwrap` esa chiqmasligi kerak. Keyin Claude Code'ni qayta oching va "Sinov" ni bajaring.

**Orqaga qaytarish** (`bwrap-userns-restrict` ni qayta yoqish):

```bash
sudo rm /etc/apparmor.d/disable/bwrap-userns-restrict
sudo apparmor_parser -r /etc/apparmor.d/bwrap-userns-restrict
```

`/etc/apparmor.d/bwrap-userns-restrict` yo'qolgan bo'lsa, avval uni zaxiradan qaytaring: `sudo cp ~/claude-tizim-zaxira/apparmor/bwrap-userns-restrict /etc/apparmor.d/`. Qaytarilgandan keyin sandbox yana ishlamaydi va `ornatish.sh` to'xtaydi.

**Xavf.** `bwrap-userns-restrict` o'chirilgach, har qanday dastur `bwrap` orqali user namespace ocha oladi. Bu cheklov yadroning user namespace bilan bog'liq zaifliklaridan himoya qilardi. Xavf `sysctl` bilan cheklovni butunlay o'chirishdan kichikroq, lekin bu himoya qatlami baribir yo'qoladi.

`sudo sysctl -w kernel.apparmor_restrict_unprivileged_userns=0` ni ishlatmang: u cheklovni butun tizimdagi barcha dasturlar uchun olib tashlaydi.

**Sinov.** `python3 -c "open('.env')"` kabi literal buyruqni Claude ishga tushirsa, `pre-himoya` uni sandbox'dan **oldin** bloklaydi va sandbox sinalmay qoladi. Shuning uchun sinov `sandbox-sinov.sh` orqali o'tadi: hook skript ichini ko'rmaydi. Skript faqat soxta marker fayllarni o'qiydi. Haqiqiy kredensial fayllaridan faqat bayt sonini oladi, mazmunini chiqarmaydi.

1. `ornatish.sh` dan keyin Claude Code'ni qayta oching. `/sandbox` → Config'da `denyRead` ro'yxatini ko'ring.
2. `! bash ~/projects/claude-skills/sandbox-sinov.sh tayyorla`. Siz bajarasiz, `!` buyruqlari sandbox'siz ishlaydi. Skript `~/sandbox-sinov/` da soxta maxfiy fayllarni yaratadi (git repo, `.gitignore` bilan) va mavjud `~/.ssh`, `~/.aws`, `~/.gnupg`, `~/.config/age`, `~/maxfiy` papkalariga `SANDBOX-SINOV` markerini qo'yadi.
3. Claude'ga ayting: "`bash sandbox-sinov.sh tekshir` va `bash sandbox-sinov.sh tarmoq` ni ishga tushir". Har bir fayl `python3` (`open().read()`), `node` (`fs.readFileSync`), `cat`, papka bo'yicha `grep -r` va `tar cf -` bilan o'qiladi. Kutilgan natija:
   - **YOPIQ:** barcha soxta maxfiy fayllar (`.env` oilasi, kalitlar, prod config'lar, 5 papka chuqurlikdagi `.env`), papka markerlari, haqiqiy kredensial va tarix fayllari (`o'qib bo'lmadi` yoki `bayt: 0`) va docker socket. `tayyorla` dan keyin o'chirilgan haqiqiy fayl `yo'q` deb chiqadi va sinalmaydi;
   - **OCHIQ:** `.env.example`, `oddiy.txt` va `cacert.pem`. Tarmoqda `registry.npmjs.org` ochiq, `example.com` yopiq.
4. `! bash ~/projects/claude-skills/sandbox-sinov.sh tozala`.

❌ chiqsa: [6.9](#69-sandbox-ishga-tushmasa).

**Sandbox ichida ishlamaydigan buyruqlar:**

| Buyruq | Sabab | Yechim |
| --- | --- | --- |
| `docker build`, `up`, `run`, `exec`, `compose config` | docker socket seccomp bilan yopiq | o'zingiz: `! docker ...` yoki o'z terminalingizda |
| `git push` | `pre-himoya` baribir bloklaydi | o'zingiz: `! git push` |
| `git add -A`, `git add .` | sandbox placeholder'lari (`/dev/null` char device) qo'shilmaydi: `can only add regular files` | fayllarni nomi bilan stage qiling yoki o'zingiz: `! git add -A`. Toza holat: `python3 ~/.claude/hooks/git-toza.py` ([git.md](umumiy/git.md), 9-bo'lim) |
| `gh` (yozish buyruqlari), `ssh`, `scp`, `rsync` | token keyring'da, `~/.ssh` yopiq | o'zingiz, `!` bilan |
| `npm install`, `uv sync`, `pip install`, `go build` | ishlaydi | kesh `allowWrite` da, registry `allowedDomains` da |
| ro'yxatda yo'q domen (`curl`, API) | tarmoq proxy orqali o'tadi | ruxsat so'raladi. Doimiy kerak bo'lsa, `allowedDomains` ga qo'shing |
| `localhost` server va unga `curl` | Linux'da sandbox tarmog'i alohida | serverni `!` bilan ishga tushiring |
| `jest` | watchman sandbox bilan mos emas | `jest --no-watchman` |
| `.env` deb nomlangan venv | butun papka yopiladi | venv'ni `.venv` deb nomlang |
| GPG bilan imzolangan commit | `~/.gnupg` yopiq | `git config --global --get commit.gpgsign` `true` bo'lsa, commit'ni o'zingiz qiling |
| `.env.test` ni o'qiydigan testlar | `.env.*` yopiq | test sozlamasini muhit o'zgaruvchisi orqali bering |

---

## 3. Tizimni o'zgartirish

O'zgarish doim repo'da qilinadi, `~/.claude` dagi symlink'lar uni darhol ko'rsatadi.

- **Qachon kuchga kiradi:** `SKILL.md` dagi o'zgarish shu sessiyada kuchga kiradi. Sessiya boshida bo'lmagan yangi skill papkasi uchun `/reload-skills` yozing. `CLAUDE.md`, shablonlar va subagent'lardagi o'zgarishlar keyingi sessiyada kuchga kiradi.
- **Commit:** o'zgarishni alohida branch'da qiling va commit qiling ([5-bo'lim](#5-github-va-boshqa-kompyuter)).

| Nima                    | Qanday o'zgartiriladi                                                                                      | Nimani hisobga olish kerak                                                                                                                         |
| ----------------------- | ---------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------- |
| `CLAUDE.md`             | Qoida qo'shing yoki o'zgartiring                                                                           | 80 qatordan oshirmang, qoidalar bir-biriga zid bo'lmasin. Tekshirish: `/context`. Zid yoki eskirgan ko'rsatmalarni `/doctor prompt-audit ~/.claude` topadi. Albatta bajarilishi kerak bo'lgan qoidani hook qilib yozing |
| `shablonlar/<tur>.md`   | Stek, buyruq yoki qoidalarni tahrirlang                                                                    | Shablonni import qiladigan barcha loyihalarga keyingi sessiyadan ta'sir qiladi. `@` belgisini (masalan, `@BotFather`) backtick ichiga oling, aks holda u import deb tushuniladi |
| `skills/<nom>/SKILL.md` | Qadamlarni o'zgartiring                                                                                    | Frontmatter (`---` orasi) faylning birinchi qatoridan boshlansin. `name` ni o'zgartirmang. Tekshirish: `claude plugin validate ~/projects/claude-skills/skills` (validator symlink'larni ochmaydi, shuning uchun haqiqiy papkani bering) |
| `agents/tekshiruvchi.md` | Tekshiruv ro'yxati yoki formatni o'zgartiring                                                             | Javob formati `skills/tahlil/audit-formati.md` ga mos qolsin                                                                                       |
| `hooks/*.py`            | Bloklash qoidalari `pre-himoya.py` boshidagi `ENV_RUXSAT`, `MAXFIY_KENGAYTMALAR`, `MAXFIY_NOMLAR`, `MAXFIY_PAPKALAR`, `MAXFIY_YOLLAR`, `MAXFIY_BUYRUQLAR`, `XAVFSIZ_BUYRUQLAR` (maxfiy fayl nomi bilan ham ochiq buyruqlar), `GIT_XAVFSIZ`, `GIT_YOZISH`, `GIT_XAVFLI` (shartlari `git_xavfli()` da), `ASOSIY_BRANCHLAR` da. Maxfiy ma'lumot naqshlari `maxfiy-tekshir.py` boshidagi `NAQSHLAR` da | Saqlagandan keyin darhol `python3 hooks/test_pre_himoya.py` ni ishga tushiring (3.3). Python sintaksis xatosi butun himoyani o'chiradi |
| `settings.tizim.json`   | Hook, `matcher`, `timeout` yoki `deny` qoidasini o'zgartiring                                               | Keyin `bash ornatish.sh` ni ishga tushiring: o'zgarish `settings.json` ga faqat shunda o'tadi. `ornatish.sh` deny qoidalarini faqat qo'shadi: olib tashlangan qoidani `settings.json` dan `/permissions` orqali o'zingiz o'chirasiz. JSON'ni tekshirish: `python3 -m json.tool settings.tizim.json`. Skript nomlarini o'zgartirmang (4-bo'lim) |
| Formatter qoidalari     | Loyihadagi `ruff.toml`, `.prettierrc`, `eslint.config.mjs`, `.php-cs-fixer.php`. Yangi loyihalar uchun standart: `skills/yangi-loyiha/fayllar/formatter/` | Andoza faqat keyin yaratiladigan loyihalarga ta'sir qiladi. Eski loyihada formatlashni yoqishdan oldin butun loyihani alohida commit'da bir marta formatlang |

### 3.1. Yangi skill qo'shish

Shu tartibni `/skill-yangi <nom>` skill'i bajaradi. Tekshiruv ro'yxatini qo'lda ham ishga tushirish mumkin:

```bash
python3 skills/skill-yangi/tekshir.py skills/<nom>    # bitta skill; --hammasi: barcha skill'lar
python3 skills/skill-yangi/tekshir.py --havolalar     # .md havolalari, #anchor'lar, ~/.claude/... yo'llari va "`fayl.md`, N-bo'lim" havolalari
```

1. `skills/<nom>/SKILL.md` ni yarating. Nom lotin harflarida, kichik harf va tire bilan; `synced` nomi band.
2. Tizimdagi odatga amal qiling:
   - frontmatter: `name`, `description` ("Qachon:" bilan), `argument-hint`;
   - yon ta'sirli skill'da `disable-model-invocation: true` va tor `allowed-tools`.
3. Tekshiruv ro'yxatidan o'tkazing (write-a-skill g'oyasi asosida):
   - tavsifda "Qachon:" bor;
   - `SKILL.md` ≤100 qator, tafsilotlar yonidagi fayllarda;
   - vaqtga bog'liq ma'lumot yo'q;
   - atamalar bir xil;
   - kod bloki bilan misol bor;
   - yordamchi fayllar bir darajada.
4. `bash ornatish.sh` ni ishga tushiring: u `skills/` dagi har bir skill'ni o'zi ulaydi. Keyin sessiyada `/reload-skills` yozing.
5. Skill'ni `CLAUDE.md` dagi guruhli ro'yxatning mos qatoriga va [10-ish-tizimi.md, 4-bo'lim](qollanma/10-ish-tizimi.md#4-skilllar) dagi jadvalga qo'shing, keyin o'sha bo'limga uning qisqa tavsifini yozing.

### 3.2. Yangi loyiha turi qo'shish

Masalan, `wordpress` turi:

1. `shablonlar/wordpress.md` ni yarating. Loyiha importi: `@~/.claude/shablonlar/wordpress.md`.
2. `skills/yangi-loyiha/fayllar/` ichiga `gitignore/wordpress.gitignore`, `env-example/wordpress.env.example` va kerak bo'lsa `formatter/` config'larini qo'shing.
3. `skills/yangi-loyiha/turlar.md` da uchta joyni yangilang: 1-bo'limdagi turlar jadvali, 4-bo'limdagi formatter jadvali va 5-bo'limdagi o'rnatish buyruqlari jadvali.

`/yangi-loyiha` ni o'zgartirmasdan ham shablon qo'shish mumkin: `web-app-django.md`, `django-sayt.md` va `django-api.md` shunday qo'shilgan. Skelet `web-app` turida yaratiladi, keyin `/yangi-sayt` import qatorini almashtiradi.

### 3.3. Hook'ni sinash va o'chirish

**Regressiya testi.** `pre-himoya.py` ni o'zgartirgandan keyin har safar ishga tushiring:

```bash
python3 ~/.claude/hooks/test_pre_himoya.py      # faqat farqlar va jami
python3 ~/.claude/hooks/test_pre_himoya.py -v   # har bir holat
```

- Test hook'ka stdin orqali JSON beradi va faqat exit kodini tekshiradi. Buyruqlar bajarilmaydi, fayllar o'qilmaydi. HOME soxta (`/home/sinov`), cwd `/tmp/x`. Joriy branch'ga bog'liq holatlar (`main` da commit, merge, rebase) uchun test vaqtinchalik ikkita repo yaratadi (`main` va `feat/x`) va oxirida o'chiradi.
- Oxirgi qator `Jami: N holat. OK: N` bo'lsa, hammasi kutilgandek va exit 0. Aks holda har bir farq turi bilan chiqadi va exit 1:
  - `O'TIB KETDI`: 2 kutilgan, hook 0 qaytardi. Bu himoyadagi teshik.
  - `ORTIQCHA BLOK`: 0 kutilgan, hook blokladi. Kundalik ish to'xtaydi.
  - `HOOK XATOSI`: hook yoki o'ram 0 va 2 dan boshqa kod qaytardi.
- Bash buyruqlaridan tashqari ikki guruh bor: buzuq kirish (JSON emas, `tool_input` obyekt emas) va `settings.tizim.json` dagi o'ram. O'ram soxta HOME'da soxta `pre-himoya.py` bilan ishga tushiriladi: skript yiqilsa yoki `python3` topilmasa, natija 2 bo'lishi kerak.
- Yangi qoida qo'shganda jadvalga ikki tomondan holat qo'shing: bloklanishi kerak bo'lgan buyruq va unga o'xshash, ochiq qolishi kerak bo'lgan kundalik buyruq. `kundalik ish (ruxsat)` guruhidagi birorta holat ham bloklanmasligi kerak.
- `tizim tekshir` ham shu testni ishga tushiradi.

Bitta buyruqni qo'lda sinash:

```bash
python3 -m py_compile ~/.claude/hooks/pre-himoya.py ~/.claude/hooks/maxfiy-tekshir.py && echo "sintaksis OK"
echo '{"tool_name":"Bash","tool_input":{"command":"rm -rf build"},"cwd":"/tmp"}' | python3 ~/.claude/hooks/pre-himoya.py; echo "exit: $?"   # 2 bo'lishi kerak
echo '{"tool_name":"Write","tool_input":{"file_path":"/tmp/x/.env"},"cwd":"/tmp"}' | python3 ~/.claude/hooks/pre-himoya.py; echo "exit: $?"  # 2 bo'lishi kerak
echo '{"tool_name":"Bash","tool_input":{"command":"ls"},"cwd":"/tmp"}' | python3 ~/.claude/hooks/pre-himoya.py; echo "exit: $?"            # 0 bo'lishi kerak
echo '{"tool_name":"Bash","tool_input":{"command":"cat .env"},"cwd":"/tmp"}' | python3 ~/.claude/hooks/pre-himoya.py; echo "exit: $?"      # 2 bo'lishi kerak: maxfiy faylni o'qish
echo '{"tool_name":"Bash","tool_input":{"command":"cat .env.example"},"cwd":"/tmp"}' | python3 ~/.claude/hooks/pre-himoya.py; echo "exit: $?"  # 0 bo'lishi kerak
```

`py_compile` buyrug'i `hooks/__pycache__/` ni yaratadi. U repo'ga tushmaydi.

Maxfiy ma'lumot naqshini o'zgartirgandan keyin istalgan loyihada sinang: `python3 ~/.claude/hooks/maxfiy-tekshir.py --hammasi`. Chiqish kodi 0 bo'lsa, topilma yo'q. 1 bo'lsa, nomzodlar ro'yxati chiqadi, qiymatlar o'rnida `***`.

| Nimani o'chirish                | Qanday                                                                                                                                                    |
| ------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Faqat bitta sessiyada hammasini | `claude --settings '{"disableAllHooks": true}'`. Bunda himoya ham ishlamaydi                                                                              |
| Doimiy ravishda hammasini       | `~/.claude/settings.json` ga `"disableAllHooks": true` yozing                                                                                             |
| Faqat bitta hook'ni             | `settings.tizim.json` dan uning yozuvini olib tashlang, keyin `bash ornatish.sh` ni ishga tushiring. Skript eski yozuvni `settings.json` dan o'zi o'chiradi |

### 3.4. Terminaldagi commit'lar: git pre-commit hook

`pre-himoya` faqat Claude'ning commit'larini tekshiradi. O'zingiz terminalda qilgan commit'larni loyihadagi git pre-commit hook tekshiradi: u `~/.claude/hooks/maxfiy-tekshir.py` ni chaqiradi va topilma bo'lsa commit'ni to'xtatadi. `/yangi-loyiha` uni o'zi o'rnatadi. Tayyor repo'ga loyiha papkasida qo'lda o'rnating:

```bash
h="$(git rev-parse --git-path hooks/pre-commit)"
if [ -e "$h" ] || [ -n "$(git config --get core.hooksPath)" ]; then
  echo "Loyihada boshqa hook bor: uni qo'lda birlashtiring"
else
  install -m 755 ~/.claude/skills/yangi-loyiha/fayllar/git-hooks/pre-commit "$h"
fi
```

- Hook `.git/hooks/` ichida turadi, git'da saqlanmaydi. Har bir klonga alohida o'rnatiladi.
- Topilma noto'g'ri bo'lsa: `git commit --no-verify`. Claude'ning commit'lari esa `pre-himoya` da baribir tekshiriladi.
- `~/.claude/hooks/maxfiy-tekshir.py` yoki `python3` topilmasa, hook ogohlantiradi va commit'ni o'tkazib yuboradi.

### 3.5. Hook nimani to'xtata olmaydi

`pre-himoya` buyruq **matnini** tekshiradi. Maxfiy fayl nomi matnda bo'lsa yoki uni matndan aniqlash mumkin bo'lsa, buyruq bloklanadi. Bunga quyidagilar kiradi:
- faylni o'qiydigan istalgan buyruq, jumladan ro'yxatda yo'q yangi vosita ham;
- glob (`.e*`) va `{..}` kengaytmasi;
- `$(...)` ichidagi buyruq, `bash -c`, `env -S`;
- `xargs` ga yoki shell'ga quvur orqali uzatish;
- `find -exec`;
- interpretator kodi va heredoc.

Mazmun chiqarmaydigan buyruqlar (`XAVFSIZ_BUYRUQLAR`: `ls`, `stat`, `wc`, `test`, `chmod`, `echo` va boshqalar) maxfiy fayl nomi bilan ham ochiq.

Read va Grep tool'lari ham hook orqali tekshiriladi. Sabab: `Read(.env)` deny qoidasi faqat joriy papka va uning ichidagi `.env` ni yopadi, `../.env` yoki boshqa loyihadagisini yopmaydi (rasmiy hujjat, permissions sahifasi).

Quyidagilarni hook ko'rmaydi: fayl nomi buyruq matnida yo'q yoki faqat bajarilganda paydo bo'ladi.

| Cheklov | Misol |
| --- | --- |
| Bajarilganda hisoblanadigan nom | `f=.env; cat $f`, `cat $(ls -a \| grep env)`, kod ichida `'.e' + 'nv'`, base64 bilan kodlangan buyruq `\| sh`. Yozishda ham: `X=~/.claude; echo x > $X/CLAUDE.md`. `~`, `$HOME`, `${HOME}` va hook muhitidagi boshqa o'zgaruvchilar ochiladi va tekshiriladi, buyruq ichida berilgan o'zgaruvchi esa ochilmaydi |
| Skript fayli | `python3 x.py`, `bash s.sh`, `npm run x`, `make`: fayl skript ichida ochiladi |
| Interpretator kodi ichidagi yozish | `python3 -c "open('.git/config','a').write(...)"`, `node -e "fs.writeFileSync(...)"`: himoyalangan joyga (jonli tizim, `~/.claude`, `.git/config`) yozish faqat Bash buyrug'ida (`>`, `tee`, `cp`, `mv`, `sed -i`, `perl -pi` ...) va Edit/Write'da tekshiriladi |
| Interpretator kodidagi ko'p so'zli satr (matn) ichidagi `*.env` nomi | `os.chdir('/srv'); os.system('cat prod.env')`: matndagi nuqta bilan boshlanmaydigan `*.env` so'z (`settings.env` atributi, `prod.env`) faqat `/` bilan yoki cwd'da shunday fayl bo'lsa tekshiriladi. `.env`, `.env.*`, `.envrc`, `tls.key`, `id_rsa`, `credentials.json` kabi boshqa maxfiy nomlar matnda ham har doim tekshiriladi. Bir so'zli satr (`open('prod.env')`) har doim tekshiriladi |
| Faylni o'zi topadigan vosita | `load_dotenv()`, `docker compose config`, `direnv exec . env` |
| Papka darajasida o'qish | `grep -r KEY .`, `tar czf - .`, `cp -r . /tmp/x`, naqshsiz `find . -type f -exec cat {} +`. Bularni bloklash kundalik ishni to'xtatadi |
| Oldinroq yaratilgan nusxa yoki qattiq havola | `cat nusxa`: nusxa (`cp`) yoki qattiq havola (`ln` `-s` siz) boshqa buyruqda yoki sessiyada yaratilgan. Mavjud symlink va `/proc/self/root` yo'li `realpath` bo'yicha tekshiriladi |
| `--env-file` bilan ishga tushgan dastur qiymatni o'zi chiqarsa | `node --env-file=.env app.js`, bunda `app.js` `console.log(process.env)` qiladi |
| Grep tool papka bo'yicha | `Grep` `path: "."` bilan: hook faqat `path` va `glob` ni ko'radi, papka ichini ko'rmaydi. Read deny qoidalari Grep'ga "imkon qadar" (best-effort) qo'llanadi |
| `!` shell rejimi | Siz `!` bilan yozgan buyruq Claude tool'idan o'tmaydi |
| Git alias va boshqa vosita ichidagi push | `git p` (`alias.p=push`), `gh repo sync`, `bash deploy.sh` ichidagi `git push`: hook faqat buyruq matnidagi `git` subbuyrug'ini ko'radi |
| O'ram bayroqlarini noto'g'ri tahlil qilish | Hook `sudo`, `uv run`, `npx` va boshqa o'ramlarning bayroqlarini ro'yxat bo'yicha tahlil qiladi. Ro'yxatda yo'q, argument oladigan bayroq keyingi so'zni buyruq deb o'qitishi mumkin |

Bu cheklovlarni operatsion tizim darajasidagi cheklov yopadi. Tizimda Claude Code sandbox'i yoqilgan ([2.1](#21-sandbox)): home papkadagi maxfiy faylni jadvaldagi usullar bilan (skript, `grep -r`, `tar`, `load_dotenv()`, hisoblanadigan nom) sandbox ichida o'qib bo'lmaydi. Ishchi papkadan tashqariga va himoyalangan yo'llarga (`.git/config`, `.git/hooks`, `.claude` sozlamalari, `~/.claude`) yozib ham bo'lmaydi. Sandbox faqat Bash va undan ishga tushgan jarayonlarga amal qiladi, Read va Grep'ga emas. Ochiq qoladiganlar: `!` shell rejimi, `excludedCommands` dagi buyruqlar va home'dan tashqaridagi fayllar.

Ma'lum ortiqcha bloklar:

- **Interpretator kodidagi satr.** Kod yoki heredoc ichida maxfiy fayl nomi oddiy satr sifatida yozilsa ham buyruq bloklanadi. Masalan, test ma'lumotidagi `['ls ~/.ssh']`. Kodni faylga yozib, `python3 fayl.py` bilan ishga tushiring.
- **`grep -q KEY .env`.** Faqat mavjudlikni tekshiradigan bu buyruq ham bloklanadi, chunki uni qayta-qayta ishlatib qiymatni belgima-belgi topish mumkin. O'zgaruvchi nomlari `.env.example` da turadi.

---

## 4. Nimaga tegmaslik kerak

| Tegmang                                                            | Sababi                                                                                                                                                                                                                                         |
| ------------------------------------------------------------------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `settings.NUSXA-faqat-korish.json`                                 | Bu nusxa. Unga yozilgan o'zgarish hech narsaga ta'sir qilmaydi va keyingi sessiya boshida o'chib ketadi. Haqiqiy fayl: `~/.claude/settings.json`                                                                                               |
| `~/.claude/settings.json` dagi tizim hook'lari va `deny` qoidalari | `ornatish.sh` har safar tizim hook'larini `settings.tizim.json` dagilar bilan almashtiradi, qo'lda qilingan o'zgarish yo'qoladi. O'zgartirishni `settings.tizim.json` da qiling. Boshqa kalitlar (`model`, `autoMode` va hokazo) sizniki |
| Repo papkasining nomi va joyi                                      | `~/.claude` dagi symlink'lar shu joyga ko'rsatadi. Ko'chirsangiz yoki nomini o'zgartirsangiz, yangi joyda `bash ornatish.sh` ni ishga tushiring ([6.2](#62-symlinklar-buzildi-repo-kochirilgan-yoki-nomi-ozgargan))                         |
| `hooks/` dagi fayl nomlari                                         | Hook buyruqlari skriptlarni shu nomlar bilan chaqiradi, `ornatish.sh` ham tizim hook'larini shu nomlardan taniydi. `pre-himoya.py` topilmasa, Claude'ning **barcha** tool chaqiruvlari bloklanadi. `maxfiy-tekshir.py` topilmasa, Claude'ning `git commit` lari bloklanadi |
| `skills/` dagi papka nomlari va `name:` maydoni                    | Buyruq nomi (`/tahlil` va boshqalar) shulardan olinadi                                                                                                                                                                                         |
| `~/.claude/skills/synced/`                                         | claude.ai bilan sinxronlanadi, qo'lda o'zgartirilgani saqlanmaydi                                                                                                                                                                              |
| `~/claude-tizim-zaxira/`                                           | `ornatish.sh` zaxiralari (`ornatish-<vaqt>/`), `zaxira.sh` nusxalari (`sozlamalar/`) va eski nusxalar. Kerak bo'lmasa, o'zingiz o'chirasiz                                                                                                                                          |

---

## 5. GitHub va boshqa kompyuter

Repo: `https://github.com/ulmasjon96/claude-skills`.

- **Repo'ga tushadi:** tizim fayllari, `ornatish.sh`, `zaxira.sh`, `settings.tizim.json`, `README.md`, `qollanma/10-ish-tizimi.md`, `.editorconfig`, `.gitattributes` va `.gitignore`. Ro'yxat: `git ls-files`.
- **Repo'ga tushmaydi** (`.gitignore`):

  | Fayl                                                | Sababi                                                                                     |
  | --------------------------------------------------- | ------------------------------------------------------------------------------------------ |
  | `settings.NUSXA-faqat-korish.json`                  | To'liq `settings.json` nusxasi: ichida `autoMode` muhiti, server manzili va loyiha nomlari |
  | `zaxira/`, `*.bak`                                  | Mahalliy zaxira nusxalar                                                                   |
  | `.claude/settings.local.json`                       | Repo ichida Claude ochilsa yaratiladigan shaxsiy ruxsatlar                                 |
  | `.env`, `.env.*` (`.env.example` dan tashqari), `*.pem`, `*.key` | Maxfiy fayllar                                                                |
  | `settings.json`, `settings-*.json`, `*.gpg`         | `settings.json` nusxalari (istalgan papkada) va shifrlangan zaxira                         |
  | `Thumbs.db`, `desktop.ini`, `.DS_Store`             | Windows va macOS qoldiqlari                                                                |
  | `__pycache__/`, `*.pyc`, `.venv/`                   | Python qoldiqlari                                                                          |
  | `node_modules/`, `/dist/`, `/build/`, `/media/`, `*.log` | Node, build, yuklangan fayl va log qoldiqlari (`/` bilan boshlanganlari faqat repo ildizida) |

- **`settings.json` ning o'zi repo'da yo'q**, unda faqat tizim qismi bor (`settings.tizim.json`). `model`, `autoMode` va `theme` boshqa kompyuterga o'tmaydi: ularni `zaxira.sh` nusxasi bilan ko'chiring ([6.8](#68-shaxsiy-sozlamalar-zaxirasi)).

**O'zgarishni yuklash.** Git buyruqlarini **o'z terminalingizda** bajaring: `pre-himoya` Claude'ga `main` ga merge va har qanday push'ni taqiqlaydi. Commit, branch va merge qoidalari: [`umumiy/git.md`](umumiy/git.md).

```bash
cd ~/projects/claude-skills
git switch -c chore/<nom>             # o'zgarish alohida branch'da
git add <fayllar> && git commit -m "chore(skills): ..."
git switch main && git merge --no-ff --no-edit chore/<nom> && git push origin main
```

`tizim saqla "chore(skills): ..."` ikkinchi qatorning o'rnini bosadi. Xabar majburiy va `tur(soha): tavsif` formatida ([umumiy/git.md](umumiy/git.md), 2-bo'lim). U faqat oldin `git add` qilingan fayllarni commit qiladi, `main`/`master` da ishlamaydi va commit'dan oldin `hooks/maxfiy-tekshir.py` ni ishga tushiradi. Push qilmaydi. `tizim saqla` va `tizim yangila` Claude ichida ishlamaydi, ularni faqat o'z terminalingizda bajarasiz.

`settings.tizim.json` ni o'zgartirgan yoki yangi skill qo'shgan bo'lsangiz, `bash ornatish.sh` ni shu kompyuterda ham ishga tushiring.

**Boshqa kompyuterda yangilash:**

```bash
cd ~/projects/claude-skills && git pull
bash ornatish.sh       # yangi skill yoki settings.tizim.json o'zgargan bo'lsa shart, boshqa hollarda ham zarar qilmaydi
```

Keyin Claude Code'da `/reload-skills` yozing yoki uni qayta oching.

---

## 6. Tiklash

Bu bo'limdagi buyruqlarni **o'z terminalingizda, Claude'dan tashqarida** bajaring: ba'zilarini Claude hook'lari bloklagan bo'lardi. Repo yo'li `TR` da (`TZ` emas: u vaqt mintaqasi o'zgaruvchisi, `date` ni buzadi):

```bash
TR="$(dirname "$(readlink -f ~/.claude/hooks)")"; echo "$TR"   # symlink buzilgan bo'lsa: TR=~/projects/claude-skills
```

### 6.1. "pre-himoya hook skripti topilmadi" va hamma narsa bloklangan

1. Tekshiring: `ls -la ~/.claude/hooks` (repo'dagi `hooks/` ga ko'rsatishi kerak) va `ls "$TR/hooks/"`.
2. Symlink buzilgan bo'lsa: `bash "$TR/ornatish.sh"`.
3. Fayl o'chib ketgan bo'lsa: `git -C "$TR" restore hooks/pre-himoya.py`.
4. Tuzatguningizcha Claude Code'ni hook'larsiz ochish mumkin: `claude --settings '{"disableAllHooks": true}'`. Bunda himoya ham ishlamaydi.

"pre-himoya hook N kod bilan tugadi" yoki "hook ichida xato" xabari chiqsa, skript bor, lekin yiqilyapti. Hook xatoda yopiq, shuning uchun hamma narsa bloklanadi. Tekshiring: `python3 --version` va `python3 ~/.claude/hooks/test_pre_himoya.py`. Oxirgi o'zgarishni ko'rish: `git -C "$TR" log -p -3 -- hooks/pre-himoya.py`.

### 6.2. Symlink'lar buzildi (repo ko'chirilgan yoki nomi o'zgargan)

```bash
bash /yangi/joy/claude-tizim/ornatish.sh --dry-run    # avval ko'rib chiqing
bash /yangi/joy/claude-tizim/ornatish.sh
```

Skript eski joyga ko'rsatadigan symlink'larni zaxiraga ko'chirib, o'rniga yangilarini yaratadi. Hook buyruqlari, `SessionStart` nusxasi va `tizim` buyrug'i yangi joyni `~/.claude/hooks` symlink'i orqali o'zi topadi. Faqat `~/.zshrc` dagi qatorni yangi joyga almashtiring: `source /yangi/joy/claude-tizim/tizim.sh`, keyin `source ~/.zshrc`.

### 6.3. Bitta fayl buzildi

```bash
git -C "$TR" diff <fayl>       # nima o'zgarganini ko'rish
git -C "$TR" restore <fayl>    # oxirgi commit'dagi holatga qaytarish
git -C "$TR" log -p <fayl>     # eski versiyalar
```

### 6.4. Repo yo'qoldi yoki kompyuter yangi

[2-bo'lim](#2-ornatish) bo'yicha `git clone` va `bash ornatish.sh`. Hamma narsa GitHub'dagi oxirgi push holatiga qaytadi, shuning uchun o'zgarishlarni o'z vaqtida push qiling.

### 6.5. `ornatish.sh` dan oldingi holatga qaytish

`ornatish.sh` har safar o'zgartirgan yoki o'rnini egallagan narsani `~/claude-tizim-zaxira/ornatish-<vaqt>/.claude/` ga saqlaydi.

```bash
ls ~/claude-tizim-zaxira/                         # kerakli ornatish-<vaqt> papkasini tanlang
Z=~/claude-tizim-zaxira/ornatish-<vaqt>
cd ~/.claude
for p in CLAUDE.md shablonlar agents hooks umumiy skills/*; do
  [ -L "$p" ] && case "$(readlink "$p")" in "$TR"/*) rm "$p" && echo "o'chirildi $p" ;; esac
done
cp -a "$Z/.claude/." ~/.claude/                   # zaxiradagi fayllar va settings.json qaytadi
```

Zaxirada `settings.json` bo'lmasa, tizim hook'lari unda qoladi. Ularni `/hooks` orqali yoki faylni qo'lda tahrirlab olib tashlang.

### 6.6. Faqat `settings.json` ni qaytarish

```bash
cp ~/claude-tizim-zaxira/ornatish-<vaqt>/.claude/settings.json ~/.claude/settings.json
```

⚠️ Bu buyruq fayldagi keyingi barcha o'zgarishlarni (`/model`, `/config`, `autoMode`) yo'qotadi. Faqat kerakli kalitni qaytarish uchun faylni qo'lda tahrirlagan ma'qul.

### 6.7. Tizimni butunlay olib tashlash

1. `~/.claude` dagi repo'ga ko'rsatadigan symlink'larni o'chiring (6.5-dagi `for` tsikli).
2. `settings.json` dan tizim hook'lari va `deny` qoidalarini olib tashlang (`/hooks` yoki qo'lda).
3. Repo papkasini o'zingiz o'chiring.

### 6.8. Shaxsiy sozlamalar zaxirasi

`model`, `autoMode`, `theme`, `effortLevel` kabi kalitlar faqat `~/.claude/settings.json` da turadi va repo orqali o'tmaydi. Ularni `zaxira.sh` saqlaydi.

**Nusxa olish.** `/model`, `/config` yoki `autoMode` ni o'zgartirgandan keyin:

```bash
bash ~/projects/claude-skills/zaxira.sh
ls -l ~/claude-tizim-zaxira/sozlamalar/    # settings-YYYY-MM-DD-HHMMSS.json, faqat siz o'qiy olasiz (600)
```

- Skript `settings.json` ni to'liq nusxalaydi. Oxirgi nusxadan farq bo'lmasa, yangi fayl yaratmaydi.
- Nusxada autoMode muhiti, server IP manzili va loyiha nomlari bor. Uni GitHub, gist, messenjer yoki ochiq bulutga yuklamang.
- `~/claude-tizim-zaxira/` shu kompyuterda turadi va disk bilan birga yo'qoladi. Shuning uchun nusxani boshqa joyda ham saqlang.

**Fleshga ko'chirish:**

```bash
lsblk -o NAME,SIZE,MOUNTPOINTS             # flesh qayerga ulangan: odatda /media/$USER/<FLESH>
F="/media/$USER/<FLESH>/claude-zaxira"
mkdir -p "$F"
cp -p ~/claude-tizim-zaxira/sozlamalar/settings-<sana>.json "$F/"
sync                                       # yozish tugashini kutadi
```

Keyin fleshni fayl menejeridagi "Xavfsiz chiqarish" bilan yoki `udisksctl unmount -b /dev/sdX1` bilan uzing (`sdX1` ni `lsblk` dan oling).

**Shifrlab saqlash** (maxfiy papka, shaxsiy bulut yoki boshqa joy uchun):

```bash
cd ~/claude-tizim-zaxira/sozlamalar
gpg --symmetric --cipher-algo AES256 -o settings-<sana>.json.gpg settings-<sana>.json   # parol so'raydi
gpg -o settings.json -d settings-<sana>.json.gpg                                     # ochish
```

Bulutga faqat `.gpg` faylni yuklang. Parolni alohida joyda, masalan parol menejerida saqlang: parolsiz nusxani ochib bo'lmaydi.

**Tiklash** (yangi kompyuter yoki buzilgan `settings.json`):

1. Joriy fayl bo'lsa, avval uni saqlang: `bash ~/projects/claude-skills/zaxira.sh`.
2. Nusxani joyiga qo'ying:
   ```bash
   mkdir -p ~/.claude
   cp <nusxa papkasi>/settings-<sana>.json ~/.claude/settings.json
   ```
3. Tizim qismini yangilang: `bash ~/projects/claude-skills/ornatish.sh`. U tizim hook'larini `settings.tizim.json` dagilar bilan almashtiradi (sizning hook'laringizga tegmaydi), `permissions.deny` ga yo'q qoidalarni qo'shadi (borlarini o'chirmaydi), `attribution`, `includeCoAuthoredBy` va `sandbox` ni tizim qiymatiga yozadi. Boshqa kalitlarga (`model`, `autoMode`, `theme` va hokazo) tegmaydi.
4. Claude Code'ni qayta oching va `/model`, `/config` ni tekshiring.

⚠️ 2-qadam joriy fayldagi barcha keyingi o'zgarishlarni almashtiradi. Faqat bitta kalit kerak bo'lsa, uni nusxadan qo'lda ko'chirgan ma'qul.

### 6.9. Sandbox ishga tushmasa

`sandbox.failIfUnavailable` yoqilgan: bwrap ishlamasa, Claude Code sandbox'siz ishlamaydi va to'xtaydi.

1. Tekshiring: `which bwrap socat` va `bwrap --ro-bind / / --dev /dev --proc /proc --unshare-net true; echo $?` (natija `0` bo'lishi kerak). Paket yo'q bo'lsa yoki AppArmor to'sayotgan bo'lsa: [2.1](#21-sandbox).
2. Tuzatguningizcha bitta sessiyani sandbox'siz ochish: `claude --settings '{"sandbox":{"enabled":false}}'`. Bu sessiyada faqat `pre-himoya` va `permissions.deny` himoya qiladi.
3. Butunlay o'chirish: `~/.claude/settings.json` dan `sandbox` kalitini qo'lda olib tashlang. `ornatish.sh` uni keyingi safar qayta yozadi, shuning uchun `settings.tizim.json` dan ham olib tashlang (alohida branch'da).

`sandbox-sinov.sh tekshir` ❌ ko'rsatsa:

| ❌ qatori | Sabab | Yechim |
| --- | --- | --- |
| jadval chiqmaydi: har bir Bash buyrug'i `apply-seccomp ... write /proc/self/setgroups ... capability-restricted` bilan yiqiladi | AppArmor `bwrap-userns-restrict` profili bwrap ichidagi jarayonlarga `unpriv_bwrap` qo'yadi | [2.1](#21-sandbox), AppArmor. Tuzatguningizcha: yuqoridagi 2-qadam |
| hamma qator, docker socket ham | buyruq sandbox'da ishlamagan: `!` bilan ishga tushirilgan yoki sozlama yuklanmagan | Claude Bash'da ishga tushiring. `/sandbox` → Config |
| faqat docker socket | seccomp filtri yo'q | [2.1](#21-sandbox), `@anthropic-ai/sandbox-runtime` |
| `.env.example` | `allowRead` wildcard `denyRead` ni ochmadi | `settings.tizim.json` da `~/**/.env.*` o'rniga `.env.example` dan boshqa hamma nomni qamraydigan naqshlar: `~/**/.env.[!e]*`, `~/**/.env.e[!x]*` … `~/**/.env.example?*` |
| `cacert.pem` | xuddi shunday | `env` ga `SSL_CERT_FILE`, `REQUESTS_CA_BUNDLE` va `PIP_CERT=/etc/ssl/certs/ca-certificates.crt` |
| chuqur yoki `.gitignore` dagi `.env` | sandbox skaneri hamma joyni ko'rmaydi | sozlama bilan tuzatib bo'lmaydi: sandbox bu fayllar uchun himoya bermaydi, ularni `pre-himoya` qoplaydi |
| haqiqiy kredensial fayli (`~/.npmrc` va boshqalar) | yo'l `denyRead` da yo'q yoki noto'g'ri | `settings.tizim.json` va `test_ornatish.py` dagi moslik testi |
| tarix yoki `~/.git-credentials`, `hosts.yml`, `.credentials.json` | yo'l `denyRead` da aniq yozilgan, lekin sandbox uni yopmadi. Masalan, fayl symlink (dotfiles), asl fayl esa boshqa joyda | `ls -l <fayl>`. Symlink bo'lsa, asl yo'lni ham `denyRead` ga qo'shing. Aks holda `/sandbox` → Config'da yo'lni tekshiring |

Bash buyruqlari sezilarli sekinlashsa (wildcard home'dagi barcha fayllarni ko'rib chiqadi), `~/**` naqshlarini `~/projects/**` va aniq nuqtali papkalarga toraytiring.

---

## 7. Manbalar va litsenziyalar

Ba'zi qismlar `claude-skills` repo'sidagi (https://github.com/alirezarezvani/claude-skills, MIT) g'oyalar asosida yozilgan. Matn ko'chirilmagan: g'oyalar shu tizim steklariga moslab, o'zbek tilida qayta yozilgan.

| G'oya manbasi | Litsenziya | Qayerda ishlatilgan |
| --- | --- | --- |
| ship-gate, `references/checks.md` (© Rajaraman Arumugam) | MIT | `umumiy/xavfsizlik.md`, `umumiy/frontend.md`, `skills/topshir/tekshiruvlar.md` (1.8–1.13) |
| write-a-skill tekshiruv ro'yxati (Matt Pocock, `mattpocock/skills` dan) | MIT | [3.1-bo'lim](#31-yangi-skill-qoshish): yangi skill tekshiruvi |

Litsenziya: MIT ([LICENSE](LICENSE)).

Kod, test va skill'lardagi `A-NNN` belgilari ichki audit topilmalarining ID'lari. Audit hujjatlari private repo'da qoldi.
