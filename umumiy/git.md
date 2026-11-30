# Git qoidalari: branch, commit, merge va `.gitignore`

Barcha skill'lar va kundalik ish uchun yagona manba. Jarayon (ruxsat so'rash, stage qilish, hisobot): [ish-tartibi.md](ish-tartibi.md), 1–2-bo'limlar. Loyiha `CLAUDE.md` faylidagi farqlar ustun turadi, lekin faqat format, buyruq va tilda: `main` himoyasi, 7-bo'lim va maxfiy fayl qoidalari bekor qilinmaydi.

## 1. Branch

- Har vazifa alohida branch'da: `feat/<nom>`, `fix/<nom>`, `docs/<nom>`, `refactor/<nom>` yoki `chore/<nom>`.
- Nom qisqa, lotin harflarida, kichik harf va tire bilan: `feat/login-sahifasi`, `fix/narx-yaxlitlash`. Nom band bo'lsa, oxiriga `-2`.
- `main` yoki `master` ga to'g'ridan-to'g'ri commit qilinmaydi. Yagona istisno: yangi repodagi birinchi commit (`/yangi-loyiha` yoki tayyor loyihada `git init`, [ish-tartibi.md](ish-tartibi.md), 1-bo'lim).

## 2. Commit xabari

Format: `tur(soha): o'zbekcha tavsif`. Soha ixtiyoriy: o'zgarish butun loyihaga tegishli bo'lsa, `tur: tavsif` ham to'g'ri.

| Tur | Qachon |
| --- | --- |
| `feat` | yangi funksiya |
| `fix` | xato tuzatildi |
| `docs` | faqat hujjat |
| `refactor` | xatti-harakat o'zgarmaydi, kod tuzilishi o'zgaradi |
| `test` | faqat testlar |
| `chore` | sozlama, bog'liqlik, skelet, tizim fayllari, faqat formatlash (`style` turi ishlatilmaydi) |
| `perf` | tezlik |
| `ci` | CI/CD (`.github/workflows/` va boshqalar) |

- Sarlavha ≤72 belgi, oxirida nuqta yo'q. Tavsif o'zbek tilida, agar loyiha `CLAUDE.md` boshqa tilni talab qilmasa.
- Kerak bo'lsa: bo'sh qator, keyin 2–5 ta band (nima va nega).
- **Bo'sh xabar taqiqlangan:** `update`, `fix`, `wip`, `changes`, `misc`, `tuzatildi`, `.` va shunga o'xshash, nima o'zgargani aytilmagan sarlavha.

```text
✅ feat(auth): telefon raqami bilan kirish qo'shildi
✅ fix(narx): chegirmada tiyinlar yaxlitlanishi tuzatildi
✅ chore: loyiha skeleti
❌ update
❌ fix: bug
❌ wip
```

## 3. Bitta commit — bitta mantiqiy o'zgarish

- Har commit alohida tushuniladi va alohida qaytarilishi (`git revert`) mumkin.
- Aloqasiz o'zgarishlar alohida commit'larda. Butun faylni formatlash ham alohida commit.
- Stage nomi bilan: `git add <fayllar>`. `.env` fayllari hech qachon stage qilinmaydi. `git add -A` faqat yangi repodagi boshlang'ich commit'da ([ish-tartibi.md](ish-tartibi.md), 1-bo'lim).

## 4. Commit'dan oldin

- Loyihadagi lint va testlar o'tishi shart. Buyruqlar: loyiha `CLAUDE.md`, shablon va [ish-tartibi.md](ish-tartibi.md), 3-bo'lim. Yiqilsa, commit qilinmaydi.
- Lint yoki test yo'q bo'lsa, bu hisobotda aytiladi. Natijani "yashil" qilish uchun test o'chirilmaydi.

## 5. Muallif

- Commit va PR'larga `Co-Authored-By: Claude` va "Generated with Claude Code" qo'shilmaydi. Tizim buni `settings.tizim.json` dagi `attribution` va `includeCoAuthoredBy` orqali o'chiradi.
- `git config user.email` `tizim.sh` dagi `TIZIM_GIT_EMAIL` ga mos bo'lishi kerak. Mos kelmasa, SessionStart hook va `tizim tekshir` ogohlantiradi. Git sozlamasini Claude o'zgartirmaydi, tuzatish buyrug'ini foydalanuvchiga beradi.

## 6. Merge

- Merge faqat `--no-edit` bilan, muharrir ochilmasin: `git merge --no-ff --no-edit <branch>`.
- `main` ga merge va push'ni foydalanuvchi o'zi qiladi.

## 7. Claude bajarmaydigan buyruqlar

`pre-himoya` hook ularni bloklaydi va aniq buyruqni ko'rsatadi: "bu buyruqni o'zing bajar: ...". Claude buyruqni foydalanuvchiga beradi, hook'ni chetlab o'tmaydi.

- har qanday `git push`, jumladan `--force` va `--force-with-lease`;
- `git reset --hard`, `git branch -D` (`-d -f`), `git clean -f` (`-n` bilan ochiq);
- `git restore .` (`--staged` siz), `git checkout -- .`, `git checkout/switch -f`, `git stash drop/clear`;
- `main`/`master` ustida `rebase`, `commit`, `merge`, `cherry-pick`, `revert`, `am`, shu buyruqda `git switch main` dan keyin ham;
- `main`/`master` ni qayta yozish: `git branch -f/-M/-C`, `git checkout -B`, `git switch -C`, `git update-ref refs/heads/main`;
- `git filter-branch`, `git filter-repo`, `git update-ref -d`;
- `git -c` da xavfsiz bo'lmagan kalit (`alias.*`, `core.pager`, `core.sshCommand` ...), `--config-env`;
- `git config` ning yozish shakllari (`KALIT QIYMAT`, `set`, `--add`, `--unset`, `-e`) va `.git/config` ga to'g'ridan-to'g'ri yozish. O'qish (`--get`, `--list`) ochiq;
- git'ning xavfli muhit o'zgaruvchilari: `GIT_SSH_COMMAND`, `GIT_SSH`, `GIT_PAGER`, `GIT_EXTERNAL_DIFF`, `GIT_EDITOR`, `GIT_SEQUENCE_EDITOR`, `GIT_CONFIG_*`, `GIT_DIR`, `GIT_WORK_TREE`, `GIT_ASKPASS`, `GIT_EXEC_PATH`, `GIT_PROXY_COMMAND` (buyruq oldida, `env` yoki `export` bilan). `GIT_EDITOR=true` va `GIT_PAGER=cat` ochiq.

## 8. `.gitignore`

Har loyihada bo'lishi kerak bo'lgan qatorlar. `/yangi-loyiha` andozalari ularni o'z ichiga oladi, `/tahlil` yo'qlarini topilma qiladi. Tekshirish: `git check-ignore -q --no-index <namuna>`.

Natija faqat `-q` ning chiqish kodidan olinadi: 0 — ignore, 1 — ignore emas. `-v` faqat mos kelgan qoidani ko'rsatish uchun: `!` bilan boshlangan inkor qoidasi mos kelsa, u qoidani chiqarib 0 qaytaradi, garchi fayl ignore qilinmasa ham. Masalan, `!.env.example` qatori bor `.gitignore` da `git check-ignore -v --no-index .env.example` `.gitignore:3:!.env.example` ni chiqarib 0 qaytaradi, `-q` esa 1 qaytaradi (test: `test_andozalar.py`).

| Qator | Namuna (ignore bo'lishi kerak) |
| --- | --- |
| `.env`, `.env.*` | `.env`, `.env.local` |
| `!.env.example` | `.env.example` ignore bo'lmasligi kerak |
| `node_modules/`, `.venv/`, `__pycache__/` | `node_modules/x`, `.venv/x`, `__pycache__/x.pyc` |
| `/dist/`, `/build/`, `/media/` (ildizga bog'langan; `web-app` da `/frontend/dist/`, `/backend/media/` kabi qism yo'llari ham) | `dist/x`, `build/x`, `media/x`. `internal/build/x.go` ignore bo'lmasligi kerak: `build/` istalgan chuqurlikdagi Go paketini ham yashiradi. `logs/`, `backups/`, `vendor/` ham shunday ildizdan yoziladi |
| `*.log`, `.DS_Store` | `x.log`, `.DS_Store` |

## 9. Sandbox placeholder'lari

Sandbox ([README 2.1](../README.md#21-sandbox)) Bash buyrug'i ishlayotgan paytda himoyalangan, lekin hali mavjud bo'lmagan yo'llarga 0 baytli placeholder qo'yadi va buyruq tugagach uni olib tashlaydi (rasmiy hujjat: sandboxing sahifasi, Troubleshooting). Buyruq ichidan ular `/dev/null` char device bo'lib ko'rinadi, shuning uchun sandbox'dagi `git status` ularni `??` bilan ko'rsatadi. Ro'yxat loyihada qaysi himoyalangan yo'l yo'qligiga bog'liq. Masalan:

- qobiq va git: `.bashrc`, `.bash_profile`, `.profile`, `.zshrc`, `.zprofile`, `.gitconfig`, `.gitmodules`, `.ripgreprc`;
- Claude va IDE: `.mcp.json`, `.idea`, `.vscode` va `.claude/` dagi `agents`, `commands`, `hooks`, `skills`, `workflows`, `routines`, `output-styles`, `launch.json`, `loop.md`, `scheduled_tasks.json`;
- `permissions.deny` dagi `Edit(...)` qoidalarining aniq nomlari: `.env`, `.envrc`, `!.env.example`.

Qoidalar:

- Ishchi daraxt toza yoki toza emasligini `git status --short` emas, `python3 ~/.claude/hooks/git-toza.py` aniqlaydi. U faqat `/dev/null` char device bo'lgan `??` yozuvlarni olib tashlaydi va qolganini `XY yo'l` ko'rinishida chiqaradi. Exit kodlari: 0 toza, 1 o'zgarish bor, 2 repo emas. Sandbox'dan tashqarida natija `git status --short -uall` bilan bir xil.
- Sandbox ichida `git add -A` va `git add .` placeholder'ga urilib yiqiladi: `can only add regular files`. Fayllar nomi bilan stage qilinadi (3-bo'lim). Boshlang'ich commit uchun `git add -A` ni foydalanuvchi `! git add -A` bilan o'zi bajaradi.
- Placeholder nomlari global `core.excludesFile` ga yoki `.git/info/exclude` ga yozilmaydi: ular boshqa loyihalardagi haqiqiy `.mcp.json`, `.vscode/`, `.claude/settings.json` va `.gitmodules` ni ham yashirardi.
- Sessiya o'ldirilsa (SIGKILL), placeholder 0 baytli oddiy fayl bo'lib qolishi mumkin. `git-toza.py` uni ko'rsatadi. Bunday fayllar ro'yxatini `claude doctor` beradi. Boshqa sessiya ochiq bo'lmagan paytda ularni foydalanuvchi `rm` bilan o'chiradi.
