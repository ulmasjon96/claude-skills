#!/usr/bin/env python3
"""PreToolUse hook: xavfli amallarni tool bajarilishidan OLDIN bloklaydi.

Bloklanadi (stderr'ga sabab + exit 2, https://code.claude.com/docs/en/hooks):
  1. `.env` fayllarini o'zgartirish: Edit/Write/NotebookEdit hamda Bash orqali
     (`>`/`>>`, tee, sed -i, cp/mv manzili, rm, find -delete, git checkout/restore ...).
     Bloklanadigan nomlar: `.env`, `.env.*`, `*.env`, `.envrc`. `.env.example` bloklanmaydi.
     Edit/Write/NotebookEdit va Bash (yo'naltirish, tee, cp, mv, ln, install, sed -i, rm ...)
     bilan yana: Claude Code sozlamalari (`.claude/settings.json`, `.claude/settings.local.json`,
     `~/.claude/` dagilar ham) va maxfiy papkalar (MAXFIY_PAPKALAR, MAXFIY_YOLLAR). `.git/hooks/`
     faqat Edit/Write uchun yopiq: Bash'da `/yangi-loyiha` pre-commit hook'ni o'rnatadi. Jonli
     claude-tizim fayllari (TIZIM_JONLI: `hooks/`, `settings.tizim.json`, `ornatish.sh`, `tizim.sh`,
     `zaxira.sh`, `skills/`, `umumiy/`, `agents/`, `shablonlar/`, `CLAUDE.md`) va ~/.claude dagi
     foydalanuvchi qoidalari (CLAUDE_UY_PAPKALARI: skills/, commands/, agents/ ichida yangi fayl
     ham; ildizdagi CLAUDE.md, settings*.json) ga Edit/Write va Bash (mkdir, git clone, curl -o
     ham) orqali
     yozish faqat sessiya cwd'si claude-tizim ichida bo'lsa ochiq; boshqa loyihadan tizim
     repo'sida ishchi daraxtni o'zgartiradigan git buyrug'i ham yopiq (`remote set-url/add`,
     `branch -u/-m` ham: ular `tizim yangila` manbasini o'zgartiradi). `~/.claude.json` va
     `.git/config` ga Edit/Write va Bash orqali yozish hamda `git config` ning yozish shakllari
     har doim yopiq. `ornatish.sh` va `zaxira.sh`
     (TIZIM_SKRIPTLAR, `--dry-run` ham) va `tizim saqla/yangila/zaxira` ni Claude hech qayerdan
     ishga tushirmaydi.
  2. `rm -rf` va uning variantlari: -fr, -r -f, -Rf, --recursive --force (--rec --f kabi
     qisqartmalar ham), sudo rm, `{rm,-rf,x}`, `find -exec rm -rf` ...
  3. `main`/`master` branch'ga to'g'ridan-to'g'ri yozish: git commit, merge,
     cherry-pick, revert, am, rebase va main'ga push. Hali birorta commit'i yo'q
     yangi repodagi birinchi commit bundan mustasno. Joriy branch shu buyruqdagi
     `git switch/checkout` ni ham hisobga oladi (`git switch main && git merge feat/x`).
  4. Maxfiy ma'lumotli `git commit`: token, parol yoki kalit commit'ga kirsa. Tekshiruvni
     maxfiy-tekshir.py bajaradi, u faqat `git commit` ko'rilganda yuklanadi. Shu buyruqdagi
     `git add` lar ham hisobga olinadi. Skript topilmasa yoki xato bersa, commit bloklanadi.
  5. Maxfiy fayllarni Bash, Read va Grep orqali o'qish: `.env`, `.env.*`, `*.env`, `.envrc`
     (`.env.example` dan tashqari), `*.pem`, `*.key`, `~/.ssh/` va boshqa kalit va kredensial
     fayllari (MAXFIY_* o'zgarmaslari). Teskari mantiq: maxfiy faylni tilga olgan Bash
     buyrug'i bloklanadi, agar u mazmun chiqarmaydigan buyruq bo'lmasa (XAVFSIZ_BUYRUQLAR:
     ls, stat, wc, test, chmod, echo ...) yoki shartli qoidaga to'g'ri kelmasa: git status,
     log patch'siz (-p, -U, -L, --word-diff yo'q) va `REV:yo'l` siz, diff/show --stat;
     find -exec siz; ssh/scp -i KALIT; grep/sed/awk naqshi (-eKEY ham); --exclude va
     rg -g '!..' qiymati; chop etmaydigan dasturga --env-file (`node --env-file=.env app.js`
     ochiq; `... -e "..."`, `/usr/bin/env` yoki docker run/exec da image'dan keyin buyruq
     bilan yopiq). Interpretator kodi faqat o'z kod bayrog'idan keyin (python -c, node -e,
     perl -e, php -r ...): `php -e .env` da .env fayl.
     Tilga olish: argument, --opt=FAYL, @FAYL, glob (`.e*`), {..} kengaytmasi, `$(...)`,
     backtick, `$(<fayl)`, `< fayl`, bash -c, eval, env -S, npx -c, shell'ga heredoc,
     here-string (`<<<`) yoki quvur (egasi qatorning istalgan joyida, o'ram ichida ham), xargs,
     find -exec, interpretator kodi va heredoc'idagi satrlar (matn ichidagi markdown `**so'z**`
     glob emas, ichidagi so'z tekshiriladi). Maxfiy qiymat
     chiqaradigan buyruqlar ham: `gh auth token`, `rclone config show`, `kubectl config view
     --raw`, `aws configure export-credentials`, `dotenv list/get`.
  6. Tarixni o'zgartiradigan yoki ishni qaytmas o'chiradigan git buyruqlari (GIT_XAVFLI):
     har qanday `git push` (force ham), `reset --hard`, `branch -D` (`-d -f`, `--delete --force`),
     `clean -f` (`-n` siz), main/master ustida `rebase` (branch nomi bilan ham), `filter-branch`,
     `filter-repo` (`--version` dan tashqari, `git-filter-repo` skripti ham),
     `update-ref -d`, `restore .` (`--staged` siz), `checkout -- .`, `checkout/switch -f`,
     `stash drop/clear`, main/master ni qayta yozadigan `branch -f/-M/-C`, `checkout -B`,
     `switch -C`, `update-ref refs/heads/main`. Uzun bayroq qisqartmalari ham (`--ha`).
     `git -c` faqat GIT_C_RUXSAT kalitlari bilan; `--config-env`, `--exec-path=`, `--git-dir`,
     `--work-tree` yopiq.
     git'ning xavfli muhit o'zgaruvchilari (GIT_MUHIT_RE: GIT_SSH_COMMAND, GIT_PAGER, GIT_DIR,
     GIT_CONFIG_* ...) buyruq oldida, `env` va `export`/`declare` orqali yopiq; GIT_MUHIT_XAVFSIZ
     qiymatlari (`GIT_EDITOR=true`, `GIT_PAGER=cat`) ochiq.
     Xabarda foydalanuvchi o'zi bajaradigan aniq buyruq ko'rsatiladi.

Cheklov: hook buyruq matnini tekshiradi. Bajarilganda hisoblanadigan nom (`f=.env; cat $f`),
skript fayli ichida ochiladigan fayl (`python3 x.py`), nomni o'zi topadigan vosita
(`load_dotenv()`, `docker compose config`) va papka darajasida o'qish (`grep -r`, `tar .`)
ushlanmaydi. Himoyalangan joyga yozish faqat Bash buyrug'ida (`>`, tee, cp, mv, `sed -i`,
`perl -pi` ...) va Edit/Write'da tekshiriladi: interpretator kodi ichidagi yozish
(`python3 -c "open('.git/config','a')"`) ushlanmaydi. To'liq ro'yxat: README 3.5. Ikkinchi
qatlam: settings.json dagi `permissions.deny` qoidalari (Edit va Read), ular faqat cwd ichini
yopadi.

Xatoda yopiq: kirish JSON'i o'qilmasa, hook ichida istisno chiqsa yoki buyruqni tekshirib
bo'lmasa (CHUQURLIK_CHEGARASI dan chuqur ichma-ichlik, BRACE_CHEGARASI dan ko'p {..} varianti,
TEKSHIRUV_MUDDATI dan uzoq tekshiruv, shu muddatda tugamagan git chaqiruvi), amal sababi
bilan bloklanadi (exit 2). settings.tizim.json dagi o'ram ham skript 0 va 2 dan boshqa kod
bilan tugasa yoki ishga tushmasa, bloklaydi.

Ulanishi: ~/.claude/settings.json -> hooks.PreToolUse,
matcher "Edit|Write|NotebookEdit|Bash|Read|Grep".
Sinov: python3 hooks/test_pre_himoya.py (README 3.3).
"""

import collections
import fnmatch
import importlib.util
import json
import os
import re
import shlex
import subprocess
import sys
import time

ENV_RUXSAT = {".env.example"}
# O'qish ham taqiqlangan maxfiy fayllar: .env fayllari (env_faylmi) va quyidagilar.
MAXFIY_KENGAYTMALAR = (".pem", ".key", ".p12", ".pfx", ".jks", ".keystore", ".tfvars")
MAXFIY_NOMLAR = {".pgpass", ".netrc", ".pypirc", "credentials.json", "secrets.yml", "secrets.yaml"}
MAXFIY_NOM_NAQSHLARI = ("id_rsa*", "id_ed25519*", "service-account*.json", "terraform.tfstate*")
MAXFIY_PAPKALAR = ("~/.ssh", "~/.aws", "~/.gnupg", "~/.config/age", "~/maxfiy")
MAXFIY_YOLLAR = ("~/.npmrc", "~/.kube/config", "~/.docker/config.json", "~/.config/rclone/rclone.conf")
CLAUDE_SOZLAMALARI = {"settings.json", "settings.local.json"}  # `.claude/` ichida: Edit/Write yopiq
# ~/.claude dagi Claude'ning foydalanuvchi qoidalari: har sessiyada yuklanadi. Ularda yangi fayl yoki
# papka ham faqat claude-tizim sessiyasidan yaratiladi. plans/, projects/, todos/ kabi ishchi
# papkalar ochiq.
CLAUDE_UY_PAPKALARI = ("~/.claude/skills", "~/.claude/commands", "~/.claude/agents")
CLAUDE_UY_FAYLLARI = ("CLAUDE.md", "settings*.json")  # ~/.claude ildizida
GIT_CLONE_ARGLI = {"-b", "--branch", "-o", "--origin", "--depth", "-c", "--config", "--reference",
                   "--reference-if-able", "--separate-git-dir", "-u", "--upload-pack", "-j",
                   "--jobs", "--filter", "--template", "--shallow-since", "--shallow-exclude",
                   "--bundle-uri", "--server-option"}
# claude-tizim repo'si: hook shu yerdan symlink orqali ishlaydi (~/.claude/hooks -> TIZIM/hooks).
TIZIM = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
# ~/.claude ga ulangan va har sessiyada jonli ishlaydigan fayllar (hook'lar, skriptlar va Claude'ning
# qoidalari): ularga faqat claude-tizim repo'sida ochilgan sessiyadan yoziladi (Edit/Write va Bash).
TIZIM_JONLI = ("hooks", "settings.tizim.json", "ornatish.sh", "tizim.sh", "zaxira.sh",
               "skills", "umumiy", "agents", "shablonlar", "CLAUDE.md")
# Boshqa loyiha sessiyasidan claude-tizim repo'sida ochiq git subbuyruqlari: ishchi daraxtni
# o'zgartirmaydi (checkout, stash, merge, pull ... yopiq). `remote` va `branch` faqat o'qish
# shakllarida (git_oqishmi): `remote set-url`, `branch -u` `tizim yangila` manbasini o'zgartiradi.
GIT_OQISH_SUBLAR = {"status", "log", "diff", "show", "grep", "ls-files", "ls-tree", "rev-parse",
                    "rev-list", "blame", "describe", "shortlog", "cat-file", "for-each-ref",
                    "show-ref", "reflog", "whatchanged", "check-ignore", "name-rev", "fetch",
                    "tag", "config"}
GIT_REMOTE_OQISH = {"show", "get-url"}  # `git remote` va `git remote -v` ham
# `git branch` ning o'qish bayroqlari. Ro'yxat rejimida (GIT_BRANCH_ROYXAT) argument naqsh yoki
# commit, aks holda yangi branch nomi. GIT_BRANCH_ARGLI qiymati keyingi so'zda bo'lishi mumkin.
GIT_BRANCH_OQISH_HARFLAR = frozenset("arlvi")
GIT_BRANCH_OQISH_UZUN = {"--list", "--all", "--remotes", "--verbose", "--show-current", "--contains",
                         "--no-contains", "--merged", "--no-merged", "--points-at", "--sort",
                         "--format", "--column", "--no-column", "--color", "--no-color",
                         "--ignore-case", "--abbrev", "--no-abbrev", "--omit-empty"}
GIT_BRANCH_ROYXAT = {"--list", "--all", "--remotes", "--contains", "--no-contains", "--merged",
                     "--no-merged", "--points-at"}
GIT_BRANCH_ARGLI = {"--sort", "--format"}
SESSIYA_CWD = None  # main() o'rnatadi: hook kirishidagi cwd (buyruqdagi `cd` emas)
# Claude hech qayerdan ishga tushirmaydigan tizim skriptlari (`--dry-run` ham): ornatish.sh
# settings.tizim.json ni ~/.claude/settings.json ga o'tkazadi, zaxira.sh sozlamalarni nusxalaydi.
TIZIM_SKRIPTLAR = ("ornatish.sh", "zaxira.sh")
# Glob naqsh (`.e*`, `server.p*`) maxfiy faylga qaratilganmi: kamida bitta maxfiy namunaga mos
# va birorta ham oddiy namunaga mos emas. `cat *` yoki `cat *.json` shuning uchun ochiq.
GLOB_BELGILAR = frozenset("*?[")
MAXFIY_NAMUNALAR = (".env", ".env.local", ".env.production", "prod.env", ".envrc", "server.pem",
                    "tls.key", "id_rsa", "id_ed25519", "cert.p12", "cert.pfx", "app.jks",
                    "app.keystore", "prod.tfvars", "terraform.tfstate", ".pgpass", ".netrc",
                    ".pypirc", "credentials.json", "service-account.json", "secrets.yml",
                    "secrets.yaml")
ODDIY_NAMUNALAR = ("a.txt", "main.py", "README.md", "app.js", "app.ts", "package.json",
                   "config.yml", "settings.yaml", "index.html", "style.css", "data.csv",
                   "Makefile", "Dockerfile")
MAXFIY_PAPKA_NAMUNALARI = ("x", "config", "credentials", "id_rsa", "id_ed25519")
# Maxfiy papka bilan bir ota papkadagi oddiy nomlar: glob ularga ham mos kelsa, umumiy hisoblanadi.
ODDIY_PAPKA_NOMLARI = ("projects", "loyiha", "Documents", "Downloads", "Desktop", ".cache",
                       ".local", ".config", ".npm", "git", "nvim", "x")
# Maxfiy qiymatni stdout'ga chiqaradigan buyruqlar: (buyruq, kerakli argumentlar to'plamlari).
MAXFIY_BUYRUQLAR = {
    "gh": [{"auth", "token"}],
    "rclone": [{"config", "show"}, {"config", "dump"}],
    "kubectl": [{"config", "view", "--raw"}, {"config", "view", "--flatten"}],
    "aws": [{"configure", "export-credentials"}],
    "dotenv": [{"list"}, {"get"}, {"-p"}],
}
# Fayl o'qiydigan taniqli buyruqlar: faqat zaxira tekshiruvi (qo'shtirnog'i yopilmagan buyruq)
# uchun. Asosiy tekshiruv teskari: maxfiy faylni tilga olgan har qanday buyruq bloklanadi.
OQUVCHILAR = {"cat", "tac", "nl", "less", "more", "most", "head", "tail", "bat", "batcat",
              "strings", "xxd", "od", "hexdump", "base64", "base32", "cut", "sort", "uniq",
              "paste", "fold", "fmt", "pr", "column", "diff", "cmp", "comm", "view", "vi",
              "vim", "nvim", "nano", "emacs", "code", "openssl", "gpg", "ssh-keygen", "tar",
              "zip", "gzip", "bzip2", "xz", "zstd", "7z", "source", ".", "iconv", "dos2unix"}
# Birinchi oddiy argumenti naqsh yoki dastur (fayl emas), agar -e/-f berilmagan bo'lsa.
NAQSHLI = {"grep", "egrep", "fgrep", "rg", "ag", "ack", "awk", "gawk", "mawk", "sed", "gsed",
           "jq", "yq"}
NAQSH_BAYROQLARI = {"-e", "-f", "--regexp", "--file", "--from-file"}
NAQSH_QIYMATI = {"-e", "--regexp", "--expression"}  # qiymati naqsh yoki dastur, fayl emas
# NAQSHLI buyruqlarning qiymat oladigan bayroqlari: qiymat naqsh o'rnini egallamaydi.
NAQSHLI_TURI = {"egrep": "grep", "fgrep": "grep", "ack": "grep", "gawk": "awk", "mawk": "awk",
                "ag": "rg", "gsed": "sed"}
# Qisqa bayroqlar guruhi (`-ieKEY`, `-ve`): -e/-f dan tashqari, qolgan qismi qiymat bo'ladigan
# harflar. -e qiymati naqsh yoki skript, -f qiymati o'qiladigan fayl.
NAQSH_KLASTER = {"grep": "ABCmdD", "rg": "ABCmMjtTg", "sed": "il"}
NAQSHLI_ARGLI = {
    "grep": {"-A", "-B", "-C", "-m", "-d", "-D", "--max-count", "--context", "--after-context",
             "--before-context"},
    "rg": {"-A", "-B", "-C", "-m", "-M", "-j", "-t", "-T", "-g", "--max-count", "--context",
           "--glob", "--iglob", "--type", "--type-not", "--threads"},
    "awk": {"-F", "-v"},
}
ISTISNO_BAYROQLARI = {"--exclude", "--exclude-dir"}  # qiymati o'qilmaydigan fayl naqshi
SSH_BUYRUQLARI = {"ssh", "scp", "sftp"}  # maxfiy kalit faqat -i KALIT sifatida ochiq
CHOP_ETUVCHILAR = {"env", "printenv", "set", "declare", "export", "compgen",
                   "sh", "bash", "zsh", "dash", "ksh"}
DOCKER_COMPOSE_ARGLI = {"-f", "--file", "-p", "--project-name", "--env-file", "--profile",
                        "--project-directory", "--ansi", "--progress", "--parallel"}
INTERPRETATORLAR = ("python", "node", "deno", "bun", "perl", "ruby", "php", "go")
GIT_XAVFSIZ = {"status", "check-ignore", "ls-files"}
GIT_XABAR_BAYROQLARI = {"-m", "--message"}
GIT_XABAR_SUBLAR = {"commit", "tag", "merge", "stash", "notes"}  # -m qiymat oladi; show/log da emas
# `m` bilan tugaydigan qisqa bayroqlar guruhi (`-am`, `-sm`): keyingi argument -m xabari. Guruhda
# `m` dan oldin qiymat oladigan harf bo'lsa (`-Fm`: m fayl nomi), keyingi argument xabar emas.
GIT_XABAR_GURUH_RE = re.compile(r"^-[a-zA-Z]*m$")
GIT_QIYMATLI_HARFLAR = frozenset("FCctuX")
GIT_PATCH_UZUN = ("--patch", "--unified", "--word-diff", "--color-words", "--function-context")
# docker/podman run|exec va compose run|exec ning qiymat oladigan bayroqlari.
KONTEYNER_ARGLI = {"-e", "--env", "--env-file", "-v", "--volume", "-p", "--publish", "--name",
                   "--network", "--net", "-w", "--workdir", "-u", "--user", "-l", "--label",
                   "--label-file", "--mount", "--restart", "-h", "--hostname", "--add-host",
                   "--cpus", "-c", "--cpu-shares", "-m", "--memory", "--memory-swap", "--platform",
                   "--pull", "--log-driver", "--log-opt", "--gpus", "--device", "--cap-add",
                   "--cap-drop", "--security-opt", "--tmpfs", "--ulimit", "--dns", "--link",
                   "--expose", "--shm-size", "--ipc", "--pid", "--cidfile", "--volumes-from",
                   "--runtime", "--group-add", "--network-alias", "--ip", "-a", "--attach",
                   "--stop-signal", "--stop-timeout", "--userns", "--uts", "--cgroupns",
                   "--detach-keys", "--index"}
GIT_FAQAT_NOMLAR = {"--stat", "--name-only", "--name-status", "--numstat", "--shortstat"}
SHELLAR = {"sh", "bash", "zsh", "dash", "ksh"}
SHELL_KALITLARI = {"if", "then", "elif", "else", "do", "while", "until", "!", "{", "}", "fi",
                   "done", "esac"}
ROYXAT_KALITLARI = {"for", "select", "case"}  # `for X in RO'YXAT`: ro'yxat oddiy matn
# O'ramlar va ularning argument oladigan bayroqlari: `sudo -n` argumentsiz, `nice -n` argumentli.
OROM_BAYROQLARI = {
    "sudo": {"-u", "-g", "-h", "-p", "-C", "-D", "-r", "-t", "-T", "-U", "--user", "--group",
             "--host", "--prompt", "--chdir", "--role", "--type", "--other-user",
             "--command-timeout", "--close-from"},
    "doas": {"-u", "-C"},
    "env": {"-u", "-C", "--unset", "--chdir"},
    "nice": {"-n", "--adjustment"},
    "timeout": {"-s", "-k", "--signal", "--kill-after"},
    "ionice": {"-c", "-n", "-p", "-P", "-u", "--class", "--classdata"},
    "stdbuf": {"-i", "-o", "-e", "--input", "--output", "--error"},
    "time": {"-f", "-o", "--format", "--output"},
    "exec": {"-a"},
    "xargs": {"-a", "-d", "-E", "-I", "-L", "-n", "-P", "-s", "--arg-file", "--delimiter",
              "--eof", "--replace", "--max-lines", "--max-args", "--max-procs", "--max-chars",
              "--process-slot-var"},
    "command": set(), "builtin": set(), "nohup": set(), "setsid": set(), "chronic": set(),
    "unbuffer": set(),
}
# Boshqa buyruqni ishga tushiruvchilar: (buyruq, subbuyruq) -> argument oladigan bayroqlar.
ISHGA_TUSHIRUVCHILAR = {
    ("uv", "run"): {"--with", "--with-editable", "--with-requirements", "--python", "-p",
                    "--project", "--directory", "--package", "--extra", "--group",
                    "--only-group", "--no-group", "--index", "--default-index", "--index-url",
                    "--extra-index-url", "-f", "--find-links", "--config-file", "--cache-dir",
                    "--color"},
    ("poetry", "run"): {"-C", "--directory", "-P", "--project"},
    ("pipenv", "run"): set(),
    ("pdm", "run"): {"-p", "--project"},
    ("hatch", "run"): set(),
    ("rye", "run"): set(),
    ("npm", "exec"): {"-w", "--workspace", "--package"},
    ("pnpm", "exec"): {"-C", "--dir", "-F", "--filter"},
    ("pnpm", "dlx"): set(),
    ("yarn", "dlx"): set(),
    ("bundle", "exec"): set(),
    ("npx", None): {"-p", "--package", "-w", "--workspace"},
    ("bunx", None): set(),
}
# Interpretator turi -> (keyingi argumenti kod bo'lgan qisqa bayroq naqshi, uzun bayroqlar).
# Boshqa bayroqlar (`php -e`, `python -E`, `node -c`, `perl -p`, `ruby -c`) kod olmaydi:
# ulardan keyingi argument fayl sifatida tekshiriladi.
KOD_BAYROQLARI = {
    "python": (re.compile(r"^-[a-zA-Z]*c$"), set()),
    "node": (re.compile(r"^-(?:e|p|pe|ep)$"), {"--eval", "--print"}),
    "bun": (re.compile(r"^-(?:e|p)$"), {"--eval", "--print"}),
    "perl": (re.compile(r"^-[a-zA-Z]*[eE]$"), set()),
    "ruby": (re.compile(r"^-[a-zA-Z]*e$"), set()),
    "php": (re.compile(r"^-[rBRE]$"), set()),
}
SATR_LITERAL_RE = re.compile(r"'((?:[^'\\]|\\.)*)'|\"((?:[^\"\\]|\\.)*)\"|`([^`]*)`")
# Matn so'zi chetidagi qavs, qo'shtirnoq, backtick va tinish belgilari: "`.env.example`:" -> .env.example.
SOZ_BOSHI = "([«\"'`"
SOZ_OXIRI = ")]».,:;!?\"'`"
# Markdown qalin so'z, atrofidagi qavs va tinish belgilari bilan: `**va**`, `(**key**),`. Ichida glob
# belgisi bo'lmaydi; guruh 1: ichidagi so'z (kod_literallari uni glob o'rniga tekshiradi).
MARKDOWN_QALIN_RE = re.compile(
    rf"^[{re.escape(SOZ_BOSHI)}]*\*\*([^*?\[\]\s]+)\*\*[{re.escape(SOZ_OXIRI)}]*$")
INTERPRETATOR_SARLAVHA_RE = re.compile(
    r"^\s*(?:sudo\s+)?(?:(?:uv|poetry|pipenv|pdm)\s+run\s+)?(?:\S*/)?"
    r"(?:python[\d.]*|node|deno|bun|perl|ruby|php)\b")
FIND_NAQSH_BAYROQLARI = {"-name", "-iname", "-path", "-ipath", "-wholename", "-iwholename",
                         "-regex", "-iregex", "-lname", "-ilname"}
FIND_BAJARISH = {"-exec", "-execdir", "-ok", "-okdir"}
# Fayl mazmunini chiqarmaydigan buyruqlar: maxfiy fayl nomi ular uchun xavfsiz.
XAVFSIZ_BUYRUQLAR = {"ls", "eza", "exa", "tree", "stat", "file", "wc", "du", "test", "[", "[[",
                     "realpath", "readlink", "basename", "dirname", "chmod", "chown", "chgrp",
                     "mkdir", "echo", "printf", "true", "false", "ssh-add"}
ENV_FAYL_BAYROQLARI = {"--env-file"}
SKRIPT_BAYROQLARI = {"npx": {"-c", "--call"}, "npm": {"-c", "--call"}}

Oram = collections.namedtuple("Oram", "argv env_fayllar oqilgan skriptlar xargs muhit")
# git'ga buyruq bajartiradigan, sozlama yuklaydigan yoki boshqa repo'ga yo'naltiradigan muhit
# o'zgaruvchilari: buyruq oldida, `env`, `export`/`declare` orqali berilsa bloklanadi.
GIT_MUHIT_RE = re.compile(
    r"^(GIT_(?:SSH_COMMAND|SSH|PAGER|EXTERNAL_DIFF|EDITOR|SEQUENCE_EDITOR|CONFIG\w*|DIR|WORK_TREE"
    r"|ASKPASS|EXEC_PATH|PROXY_COMMAND))=(.*)$", re.DOTALL)
GIT_MUHIT_XAVFSIZ = {"GIT_PAGER": {"cat", ""},
                     "GIT_EDITOR": {"true", ":", "/bin/true", "/usr/bin/true"},
                     "GIT_SEQUENCE_EDITOR": {"true", ":", "/bin/true", "/usr/bin/true"}}
EKSPORT_BUYRUQLARI = {"export", "declare", "typeset", "readonly", "local"}
GIT_YOZISH = {"commit", "merge", "cherry-pick", "revert", "am", "rebase"}
ASOSIY_BRANCHLAR = {"main", "master"}
# Claude bajarmaydigan git subbuyruqlari; aniq shartlari git_xavfli() da.
GIT_XAVFLI = {"push", "reset", "branch", "clean", "rebase", "filter-branch", "filter-repo",
              "update-ref", "restore", "checkout", "switch", "stash", "config"}
# `git config`: yozish va o'qish shakllari, qiymat oladigan bayroqlar (git_config_yozadimi).
GIT_CONFIG_YOZISH = {"--add", "--unset", "--unset-all", "--replace-all", "--rename-section",
                     "--remove-section", "-e", "--edit"}
GIT_CONFIG_OQISH = {"--get", "--get-all", "--get-regexp", "--get-urlmatch", "--get-color",
                    "--get-colorbool", "-l", "--list"}
GIT_CONFIG_ARGLI = {"-f", "--file", "--blob", "--type", "--default", "--comment", "--value"}
BUTUN_DARAXT = {".", "./", ":/", "*"}  # `git restore .`, `git checkout -- .`
# `git -c` da ruxsat etilgan kalitlar (kichik harfda). Qolganlari (alias.*, core.pager,
# core.sshcommand, commit.template, include.path ...) buyruq bajarishi yoki fayl o'qishi mumkin.
GIT_C_RUXSAT = re.compile(
    r"^(?:user\.(?:name|email)|color\.[\w.-]+|core\.(?:quotepath|autocrlf|safecrlf|filemode"
    r"|ignorecase|precomposeunicode)|advice\.[\w-]+|init\.defaultbranch|(?:commit|tag)\.gpgsign"
    r"|gc\.auto|safe\.directory|log\.[\w-]+|format\.pretty|pull\.(?:rebase|ff)"
    r"|merge\.(?:ff|conflictstyle)|rebase\.(?:autosquash|autostash)"
    r"|diff\.(?:renames|algorithm|colormoved)|status\.[\w-]+|column\.ui|i18n\.[\w-]+"
    r"|maintenance\.auto)$")
# Shu buyruqdagi `git switch/checkout` dan keyingi branch: {repo ildizi: branch}. "" detached HEAD.
BRANCHLAR = {}
REBASE_ARGLI = {"--onto", "-s", "--strategy", "-X", "--strategy-option", "-x", "--exec"}

ENV_XABAR = ("Bloklandi (pre-himoya hook): `.env` fayllarini o'zgartirish taqiqlangan: {}. "
             "Yangi o'zgaruvchi nomini `.env.example` ga qo'sh va foydalanuvchiga qiymatni "
             "`.env` ga o'zi yozishini ayt.")
RM_XABAR = ("Bloklandi (pre-himoya hook): `rm -rf` taqiqlangan. Papka yoki fayllarni "
            "majburan o'chirish kerak bo'lsa, foydalanuvchidan buyruqni o'zi bajarishini so'ra.")
MAIN_XABAR = ("Bloklandi (pre-himoya hook): `{}` branch'ga to'g'ridan-to'g'ri `git {}` "
              "taqiqlangan. Avval vazifa uchun branch och (`git switch -c feat/<nom>` yoki "
              "`fix/<nom>`). `main` ga merge va push'ni foydalanuvchi o'zi qiladi. Amal baribir "
              "kerak bo'lsa, foydalanuvchiga ayt: bu buyruqni o'zing bajar: `{}` (papka: {}).")
GIT_XAVFLI_XABAR = ("Bloklandi (pre-himoya hook): {} Claude uchun taqiqlangan. "
                    "Foydalanuvchiga ayt: bu buyruqni o'zing bajar: `{}` (papka: {}).")
OQISH_XABAR = ("Bloklandi (pre-himoya hook): maxfiy faylni o'qish taqiqlangan: {}. "
               "O'zgaruvchi nomlari kerak bo'lsa, `.env.example` dan ol. Qiymat yoki kalit kerak "
               "bo'lsa, foydalanuvchidan buyruqni o'zi bajarishini va natijani maxfiy qiymatlarsiz "
               "joylashini so'ra.")
TIZIM_XABAR = ("Bloklandi (pre-himoya hook): `tizim saqla`, `tizim yangila` va `tizim zaxira` Claude "
               "uchun taqiqlangan: ular git commit, pull, ornatish.sh va zaxira.sh ni hook "
               "tekshiruvidan tashqarida bajaradi. Foydalanuvchiga ayt: o'z terminalida bajarsin: `{}`.")
GIT_MUHIT_XABAR = ("Bloklandi (pre-himoya hook): git'ning xavfli muhit o'zgaruvchisi: `{}`. U git'ga "
                   "buyruq bajartiradi (ssh, pager, diff, editor), sozlama yuklaydi yoki boshqa "
                   "repo'ga yo'naltiradi. Kerak bo'lsa, foydalanuvchidan buyruqni o'zi bajarishini so'ra.")
TIZIM_SKRIPT_XABAR = ("Bloklandi (pre-himoya hook): `ornatish.sh` va `zaxira.sh` ni Claude ishga "
                      "tushirmaydi (`--dry-run` ham): ular ~/.claude sozlamalarini o'zgartiradi yoki "
                      "nusxalaydi. Foydalanuvchiga ayt: o'z terminalida bajarsin: `{}`.")
HIMOYA_XABAR = ("Bloklandi (pre-himoya hook): bu faylga yozish taqiqlangan: {} ({}). Uni foydalanuvchi "
                "o'zi o'zgartiradi: nimani o'zgartirish kerakligini ayt.")
MAXFIY_XATO = ("Bloklandi (pre-himoya hook): commit'dagi maxfiy ma'lumot tekshiruvi bajarilmadi: {}. "
               "Foydalanuvchidan `hooks/maxfiy-tekshir.py` ni tekshirishni yoki commit'ni o'zi "
               "qilishini so'ra.")
TEKSHIRIB_BOLMADI_XABAR = ("Bloklandi (pre-himoya hook): buyruqni tekshirib bo'lmadi: {}. Buyruqni "
                           "soddaroq yoz (kamroq ichma-ich, kichikroq {{..}}) yoki foydalanuvchidan "
                           "uni o'zi bajarishini so'ra.")
HOOK_XATO_XABAR = ("Bloklandi (pre-himoya hook): hook ichida xato: {}. Tekshirib bo'lmagan amal "
                   "bloklanadi. Foydalanuvchiga ayt: `python3 ~/.claude/hooks/test_pre_himoya.py` "
                   "bilan hook'ni tekshirsin.")

# Xatoda yopiq chegaralar: oshsa, amal TEKSHIRIB_BOLMADI_XABAR bilan bloklanadi.
CHUQURLIK_CHEGARASI = 3  # bash -c, eval, $(...), heredoc va quvur orqali ichma-ichlik
ORAM_CHEGARASI = 8  # `env -S '...'` ichidagi env -S lar
# Bitta tokenning {a,b} variantlari. Qo'shtirnoq tokenda saqlanmaydi, shuning uchun JSON
# (`curl -d '{"ids":[1,2,...]}'`) ham kengaytiriladi: chegara shunga yetarlicha katta.
BRACE_CHEGARASI = 1024
TEKSHIRUV_MUDDATI = 10  # soniya; settings.tizim.json dagi hook timeout'i 15
# Commit'dagi maxfiy-tekshir git chaqiruvlari hook boshidan shu soniyagacha (o'zi tugamasa,
# commit MAXFIY_XATO bilan bloklanadi). Timeout'dan oshgan hook'ni Claude Code e'tiborsiz qoldiradi.
MAXFIY_MUDDATI = 12
BOSHLANISH = None  # main() o'rnatadi: time.monotonic()
MUDDAT = None  # main() o'rnatadi: time.monotonic() bo'yicha oxirgi muddat


class TekshiribBolmadi(Exception):
    """Buyruqni to'liq tekshirib bo'lmadi: amal bloklanadi (xatoda yopiq)."""


def vaqt_tekshir():
    if MUDDAT is not None and time.monotonic() > MUDDAT:
        raise TekshiribBolmadi(f"tekshiruv {TEKSHIRUV_MUDDATI} soniyadan oshdi")


def yol_och(yol):
    """Yo'ldagi `~`, `$HOME`, `${HOME}` va hook muhitidagi boshqa o'zgaruvchilarni ochadi (A-001).
    Buyruq ichida berilgan o'zgaruvchi (`X=~/.claude; echo x > $X/a`) ochilmaydi: README 3.5."""
    return os.path.expandvars(os.path.expanduser(yol))


def env_faylmi(yol):
    """Fayl nomi .env, .env.*, *.env yoki .envrc bo'lsa (.env.example dan tashqari) True."""
    nom = os.path.basename(yol.strip().strip("'\"").rstrip("/"))
    if not nom or nom in ENV_RUXSAT:
        return False
    return nom in (".env", ".envrc") or nom.startswith(".env.") or nom.endswith(".env")


def maxfiy_faylmi(yol, cwd):
    """O'qish taqiqlangan fayl bo'lsa True: .env fayllari, *.pem, *.key, ~/.ssh/ ichidagilar."""
    t = yol.strip().strip("'\"`")
    if not t or "\\" in t:
        return False  # regex naqsh, fayl yo'li emas
    if env_faylmi(t):
        return True
    nom = os.path.basename(t.rstrip("/")).lower()
    if nom.endswith(MAXFIY_KENGAYTMALAR) or nom in MAXFIY_NOMLAR:
        return True
    if any(fnmatch.fnmatchcase(nom, n) for n in MAXFIY_NOM_NAQSHLARI):
        return True
    toliq = os.path.normpath(os.path.join(cwd, yol_och(t)))
    if maxfiy_joymi(toliq):
        return True
    # Oldindan yaratilgan symlink va /proc/self/root orqali: haqiqiy yo'l ham tekshiriladi.
    haqiqiy = os.path.realpath(toliq)
    if haqiqiy != toliq and maxfiy_faylmi(haqiqiy, cwd):
        return True
    return glob_maxfiymi(t, cwd)


def maxfiy_joymi(toliq):
    """To'liq yo'l MAXFIY_YOLLAR dan biri yoki MAXFIY_PAPKALAR ichida bo'lsa True."""
    if any(toliq == os.path.normpath(os.path.expanduser(y)) for y in MAXFIY_YOLLAR):
        return True
    for p in MAXFIY_PAPKALAR:
        papka = os.path.normpath(os.path.expanduser(p))
        if toliq == papka or toliq.startswith(papka + os.sep):
            return True
    return False


def himoyalangan_yol(yol, cwd):
    """Edit/Write taqiqlangan joy bo'lsa sababini qaytaradi: yozish_taqiqlimi dagi joylar va
    `.git/hooks/`. `.git/hooks/` Bash uchun ochiq: `/yangi-loyiha` pre-commit hook'ni `install`
    bilan o'rnatadi. Symlink orqali ham: yo'l realpath bilan ham tekshiriladi."""
    asl = os.path.normpath(os.path.join(cwd, os.path.expanduser(yol)))
    for toliq in (asl, os.path.realpath(asl)):
        qismlar = toliq.split(os.sep)
        if any(qismlar[i:i + 2] == [".git", "hooks"] for i in range(len(qismlar) - 2)):
            return "git hook'i (`.git/hooks/`)"
    return yozish_taqiqlimi(asl)


def ichidami(yol, papka):
    return yol == papka or yol.startswith(papka.rstrip(os.sep) + os.sep)


def tizim_sessiyasimi():
    """Sessiya cwd'si claude-tizim repo'si ichidami (realpath bilan: `claude-tizim-eski` emas)."""
    return ichidami(os.path.realpath(SESSIYA_CWD or os.getcwd()), TIZIM)


def jonli_tizim_yolimi(toliq, ochiradi=False):
    """Yo'l (realpath bilan) TIZIM_JONLI dan biri yoki uning ichida bo'lsa True. ochiradi: o'chirish
    va ko'chirishda ularni o'z ichiga olgan papka ham (`rm -r ~/projects/claude-tizim`)."""
    r = os.path.realpath(toliq)
    for nom in TIZIM_JONLI:
        p = os.path.join(TIZIM, nom)
        if ichidami(r, p) or (ochiradi and ichidami(p, r)):
            return True
    return False


def yozish_taqiqlimi(toliq, ochiradi=False):
    """Edit/Write va Bash (yo'naltirish, tee, cp, mv, ln, install, sed -i ...) uchun yozish
    taqiqlangan joyning sababi yoki None: boshqa loyihadan jonli tizim fayllari, Claude Code
    sozlamalari (`.claude/settings*.json`, `~/.claude.json`), maxfiy papkalar (MAXFIY_PAPKALAR,
    MAXFIY_YOLLAR) va `.git/config` (submodule va worktree'niki ham)."""
    if jonli_tizim_yolimi(toliq, ochiradi) and not tizim_sessiyasimi():
        return ("jonli claude-tizim fayli: unga faqat claude-tizim repo'sida ochilgan sessiyadan "
                "yoziladi")
    for y in (toliq, os.path.realpath(toliq)):
        qismlar = y.split(os.sep)
        if qismlar[-2:-1] == [".claude"] and qismlar[-1] in CLAUDE_SOZLAMALARI:
            return "Claude Code sozlamasi (hook'lar va ruxsatlar)"
        if y == os.path.normpath(os.path.expanduser("~/.claude.json")):
            return "Claude Code global sozlamasi: MCP serverlar va loyiha ruxsatlari"
        if maxfiy_joymi(y):
            return "maxfiy papka yoki kredensial fayli"
        if ".git" in qismlar[:-1] and qismlar[-1] in ("config", "config.worktree"):
            return "git sozlamasi: core.pager, alias, core.hooksPath orqali buyruq bajariladi"
    if not tizim_sessiyasimi() and any(claude_uy_yolimi(y, ochiradi)
                                       for y in (toliq, os.path.realpath(toliq))):
        return ("Claude'ning foydalanuvchi qoidalari (~/.claude/skills, commands, agents, CLAUDE.md, "
                "settings*.json): ularga faqat claude-tizim sessiyasidan yoziladi")
    return None


def claude_uy_yolimi(toliq, ochiradi=False):
    """Yo'l CLAUDE_UY_PAPKALARI ning o'zi yoki ichida, yoki ~/.claude ildizidagi CLAUDE_UY_FAYLLARI
    bo'lsa True. ochiradi: ularni o'z ichiga olgan papka ham (`rm -r ~/.claude`)."""
    for p in CLAUDE_UY_PAPKALARI:
        papka = os.path.normpath(os.path.expanduser(p))
        if ichidami(toliq, papka) or (ochiradi and ichidami(papka, toliq)):
            return True
    return (os.path.dirname(toliq) == os.path.normpath(os.path.expanduser("~/.claude"))
            and any(fnmatch.fnmatchcase(os.path.basename(toliq), n) for n in CLAUDE_UY_FAYLLARI))


def nom_mos(nom, naqsh, nuqta=True):
    """fnmatch, bash qoidasi bilan: nuqtali nomga faqat nuqta bilan boshlangan naqsh mos keladi."""
    if nuqta and nom.startswith(".") and not naqsh.startswith("."):
        return False
    return fnmatch.fnmatchcase(nom, naqsh)


def yol_mos(yol, naqsh):
    """Yo'l naqshi qism-qism mos keladimi: `*` papka chegarasidan o'tmaydi."""
    y, n = yol.strip("/").split("/"), naqsh.strip("/").split("/")
    return len(y) == len(n) and all(nom_mos(a, b) for a, b in zip(y, n))


def glob_maxfiy_papkada(toliq):
    """Glob yo'lning boshi maxfiy papka yoki yo'lga qaratilgan bo'lsa True: `~/.ss?`,
    `~/maxfi?/parol.txt`, `~/.npmr?`. Shu qism oddiy papkaga ham mos kelsa (`~/*/README.md`),
    ochiq: glob aniq maxfiy joyga qaratilmagan."""
    qismlar = toliq.split(os.sep)
    for p in MAXFIY_PAPKALAR + MAXFIY_YOLLAR:
        m = os.path.normpath(os.path.expanduser(p))
        n = len(m.split(os.sep))
        prefiks = os.sep.join(qismlar[:n])
        if len(qismlar) < n or not GLOB_BELGILAR.intersection(prefiks) or not yol_mos(m, prefiks):
            continue
        ota = os.path.dirname(m)
        if not any(yol_mos(os.path.join(ota, o), prefiks) for o in ODDIY_PAPKA_NOMLARI):
            return True
    return False


def glob_maxfiymi(t, cwd):
    """Glob token (`.e*`, `.en?`, `~/.s*/id_*`, `~/.ss?`) maxfiy faylga qaratilgan bo'lsa True."""
    if not GLOB_BELGILAR.intersection(t):
        return False
    yol = os.path.expanduser(t.rstrip("/"))
    if glob_maxfiy_papkada(os.path.normpath(os.path.join(cwd, yol))):
        return True
    papka, nom = os.path.split(yol)
    # Nom papka globidan qat'i nazar tekshiriladi: `*/.env*`, `**/.e*` (A-008).
    if (any(nom_mos(n, nom) for n in MAXFIY_NAMUNALAR)
            and not any(nom_mos(n, nom) for n in ODDIY_NAMUNALAR)):
        return True
    if not GLOB_BELGILAR.intersection(papka):
        return False
    toliq = os.path.normpath(os.path.join(cwd, yol))
    uy = os.path.expanduser("~")
    maxfiy = [os.path.join(os.path.expanduser(p), n) for p in MAXFIY_PAPKALAR
              for n in MAXFIY_PAPKA_NAMUNALARI]
    maxfiy += [os.path.expanduser(y) for y in MAXFIY_YOLLAR]
    oddiy = [os.path.join(d, n) for d in (uy, os.path.join(uy, "loyiha"), cwd,
                                          os.path.join(cwd, "src")) for n in ODDIY_NAMUNALAR]
    return any(yol_mos(m, toliq) for m in maxfiy) and not any(yol_mos(o, toliq) for o in oddiy)


def brace_kengaytir(t):
    """`a{b,c}d` -> [abd, acd]. `{}` va `${...}` kengaytirilmaydi.

    Variantlar BRACE_CHEGARASI dan oshishi bilan TekshiribBolmadi: kesilgan ro'yxat maxfiy nomni
    yashirishi mumkin, to'liq kengaytirish esa eksponensial o'sadi.
    """
    m = re.search(r"(?<!\$)\{([^{}]*,[^{}]*)\}", t)
    if not m:
        return [t]
    natija = []
    for qism in m.group(1).split(","):
        natija += brace_kengaytir(t[:m.start()] + qism + t[m.end():])
        if len(natija) > BRACE_CHEGARASI:
            raise TekshiribBolmadi(f"{{..}} kengaytmasi {BRACE_CHEGARASI} variantdan ko'p")
    return natija


def argument_nomzodlari(t):
    """Token, uning brace kengaytmalari va fayl bo'lishi mumkin bo'lgan qismlari:
    --opt=FAYL, nom=@FAYL, <FAYL."""
    nomzodlar = []
    for b in brace_kengaytir(t):
        nomzodlar.append(b)
        if "=" in b:
            nomzodlar.append(b.split("=", 1)[1])
        if "@" in b:
            nomzodlar.append(b.rsplit("@", 1)[1])
        if "<" in b:
            nomzodlar.append(b.rsplit("<", 1)[1])
    return nomzodlar


def maxfiy_argument(tokenlar, cwd):
    for t in tokenlar:
        for n in argument_nomzodlari(t):
            if maxfiy_faylmi(n, cwd):
                return n
    return None


def soz_ozagi(soz):
    """So'z chetidagi SOZ_BOSHI va SOZ_OXIRI belgilarisiz: "`.env.example`:" -> .env.example."""
    return soz.lstrip(SOZ_BOSHI).rstrip(SOZ_OXIRI)


def matn_env_sozimi(t, cwd):
    """Ko'p so'zli literal (matn) ichidagi so'z tekshiruvdan o'tkazib yuboriladimi: faqat nuqta bilan
    boshlanmaydigan `*.env` nomi (`settings.env` atributi, `prod.env`), unda `/` va glob belgisi
    yo'q va cwd'da shu nomli fayl yo'q bo'lsa. Qolganlari (`.env`, `.env.*`, `.envrc`, `tls.key`,
    `id_rsa`, `credentials.json`, yo'l va glob) har doim tekshiriladi (README 3.5)."""
    if "/" in t or GLOB_BELGILAR.intersection(t) or t.startswith(".") or not t.endswith(".env"):
        return False
    return not os.path.lexists(os.path.join(cwd, t))


def kod_literallari(kod, cwd):
    """Kod matnidagi satr literallari va ularning so'zlari: open('.env') -> ['.env'].

    Faqat literallar olinadi: `process.env` kabi ifoda fayl nomi hisoblanmaydi. So'z chetidagi
    tinish belgilari olib tashlanadi (soz_ozagi). Bir so'zli literal har doim tekshiriladi:
    `open('prod.env')`, `open('.env:')`, `glob.glob('**env**')` (glob bo'lib qoladi). Ko'p so'zli
    literal (matn) dan so'zlar va `--opt=FAYL` qismlari olinadi, matn_env_sozimi dagi nuqtasiz
    `*.env` nomidan tashqari; markdown qalin so'z (`**va**`) glob emas, uning o'rniga ichidagi so'z
    (`**.env**` -> `.env`). Butun matn faqat cwd'da shunday fayl bo'lsa olinadi (bo'sh joyli nom):
    maxfiy naqshlarni so'zlar qoplaydi, matn oxiridagi `settings.env` esa bloklamaydi.
    """
    natija = []
    for m in SATR_LITERAL_RE.finditer(kod):
        s = next(g for g in m.groups() if g is not None)
        sozlar = s.split()
        if len(sozlar) <= 1:
            natija += [s, *sozlar, *(soz_ozagi(w) for w in sozlar)]
            continue
        if os.path.lexists(os.path.join(cwd, os.path.expanduser(s))):
            natija.append(s)
        for w in sozlar:
            w = soz_ozagi(q.group(1) if (q := MARKDOWN_QALIN_RE.match(w)) else w)
            natija += [n for n in argument_nomzodlari(w) if n and not matn_env_sozimi(n, cwd)]
    return natija


def interpretator_qismlari(argv):
    """Interpretator argumentlarini (kod matnlari, boshqa argumentlar) ga ajratadi.

    Kod: KOD_BAYROQLARI dagi bayroqdan keyingi argument (python -c, node -e/-p/--eval, perl -e/-E
    va -ne kabi guruhlar, ruby -e, php -r/-B/-R/-E) hamda `deno eval KOD`.
    """
    nom = os.path.basename(argv[0])
    args, kodlar, boshqa, i = argv[1:], [], [], 0
    if nom == "deno" and args[:1] == ["eval"]:
        kodlar, i = args[1:2], 2
    turi = next((t for t in KOD_BAYROQLARI if nom.startswith(t)), None)
    qisqa, uzun = KOD_BAYROQLARI.get(turi, (None, set()))
    while i < len(args):
        a = args[i]
        kalit, teng, qiymat = a.partition("=")
        if teng and kalit in uzun:
            kodlar.append(qiymat)
            i += 1
        elif ((qisqa and qisqa.match(a)) or a in uzun) and i + 1 < len(args):
            boshqa.append(a)
            kodlar.append(args[i + 1])
            i += 2
        else:
            boshqa.append(a)
            i += 1
    return kodlar, boshqa


def find_qismlari(argv):
    """find buyrug'idan (boshlang'ich yo'llar, [(bayroq, naqsh)], [ichki buyruq], -delete) ni ajratadi."""
    args, i = argv[1:], 0
    while i < len(args) and args[i] in ("-H", "-L", "-P"):
        i += 1
    yollar = []
    while i < len(args) and not args[i].startswith("-") and args[i] not in ("(", "!", ")"):
        yollar.append(args[i])
        i += 1
    naqshlar, ichkilar, ochirish = [], [], False
    while i < len(args):
        a = args[i]
        if a in FIND_NAQSH_BAYROQLARI and i + 1 < len(args):
            naqshlar.append((a, args[i + 1]))
            i += 2
            continue
        if a in FIND_BAJARISH:
            j = i + 1
            while j < len(args) and args[j] not in (";", "+"):
                j += 1
            ichkilar.append(args[i + 1:j])
            i = j + 1
            continue
        ochirish = ochirish or a == "-delete"
        i += 1
    return yollar or ["."], naqshlar, ichkilar, ochirish


def find_naqsh_maxfiymi(bayroq, naqsh):
    """find naqshi maxfiy faylga qaratilganmi. find'da nuqta qoidasi yo'q: -name '*' hammaga mos."""
    katta_kichik = bayroq.startswith("-i")
    if bayroq in ("-name", "-iname", "-lname", "-ilname"):
        maxfiy, oddiy = MAXFIY_NAMUNALAR, ODDIY_NAMUNALAR
    else:
        maxfiy = ["./" + n for n in MAXFIY_NAMUNALAR]
        maxfiy += ["./" + p.removeprefix("~/") + "/id_rsa" for p in MAXFIY_PAPKALAR]
        oddiy = ["./" + n for n in ODDIY_NAMUNALAR] + ["./src/" + n for n in ODDIY_NAMUNALAR]
    if bayroq.endswith("regex"):
        try:
            r = re.compile(naqsh, re.IGNORECASE if katta_kichik else 0)
        except re.error:
            return False

        def mos(y):
            return r.fullmatch(y) is not None
    else:
        def mos(y):
            if katta_kichik:
                return fnmatch.fnmatchcase(y.lower(), naqsh.lower())
            return fnmatch.fnmatchcase(y, naqsh)
    return any(mos(m) for m in maxfiy) and not any(mos(o) for o in oddiy)


def find_maxfiy(yollar, naqshlar, cwd):
    """find maxfiy papkadan boshlasa yoki naqshi maxfiy faylga qaratilgan bo'lsa, uni qaytaradi."""
    for y in yollar:
        if maxfiy_faylmi(y, cwd):
            return y
    for bayroq, naqsh in naqshlar:
        if find_naqsh_maxfiymi(bayroq, naqsh):
            return naqsh
    return None


def find_tekshir(argv, cwd):
    """find -exec/-ok maxfiy faylga xavfsiz bo'lmagan buyruqni qo'llasa, fayl yoki naqshni qaytaradi."""
    yollar, naqshlar, ichkilar, _ = find_qismlari(argv)
    for ichki in ichkilar:
        ich = oramni_ochish(ichki).argv
        if not ich or os.path.basename(ich[0]) in XAVFSIZ_BUYRUQLAR:
            continue
        fayl = find_maxfiy(yollar, naqshlar, cwd) or oqish_tekshir(ich, cwd)
        if fayl:
            return fayl
    return None


SHELL_ARGLI = {"-o", "+o", "-O", "+O", "--rcfile", "--init-file"}  # keyingi so'z qiymat


def shell_stdinmi(argv):
    """Shell skriptni stdin'dan o'qiydimi (A-009): `-c` va skript fayli yo'q, `-s` bilan
    (`bash -s ARG`) yoki fayl o'rnida `-`, `/dev/stdin`. `-o pipefail` qiymati fayl emas."""
    if shell_skripti(argv):
        return False
    i, harflar = 1, set()
    while i < len(argv):
        a = argv[i]
        if a in SHELL_ARGLI:
            i += 2
        elif a == "--":
            i += 1
            break
        elif a[:1] in "-+" and len(a) > 1:
            if not a.startswith("--"):
                harflar.update(a[1:])
            i += 1
        else:
            break
    return "s" in harflar or i >= len(argv) or argv[i] in ("-", "/dev/stdin")


def interpretator_stdinmi(argv):
    """Interpretator kodni stdin'dan o'qiydimi (A-009): kod bayrog'i (`-c`, `-e` ...) yo'q va
    skript fayli o'rnida hech narsa, `-` yoki `/dev/stdin`."""
    kodlar, boshqa = interpretator_qismlari(argv)
    if kodlar:
        return False
    fayl = next((a for a in boshqa if a == "-" or not a.startswith("-")), None)
    return fayl in (None, "-", "/dev/stdin")


def quvur_tekshir(oldingi, oram, cwd, chuqurlik, addlar):
    """`oldingi | joriy`: maxfiy nom `xargs CMD` ga, `echo`/`printf` matni stdin'dan o'qiydigan
    shell yoki interpretatorga uzatilsa (A-009), sabab."""
    if not oldingi or not oram.argv:
        return None
    manba, nom = os.path.basename(oldingi[0]), os.path.basename(oram.argv[0])
    if not oram.xargs:  # xargs o'ramida stdin dasturga emas, xargs'ga (argumentlar) boradi
        if manba not in ("echo", "printf"):
            return None
        matn = " ".join(oldingi[1:]).replace("\\n", "\n")
        if nom in SHELLAR and shell_stdinmi(oram.argv):
            return bash_tekshir(matn, cwd, chuqurlik + 1, addlar)
        if nom.startswith(INTERPRETATORLAR) and interpretator_stdinmi(oram.argv):
            fayl = maxfiy_argument(kod_literallari(matn, cwd), cwd)
            return OQISH_XABAR.format(fayl) if fayl else None
        return None
    if nom not in XAVFSIZ_BUYRUQLAR:
        if manba == "find":
            yollar, naqshlar, _, _ = find_qismlari(oldingi)
            fayl = find_maxfiy(yollar, naqshlar, cwd)
        else:
            fayl = maxfiy_argument(oldingi[1:], cwd)
        if fayl:
            return OQISH_XABAR.format(fayl)
    return None


def git_patchmi(a):
    """git log/diff/show bayrog'i fayl mazmunini chiqaradimi: -p, -u, -U3, -L.., -W, --cc, -c,
    --patch*, --unified, --word-diff, --color-words, --function-context."""
    return (a in ("-p", "-u", "-W", "-c", "--cc") or a.startswith(("-U", "-L"))
            or a.split("=", 1)[0].startswith(GIT_PATCH_UZUN))


def git_xabar_bayrogimi(a):
    """Keyingi argument -m xabarimi: `-m`, `--message` yoki `-am`, `-sm` kabi guruh (`-Fm` emas)."""
    if a in GIT_XABAR_BAYROQLARI:
        return True
    return bool(GIT_XABAR_GURUH_RE.match(a)) and not GIT_QIYMATLI_HARFLAR.intersection(a[1:-1])


def xabarsiz(sub, args):
    """args dan -m xabarlari olib tashlangan (A-072): `git commit -am --abort` da `--abort` xabar,
    `-h`, `--dry-run` kabi bayroq emas."""
    if sub not in GIT_XABAR_SUBLAR:
        return args
    natija, i = [], 0
    while i < len(args):
        natija.append(args[i])
        i += 2 if git_xabar_bayrogimi(args[i]) else 1
    return natija


def git_oqish(argv, cwd):
    """git buyrug'i maxfiy faylni tilga olib, mazmunini chiqarishi mumkin bo'lsa, uni qaytaradi.

    Ochiq: status, check-ignore, ls-files; log/whatchanged patch'siz (X-01 tekshiruvi shunday
    ishlaydi); diff/show faqat nomlar bilan (--stat, --name-only ...). Patch bayrog'i (git_patchmi)
    yoki `REV:yo'l` argumenti bo'lsa, bu istisnolar ishlamaydi. log/whatchanged/diff da `--` dan
    keyingi `:!x`, `:^x`, `:(exclude)x` pathspec, `REV:yo'l` emas. show bunga kirmaydi: unda
    `--decorate-refs --` qiymat bo'lib qolib, keyingi HEAD:.env blob sifatida chiqadi. Boshqa
    subbuyruqlar (show HEAD:.env, diff, add .env, hash-object ...) maxfiy faylni tilga olsa
    bloklanadi. -m xabari faqat GIT_XABAR_SUBLAR da fayl emas, git grep'ning birinchi argumenti naqsh.
    """
    qism = git_qismlari(argv, cwd)
    if qism is None:
        return None
    gdir, sub, args = qism
    if sub in GIT_XAVFSIZ or sub == "filter-repo":  # filter-repo mazmun chiqarmaydi: git_xavfli bloklaydi
        return None
    if sub == "rm" and "--cached" in args:  # faqat indeksdan chiqaradi: xato commit qilingan .env
        return None
    chegara = args.index("--") if "--" in args and sub != "show" else len(args)
    mazmunli = any(git_patchmi(a) for a in args) or any(
        ":" in a for a in args[:chegara] if not a.startswith("-"))
    if sub in ("log", "whatchanged") and not mazmunli:
        return None
    if sub in ("diff", "show") and GIT_FAQAT_NOMLAR.intersection(args) and not mazmunli:
        return None
    oddiy, i = [], 0
    while i < len(args):
        if sub in GIT_XABAR_SUBLAR and git_xabar_bayrogimi(args[i]):
            i += 2
            continue
        if args[i].startswith("-L") and ":" in args[i]:  # -L1,99:.env
            oddiy.append(args[i].rsplit(":", 1)[1])
        elif not args[i].startswith("-"):
            oddiy.append(args[i])
        i += 1
    if sub == "grep" and not naqsh_bayrogi_bormi("grep", args) and oddiy:
        oddiy = oddiy[1:]  # birinchisi naqsh
    for a in oddiy:
        for n in (a, a.split(":", 1)[1] if ":" in a else ""):
            if n and maxfiy_faylmi(n, gdir):
                return a
    return None


def compose_subbuyrugi(argv):
    """`docker compose ...` yoki `docker-compose ...` ning subbuyrug'i, bo'lmasa None."""
    nom, args = os.path.basename(argv[0]), argv[1:]
    if nom == "docker" and args[:1] == ["compose"]:
        args = args[1:]
    elif nom != "docker-compose":
        return None
    i = 0
    while i < len(args):
        if args[i] in DOCKER_COMPOSE_ARGLI:
            i += 2
        elif args[i].startswith("-"):
            i += 1
        else:
            return args[i]
    return None


def konteyner_buyrugi(argv):
    """`docker|podman run|exec` yoki `docker compose run|exec` da image yoki servisdan keyin
    buyruq (yoki --entrypoint) bormi. Konteyner ichidagi buyruq muhitni chiqarishi mumkin."""
    nom, args = os.path.basename(argv[0]), argv[1:]
    if nom in ("docker", "podman") and args[:1] == ["compose"]:
        nom, args = "docker-compose", args[1:]
    if nom == "docker-compose":
        i = 0
        while i < len(args) and args[i].startswith("-"):
            i += 2 if args[i] in DOCKER_COMPOSE_ARGLI else 1
        args = args[i:]
    elif nom in ("docker", "podman"):
        if args[:1] == ["container"]:
            args = args[1:]
    else:
        return False
    if args[:1] not in (["run"], ["exec"]):
        return False
    pozitsion, i = [], 1
    while i < len(args):
        a = args[i]
        if a.split("=", 1)[0] == "--entrypoint":
            return True
        if pozitsion or a == "--" or not a.startswith("-"):
            pozitsion.append(a)
            i += 1
        else:
            i += 2 if a in KONTEYNER_ARGLI else 1
    return len([a for a in pozitsion if a != "--"]) > 1


def chop_etadimi(argv):
    """Buyruq muhit o'zgaruvchilarini chiqarishi mumkinmi: env/printenv, shell (to'liq yo'l bilan
    ham), ichki kod, konteynerdagi buyruq yoki `docker compose config`. Shunda `--env-file` bilan
    berilgan fayl o'qilgan hisoblanadi."""
    nom = os.path.basename(argv[0])
    if nom in CHOP_ETUVCHILAR or CHOP_ETUVCHILAR.intersection(os.path.basename(a) for a in argv[1:]):
        return True
    if nom.startswith(INTERPRETATORLAR) and interpretator_qismlari(argv)[0]:
        return True
    return konteyner_buyrugi(argv) or compose_subbuyrugi(argv) == "config"


def klaster_naqsh(turi, a):
    """grep/rg/sed qisqa bayroqlar guruhidagi -e/-f: (harf, yopishgan qiymat) yoki None.

    `-eKEY` -> ("e", "KEY"), `-ive` -> ("e", ""): qiymat keyingi argument; `-A5` -> None.
    """
    if turi not in NAQSH_KLASTER or not a.startswith("-") or a.startswith("--") or len(a) < 2:
        return None
    for j, h in enumerate(a[1:], start=1):
        if h in "ef":
            return h, a[j + 1:]
        if h in NAQSH_KLASTER[turi]:
            return None
    return None


def naqsh_bayrogi_bormi(turi, args):
    """Naqsh -e/-f/--regexp=... bilan berilganmi: unda birinchi oddiy argument fayl bo'ladi."""
    return any(a.split("=", 1)[0] in NAQSH_BAYROQLARI or klaster_naqsh(turi, a) for a in args)


def tilga_olinganlar(argv, env_ruxsat, cwd):
    """Buyruq argumentlaridan maxfiy fayl bo'lishi mumkin bo'lgan tokenlar.

    Tashlab ketiladi: grep/sed/awk/jq naqshi yoki dasturi, istisno qiymatlari (--exclude=.env,
    rg -g '!.env', zip -x ...), ssh/scp -i KALIT, env_ruxsat bo'lsa --env-file qiymati.
    Interpretator kodidan faqat satr literallari olinadi.
    """
    nom = os.path.basename(argv[0])
    if nom.startswith(INTERPRETATORLAR):
        kodlar, args = interpretator_qismlari(argv)
        tokenlar = [s for k in kodlar for s in kod_literallari(k, cwd)]
    else:
        args, tokenlar = argv[1:], []
    turi = NAQSHLI_TURI.get(nom, nom)
    naqsh_kutilmoqda = nom in NAQSHLI and not naqsh_bayrogi_bormi(turi, args)
    argli = NAQSHLI_ARGLI.get(turi, set())
    i = 0
    while i < len(args):
        a = args[i]
        kalit, teng, qiymat = a.partition("=")
        keyingi = args[i + 1] if i + 1 < len(args) else ""
        klaster = klaster_naqsh(turi, a) if nom in NAQSHLI and len(a) > 2 else None
        if klaster:  # -eKEY, -ive KEY: naqsh tashlanadi; -fFAYL, -if FAYL: fayl tekshiriladi
            harf, yopishgan = klaster
            if harf == "f":
                tokenlar.append(yopishgan or keyingi)
            i += 1 if yopishgan else 2
            continue
        if (kalit in ISTISNO_BAYROQLARI
                or (kalit in ENV_FAYL_BAYROQLARI and env_ruxsat)
                or (nom in SSH_BUYRUQLARI and a == "-i")
                or (nom in NAQSHLI and kalit in NAQSH_QIYMATI)
                or (nom in ("rg", "ag") and kalit in ("-g", "--glob", "--iglob")
                    and (qiymat if teng else keyingi).startswith("!"))):
            i += 1 if teng else 2
            continue
        if nom == "zip" and a in ("-x", "--exclude"):
            i += 1
            while i < len(args) and not args[i].startswith("-"):
                i += 1
            continue
        if a in argli:
            tokenlar.append(keyingi)
            i += 2
            continue
        if naqsh_kutilmoqda and not a.startswith("-"):
            naqsh_kutilmoqda = False  # naqsh yoki awk/sed/jq dasturi
            i += 1
            continue
        tokenlar.append(a)
        i += 1
    return tokenlar


def oqish_tekshir(argv, cwd):
    """Bash buyrug'i maxfiy faylni o'qishi yoki chiqarishi mumkin bo'lsa, fayl nomini qaytaradi.

    Teskari mantiq: buyruq maxfiy faylni tilga olsa (argument, --opt=FAYL, @FAYL, glob, brace,
    interpretator kodidagi satr), u bloklanadi. Istisnolar: XAVFSIZ_BUYRUQLAR (mazmun
    chiqarmaydi), git (git_oqish), find (find_tekshir), tilga_olinganlar() tashlab ketadigan
    qiymatlar va chop etmaydigan dasturga `--env-file` bilan berilgan fayl. O'ramlar ajratgan
    `--env-file` (`uv run --env-file`) bash_tekshir'da tekshiriladi.
    """
    nom = os.path.basename(argv[0])
    args = argv[1:]
    for kerak in MAXFIY_BUYRUQLAR.get(nom, []):
        if kerak.issubset(args):
            return " ".join(argv)
    if nom.startswith(INTERPRETATORLAR) and "-m" in args:  # python -m dotenv list
        modul = args[args.index("-m") + 1:]
        for kerak in MAXFIY_BUYRUQLAR.get(modul[0] if modul else "", []):
            if kerak.issubset(modul[1:]):
                return " ".join(argv)
    env_ruxsat = not chop_etadimi(argv)
    if "/" in argv[0] and maxfiy_faylmi(argv[0], cwd):  # ./.env ni bajarish
        return argv[0]
    if nom == "git":
        return git_oqish(argv, cwd)
    if nom == "find":
        return find_tekshir(argv, cwd)
    if nom in XAVFSIZ_BUYRUQLAR:
        return None
    return maxfiy_argument(tilga_olinganlar(argv, env_ruxsat, cwd), cwd)


def git(gdir, *args):
    """git buyrug'ini xavfsiz ishga tushiradi; xato bo'lsa None qaytaradi.

    Har chaqiruv 5 s gacha, lekin umumiy MUDDAT dan oshmaydi (A-073): bir buyruqda bir nechta
    chaqiruv hook timeout'idan oshsa, Claude Code hook'ni e'tiborsiz qoldiradi. Tugamagan git
    TekshiribBolmadi beradi: natijasiz joriy branch noma'lum bo'lib, main tekshiruvi o'tib ketardi.
    """
    vaqt_tekshir()
    timeout = 5 if MUDDAT is None else max(0.5, min(5, MUDDAT - time.monotonic()))
    try:
        r = subprocess.run(["git", "-C", gdir, *args], capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired as xato:
        raise TekshiribBolmadi(f"`git {args[0]}` {timeout:.1f} s da tugamadi") from xato
    except (OSError, subprocess.SubprocessError):
        return None
    return r


def joriy_branch(gdir):
    r = git(gdir, "symbolic-ref", "--quiet", "--short", "HEAD")
    if r is None or r.returncode != 0:
        return None  # git repo emas yoki detached HEAD
    return r.stdout.strip()


def commit_bormi(gdir):
    r = git(gdir, "rev-parse", "--verify", "--quiet", "HEAD")
    return r is not None and r.returncode == 0


HEREDOC_RE = re.compile(r"(?<!<)<<(-?)(?!<)[ \t]*")
SOZ_CHEGARASI = " \t\n;&|<>()"  # bash metabelgilari: so'zni tugatadi
SHELL_SARLAVHA_RE = re.compile(r"^\s*(?:sudo\s+)?(?:\S*/)?(?:bash|sh|zsh|dash|ksh)\b")


IZOH_OLDI = " \t\n;&|()<>"  # bash: `#` shu belgilardan keyin (so'z boshida) izoh boshlaydi


def izoh_boshi(qator, holat=None):
    """Qatorni bash kabi o'qiydi: (oxirida ochiq qolgan qo'shtirnoq, izoh boshi indeksi yoki None,
    tashqi), tashqi: izohgacha qo'shtirnoqdan tashqaridagi, escape qilinmagan belgilar indekslari.

    Izohni faqat qo'shtirnoqdan tashqaridagi, so'z boshidagi `#` boshlaydi: `a#b`, `$#`,
    `${#x}` va URL'dagi `#` izoh emas.
    """
    tashqi, i = [], 0
    while i < len(qator):
        c = qator[i]
        if holat == "'":
            if c == "'":
                holat = None
        elif holat == "$'":  # ANSI-C: \' qo'shtirnoqni yopmaydi
            if c == "\\":
                i += 1
            elif c == "'":
                holat = None
        elif holat == '"':
            if c == "\\":
                i += 1
            elif c == '"':
                holat = None
        elif c == "\\":
            i += 1
        elif c in "'\"":
            # `$'` faqat escape qilinmagan `$` bilan (A-074): `\$'a\'` da `'` oddiy bir tirnoq.
            ansi_c = c == "'" and i > 0 and qator[i - 1] == "$" and tashqi[-1:] == [i - 1]
            holat = "$'" if ansi_c else c
        elif c == "#" and (i == 0 or qator[i - 1] in IZOH_OLDI):
            return holat, i, tashqi
        else:
            tashqi.append(i)
        i += 1
    return holat, None, tashqi


def izohsiz(qator):
    """Qatordan bash izohini kesib tashlaydi (qoidasi: izoh_boshi)."""
    i = izoh_boshi(qator)[1]
    return qator if i is None else qator[:i]


ANSI_C_RE = re.compile(r"\\(x[0-9A-Fa-f]{1,2}|u[0-9A-Fa-f]{1,4}|U[0-9A-Fa-f]{1,8}|[0-7]{1,3}|c.|.)",
                       re.DOTALL)
ANSI_C_BELGILAR = {"a": "\a", "b": "\b", "e": "\x1b", "E": "\x1b", "f": "\f", "n": "\n",
                   "r": "\r", "t": "\t", "v": "\v", "\\": "\\", "'": "'", '"': '"', "?": "?"}


def ansi_c_dekod(matn):
    """`$'...'` ichidagi escape'larni bash kabi ochadi: `\\x2eenv` va `\\056env` -> `.env`."""
    def almashtir(m):
        k = m.group(1)
        if k[0] in "xuU" and len(k) > 1:
            kod = int(k[1:], 16)
        elif k[0] in "01234567":
            kod = int(k, 8)
        elif k[0] == "c" and len(k) > 1:
            kod = ord(k[1]) & 0x1F
        else:
            return ANSI_C_BELGILAR.get(k, "\\" + k)
        return chr(kod) if 0 < kod <= 0x10FFFF else ""
    return ANSI_C_RE.sub(almashtir, matn)


def ansi_c_ochish(qator):
    """Qo'shtirnoqdan tashqaridagi `$'...'` ni dekodlab, oddiy qo'shtirnoqli matnga aylantiradi:
    `cat $'\\x2eenv'` -> `cat .env`. shlex `$'...'` ni bilmaydi."""
    if "$'" not in qator:
        return qator
    natija, holat, i = [], None, 0
    while i < len(qator):
        c = qator[i]
        if holat is None and c == "$" and qator[i + 1:i + 2] == "'":
            j = i + 2
            while j < len(qator) and qator[j] != "'":
                j += 2 if qator[j] == "\\" else 1
            natija.append(shlex.quote(ansi_c_dekod(qator[i + 2:j])))
            i = j + 1
            continue
        if holat == "'":
            holat = None if c == "'" else holat
        elif c == "\\":
            natija.append(qator[i:i + 2])
            i += 2
            continue
        elif holat == '"':
            holat = None if c == '"' else holat
        elif c in "'\"":
            holat = c
        natija.append(c)
        i += 1
    return "".join(natija)


def heredoc_sozi(qator, i):
    """qator[i] dan boshlanadigan heredoc tugash so'zi, bash kabi qo'shtirnoq va `\\` olib
    tashlangan: (belgi, qo'shtirnoqlimi). `END-NOTES` to'liq, `E"OF"` va `\\EOF` -> EOF (A-007).
    So'z bo'sh, qo'shtirnoq yopilmagan yoki so'zda `$`, backtick, `(` bo'lsa None: heredoc deb
    olinmaydi va keyingi qatorlar buyruq sifatida tekshiriladi (noto'g'ri belgi esa ularni yashiradi).
    """
    belgi, qoshtirnoqli, holat = [], False, None
    while i < len(qator):
        c = qator[i]
        if holat == "'":
            if c == "'":
                holat = None
            else:
                belgi.append(c)
        elif holat == '"':
            if c == '"':
                holat = None
            elif c == "\\" and qator[i + 1:i + 2] in ('"', "\\", "$", "`"):
                i += 1
                belgi.append(qator[i])
            elif c in "$`":
                return None
            else:
                belgi.append(c)
        elif c in "'\"":
            holat, qoshtirnoqli = c, True
        elif c == "\\":
            qoshtirnoqli = True
            if i + 1 < len(qator):
                i += 1
                belgi.append(qator[i])
        elif c in "$`":
            return None
        elif c in SOZ_CHEGARASI:
            if c == "(":
                return None
            break
        else:
            belgi.append(c)
        i += 1
    if holat is not None or not (belgi or qoshtirnoqli):
        return None
    return "".join(belgi), qoshtirnoqli


def heredoc_belgisi(qator):
    """Bash heredoc deb o'qiydigan birinchi `<<BELGI`: (belgi, qo'shtirnoqlimi, `<<-` mi) yoki None.

    Izohdagi, qo'shtirnoq ichidagi (`"$(cat <<'EOF' ...)"` ham) va escape qilingan (`\\<<EOF`)
    belgi heredoc emas: aks holda keyingi qatorlar matn deb olinib, tekshiruvdan chiqib ketadi.
    `$((1<<2))` dagi `<<` ham heredoc emas (arifmetik siljitish).
    """
    for i in izoh_boshi(qator)[2]:
        if qator[i] == "<" and qator[:i].count("((") <= qator[:i].count("))"):
            m = HEREDOC_RE.match(qator, i)
            soz = heredoc_sozi(qator, m.end()) if m else None
            if soz:
                return (*soz, bool(m.group(1)))
    return None


def toq_teskari_chiziqmi(q):
    """Qator toq sonli `\\` bilan tugaydimi: oxirgisi escape qilinmagan, yangi qatorni yashiradi."""
    return (len(q) - len(q.rstrip("\\"))) % 2 == 1


def buyruq_qismlari(buyruq):
    """Buyruqni mantiqiy qatorlarga va heredoc'larga ajratadi.

    Qo'shtirnoq ichidagi yangi qator qatorni bo'lmaydi (ko'p qatorli commit xabari). Davom belgisi
    (`\\` + yangi qator) bash kabi olib tashlanadi va qatorlar bo'sh joysiz qo'shiladi (A-006):
    faqat toq sonli `\\` dan keyin, bir tirnoq va izoh ichida emas; heredoc matnida faqat belgi
    qo'shtirnoqsiz bo'lsa (tugash qatori ham shundan keyin solishtiriladi). Tugash qatori: `<<` da
    aynan belgi, `<<-` da boshidagi TAB'lardan keyin (A-007). Qaytaradi: (qatorlar, heredoclar),
    heredoclar ro'yxati [(sarlavha qatori, belgi qo'shtirnoqdami, matn), ...].
    """
    qatorlar, heredoclar = [], []
    joriy, holat, heredoc, davom = [], None, None, ""
    for q in buyruq.split("\n"):
        q, davom = davom + q, ""
        if heredoc is not None:
            sarlavha, belgi, qoshtirnoqli, tab, matn = heredoc
            if not qoshtirnoqli and toq_teskari_chiziqmi(q):
                davom = q[:-1]
            elif (q.lstrip("\t") if tab else q) == belgi:
                heredoclar.append((sarlavha, qoshtirnoqli, "\n".join(matn)))
                heredoc = None
            else:
                matn.append(q)
            continue
        oxiri, izoh, _ = izoh_boshi(q, holat)
        if izoh is None and oxiri in (None, '"') and toq_teskari_chiziqmi(q):
            davom = q[:-1]
            continue
        joriy.append(q)
        holat = oxiri
        if holat is not None:
            continue
        qator = "\n".join(joriy)
        joriy = []
        qatorlar.append(qator)
        b = heredoc_belgisi(qator)
        if b:
            heredoc = (qator, *b, [])
    if davom:  # buyruq `\` bilan tugagan
        (heredoc[4] if heredoc is not None else joriy).append(davom)
    if joriy:
        qatorlar.append("\n".join(joriy))  # yopilmagan qo'shtirnoq: zaxira tekshiruvi ishlaydi
    if heredoc is not None:
        heredoclar.append((heredoc[0], heredoc[2], "\n".join(heredoc[4])))
    return qatorlar, heredoclar


def yopuvchi_qavs(qator, i):
    """qator[i] dan boshlab ochilgan qavsning yopuvchi `)` indeksi (qo'shtirnoqlar hisobga olinadi)."""
    chuqurlik, holat = 1, None
    while i < len(qator):
        c = qator[i]
        if holat:
            if c == holat:
                holat = None
            elif c == "\\" and holat == '"':
                i += 1
        elif c == "\\":
            i += 1
        elif c in "'\"":
            holat = c
        elif c == "(":
            chuqurlik += 1
        elif c == ")":
            chuqurlik -= 1
            if chuqurlik == 0:
                return i
        i += 1
    return len(qator)


def ichki_buyruqlar(qator):
    """`$(...)`, `<(...)`, `>(...)` va backtick ichidagi buyruqlar. '...' ichidagilar emas."""
    natija, i, holat = [], 0, None
    while i < len(qator):
        c = qator[i]
        if holat == "'":
            if c == "'":
                holat = None
            i += 1
            continue
        if c == "\\":
            i += 2
            continue
        if c == "'" and holat is None:
            holat = "'"
        elif c == '"':
            holat = None if holat == '"' else '"'
        elif c in "$<>" and qator[i + 1:i + 2] == "(" and qator[i + 2:i + 3] != "(" \
                and not (c in "<>" and holat == '"'):
            oxir = yopuvchi_qavs(qator, i + 2)
            natija.append(qator[i + 2:oxir])
            i = oxir
        elif c == "`":
            oxir = qator.find("`", i + 1)
            if oxir == -1:
                break
            natija.append(qator[i + 1:oxir])
            i = oxir
        i += 1
    return natija


def ichki_tekshir(qator, cwd, chuqurlik, addlar):
    """Qatordagi `$(...)`, `<(...)` va backtick ichidagi buyruqlarni tekshiradi; `$(<fayl)` ham."""
    for ichki in ichki_buyruqlar(qator):
        ich = ichki.strip()
        if ich.startswith("<") and not ich.startswith("<<"):
            fayl = ich[1:].strip()
            if maxfiy_faylmi(fayl, cwd):
                return OQISH_XABAR.format(fayl)
            continue
        sabab = bash_tekshir(ichki, cwd, chuqurlik + 1, addlar)
        if sabab:
            return sabab
    return None


Segment = collections.namedtuple("Segment", "argv redir kirish quvurdan heredoc herestr")


def segmentlar(qator):
    """Qatorni oddiy buyruqlarga bo'ladi: [Segment(argv, redir, kirish, quvurdan, heredoc,
    herestr), ...].

    redir: chiqish manzillari; kirish: `< fayl` lar; quvurdan: oldingi buyruqning chiqishi shu
    buyruqqa `|` orqali uzatiladi; heredoc: buyruqda `<<BELGI` bor; herestr: `<<< matn` lar.
    """
    lex = shlex.shlex(ansi_c_ochish(izohsiz(qator)), posix=True, punctuation_chars=True)
    lex.whitespace_split = True
    lex.commenters = ""  # shlex so'z o'rtasidagi `#` ni ham izoh deb oladi (`a#b; git push`)
    tokenlar = list(lex)
    segs, argv, redir, kirish, herestr = [], [], [], [], []
    quvurdan = heredoc = False
    i = 0
    while i < len(tokenlar):
        t = tokenlar[i]
        if t and all(c in "();<>|&" for c in t):
            if ">" in t:
                if t.endswith("&") and i + 1 < len(tokenlar) and tokenlar[i + 1].isdigit():
                    i += 2  # >&2 kabi deskriptor nusxasi
                    continue
                if i + 1 < len(tokenlar):
                    redir.append(tokenlar[i + 1])
                i += 2
                continue
            if "<" in t:
                keyingi = tokenlar[i + 1] if i + 1 < len(tokenlar) else None
                if t == "<" and keyingi is not None:
                    kirish.append(keyingi)  # `< fayl`: fayl o'qiladi
                elif t == "<<<" and keyingi is not None:
                    herestr.append(keyingi)  # `<<< matn`: matn stdin'ga beriladi
                elif t in ("<<", "<<-"):
                    heredoc = True
                i += 2  # yo'naltirish manbasi yoki heredoc belgisi
                continue
            segs.append(Segment(argv, redir, kirish, quvurdan, heredoc, herestr))
            argv, redir, kirish, herestr, heredoc = [], [], [], [], False
            ajratgich = t.rstrip("&")
            quvurdan = ajratgich.endswith("|") and not ajratgich.endswith("||")
            i += 1
            continue
        argv.append(t.strip("`"))
        i += 1
    segs.append(Segment(argv, redir, kirish, quvurdan, heredoc, herestr))
    return [s for s in segs if s.argv or s.redir or s.kirish or s.herestr]


def stdin_oluvchilar(segs, k):
    """segs[k] stdin'iga berilgan matnni (heredoc, here-string) oladigan buyruqlar: segs[k] ning
    o'zi va undan keyin `|` bilan ulanganlar (`cat <<'EOF' | bash`)."""
    natija = [segs[k]]
    for s in segs[k + 1:]:
        if not s.quvurdan:
            break
        natija.append(s)
    return natija


def stdin_matni_tekshir(matn, oluvchilar, cwd, chuqurlik, addlar):
    """stdin matnini shell bajarsa, interpretator kod deb o'qisa yoki xargs argument qilsa, uni
    shu buyruq kabi tekshiradi (sabab yoki None)."""
    for seg in oluvchilar:
        oram = oramni_ochish(seg.argv)
        if not oram.argv:
            continue
        nom = os.path.basename(oram.argv[0])
        if nom in SHELLAR:
            sabab = bash_tekshir(matn, cwd, chuqurlik + 1, addlar)
        elif nom.startswith(INTERPRETATORLAR):
            fayl = maxfiy_argument(kod_literallari(matn, cwd), cwd)
            sabab = OQISH_XABAR.format(fayl) if fayl else None
        elif oram.xargs and nom not in XAVFSIZ_BUYRUQLAR:
            fayl = maxfiy_argument(matn.split(), cwd)
            sabab = OQISH_XABAR.format(fayl) if fayl else None
        else:
            sabab = None
        if sabab:
            return sabab
    return None


def heredoc_tekshir(sarlavha, matn, cwd, chuqurlik, addlar):
    """Heredoc matnini uning egasi (sarlavhadagi `<<` li buyruq, o'ramlarsiz) va undan keyingi
    quvur buyruqlari bo'yicha tekshiradi: `cd x && python3 - <<'EOF'`, `cat <<'EOF' | bash`."""
    try:
        segs = segmentlar(sarlavha)
    except ValueError:
        segs = None
    k = next((j for j, s in enumerate(segs or []) if s.heredoc), None)
    if k is not None:
        return stdin_matni_tekshir(matn, stdin_oluvchilar(segs, k), cwd, chuqurlik, addlar)
    # Sarlavhani tahlil qilib bo'lmadi: qator boshidagi buyruq bo'yicha.
    if SHELL_SARLAVHA_RE.match(sarlavha):
        return bash_tekshir(matn, cwd, chuqurlik + 1, addlar)
    if INTERPRETATOR_SARLAVHA_RE.match(sarlavha):
        fayl = maxfiy_argument(kod_literallari(matn, cwd), cwd)
        return OQISH_XABAR.format(fayl) if fayl else None
    return None


def oramni_ochish(argv, chuqurlik=0):
    """sudo, env, timeout, xargs, VAR=qiymat, `uv run`, npx kabi o'ramlarni olib tashlaydi.

    Qaytaradi: Oram(argv, env_fayllar, oqilgan, skriptlar, xargs). env_fayllar: `--env-file`
    bilan berilgan fayllar; oqilgan: o'ramning o'zi o'qiydigan fayl (`xargs -a FAYL`);
    skriptlar: shell matni (`env -S '...'`, `npx -c '...'`); xargs: asl buyruq stdin'dan
    argument oladi; muhit: `VAR=qiymat` tayinlashlari (buyruq oldida va `env` da). chuqurlik:
    ichma-ich `env -S` soni (ORAM_CHEGARASI).
    """
    if chuqurlik > ORAM_CHEGARASI:
        raise TekshiribBolmadi(f"`env -S` {ORAM_CHEGARASI} qavatdan chuqur ichma-ich")
    env_fayllar, oqilgan, skriptlar, xargs, muhit = [], [], [], False, []
    i = 0
    while i < len(argv):
        t = argv[i]
        if t in ROYXAT_KALITLARI:
            return Oram([], env_fayllar, oqilgan, skriptlar, xargs, muhit)
        if t in SHELL_KALITLARI or re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", t):
            if t not in SHELL_KALITLARI:
                muhit.append(t)
            i += 1
            continue
        nom = os.path.basename(t)
        if nom in OROM_BAYROQLARI:
            argli, i = OROM_BAYROQLARI[nom], i + 1
            xargs = xargs or nom == "xargs"
            while i < len(argv):
                a = argv[i]
                kalit, teng, qiymat = a.partition("=")
                keyingi = argv[i + 1] if i + 1 < len(argv) else ""
                if nom == "env" and (a in ("-S", "--split-string") or kalit == "--split-string"
                                     or (a.startswith("-S") and len(a) > 2)):
                    alohida = a in ("-S", "--split-string")
                    matn = keyingi if alohida else qiymat if teng else a[2:]
                    try:
                        bolaklar = shlex.split(matn)
                    except ValueError:
                        bolaklar = matn.split()
                    ich = oramni_ochish(bolaklar + argv[i + (2 if alohida else 1):], chuqurlik + 1)
                    return Oram(ich.argv, env_fayllar + ich.env_fayllar, oqilgan + ich.oqilgan,
                                skriptlar + ich.skriptlar, xargs or ich.xargs, muhit + ich.muhit)
                if nom == "xargs" and (a in ("-a", "--arg-file") or kalit == "--arg-file"):
                    oqilgan.append(qiymat if teng else keyingi)
                if a == "--":
                    i += 1
                    break
                if nom == "env" and "=" in a and not a.startswith("-"):
                    muhit.append(a)  # env VAR=qiymat CMD
                if a in argli:
                    i += 2
                elif a.startswith("-") or (nom == "timeout" and re.match(r"^\d", a)) \
                        or (nom == "env" and "=" in a):
                    i += 1
                else:
                    break
            if nom == "env" and i >= len(argv):  # buyruqsiz env muhitni chop etadi
                return Oram([t], env_fayllar, oqilgan, skriptlar, xargs, muhit)
            continue
        if nom == "dotenv":  # `dotenv [-f F] run CMD` (python-dotenv), `dotenv -e F -- CMD` (dotenv-cli)
            qolgan = argv[i + 1:]
            ajratgich = next((k for k, a in enumerate(qolgan) if a in ("run", "--")), None)
            if ajratgich is not None:
                bosh = qolgan[:ajratgich]
                env_fayllar += [bosh[k + 1] for k, a in enumerate(bosh[:-1])
                                if a in ("-e", "-f", "--file")] or [".env"]
                argv, i = qolgan[ajratgich + 1:], 0
                while i < len(argv) and argv[i].startswith("-"):
                    i += 1
                    if argv[i - 1] == "--":
                        break
                continue
        sub = argv[i + 1] if i + 1 < len(argv) else None
        kalit = (nom, sub) if (nom, sub) in ISHGA_TUSHIRUVCHILAR else (nom, None)
        if kalit in ISHGA_TUSHIRUVCHILAR:
            argli, i = ISHGA_TUSHIRUVCHILAR[kalit], i + (2 if kalit[1] else 1)
            while i < len(argv):
                a = argv[i]
                k, teng, qiymat = a.partition("=")
                keyingi = argv[i + 1] if i + 1 < len(argv) else ""
                if k in ENV_FAYL_BAYROQLARI:
                    env_fayllar.append(qiymat if teng else keyingi)
                    i += 1 if teng else 2
                elif k in SKRIPT_BAYROQLARI.get(nom, ()):
                    skriptlar.append(qiymat if teng else keyingi)
                    i += 1 if teng else 2
                elif a == "--":
                    i += 1
                    break
                elif a in argli:
                    i += 2
                elif a.startswith("-"):
                    i += 1
                else:
                    break
            continue
        break
    return Oram(argv[i:], env_fayllar, oqilgan, skriptlar, xargs, muhit)


def uzun_mos(a, toliq):
    """Uzun bayroq yoki uning qisqartmasi: GNU getopt va git yagona prefiksni qabul qiladi
    (`--rec` -> `--recursive`, `--ha` -> `--hard`). Kamida bitta harf: `--r`."""
    kalit = a.split("=", 1)[0]
    return len(kalit) > 2 and toliq.startswith(kalit)


def brace_sozlar(argv):
    """argv tokenlarini bash kabi so'zlarga kengaytiradi: `{rm,-rf,x}` -> [rm, -rf, x]."""
    return [b for t in argv for b in brace_kengaytir(t)]


def rm_rf(argv):
    if not argv or os.path.basename(argv[0]) != "rm":
        return False
    r = f = False
    for t in argv[1:]:
        if t == "--":
            break
        if t.startswith("--"):
            r = r or uzun_mos(t, "--recursive")
            f = f or uzun_mos(t, "--force")
        elif t.startswith("-") and len(t) > 1:
            r = r or "r" in t or "R" in t
            f = f or "f" in t
    return r and f


def joyida_tahrirmi(nom, args):
    """sed/perl faylni joyida o'zgartiradimi (A-003): qisqa bayroqlar guruhida `i` (`-i`, `-Ei`,
    `-ni`, `-pi`, `-i.bak`) yoki `--in-place`, `--in-place=SUF`. Guruhda qiymat oladigan harfdan
    (`sed -e/-f/-l`, `perl -e/-E/-M/-m/-I/-x`) keyingisi qiymat: `-es/i/x/` da i bayroq emas."""
    if nom not in ("sed", "gsed", "perl"):
        return False
    argli = "efl" if nom != "perl" else "eEMmIx"
    for a in args:
        if a == "--":
            break
        if a == "--in-place" or a.startswith("--in-place="):
            return True
        if a.startswith("-") and not a.startswith("--"):
            for c in a[1:]:
                if c == "i":
                    return True
                if c in argli:
                    break
    return False


def yozish_nomzodlari(argv):
    """Bash buyrug'i yozadigan, o'chiradigan yoki ko'chiradigan yo'llar: [(yo'l, o'chiradimi)].

    Yo'naltirish (`>`) segmentlar() da, git buyruqlari tizim_git_sababi() da alohida tekshiriladi.
    """
    nom, args = os.path.basename(argv[0]), argv[1:]
    oddiy = [a for a in args if not a.startswith("-")]
    manzil = bayroq_qiymati(args, {"-t", "--target-directory"})
    if nom in ("rm", "unlink", "shred"):
        return [(a, True) for a in oddiy]
    if nom in ("tee", "truncate", "touch", "mkdir") or joyida_tahrirmi(nom, args):
        return [(a, False) for a in oddiy]
    if nom == "mv":
        return [(a, True) for a in oddiy]
    if nom in ("cp", "install", "ln", "rsync", "scp"):
        return [(manzil or oddiy[-1], False)] if (manzil or oddiy) else []
    if nom == "dd":
        return [(a[3:], False) for a in args if a.startswith("of=")]
    if nom in ("curl", "wget"):
        return [(y, False) for y in yuklab_olish_manzillari(nom, args)]
    return []


def yuklab_olish_manzillari(nom, args):
    """curl/wget yozadigan fayllar: `curl -o F` (`-fsSLo F` ham), `curl -O` va `wget` da URL nomi
    joriy papkada, `wget -O F`, `wget -P PAPKA`."""
    urllar = [a for a in args if re.match(r"^[a-z][a-z0-9+.-]*://", a)]
    url_nomlari = [os.path.basename(u.split("?", 1)[0].rstrip("/")) or "index.html" for u in urllar]
    chiqish = ("-o", "--output") if nom == "curl" else ("-O", "--output-document")
    natija, i = [], 0
    while i < len(args):
        a = args[i]
        kalit, teng, qiymat = a.partition("=")
        if teng and kalit == chiqish[1]:
            natija.append(qiymat)
        elif a in chiqish or (nom == "curl" and re.match(r"^-[a-zA-Z]*o$", a)):
            natija += args[i + 1:i + 2]
            i += 1
        elif nom == "wget" and (a in ("-P", "--directory-prefix") or kalit == "--directory-prefix"):
            papka = qiymat if teng else (args[i + 1] if i + 1 < len(args) else "")
            natija += [os.path.join(papka, n) for n in url_nomlari]
        elif nom == "curl" and (a in ("-O", "--remote-name") or re.match(r"^-[a-zA-Z]*O[a-zA-Z]*$", a)):
            natija += url_nomlari
        i += 1
    if nom == "wget" and not natija:
        natija = url_nomlari
    return natija


def git_clone_manzili(argv, cwd):
    """`git clone URL [PAPKA]` yaratadigan papka (`-C` ga nisbatan); PAPKA bo'lmasa URL nomidan."""
    qism = git_qismlari(argv, cwd)
    if qism is None or qism[1] != "clone":
        return None
    gdir, _, args = qism
    pos, i = [], 0
    while i < len(args):
        if args[i] == "--":
            pos += args[i + 1:]
            break
        if args[i] in GIT_CLONE_ARGLI:
            i += 2
            continue
        if not args[i].startswith("-"):
            pos.append(args[i])
        i += 1
    if not pos:
        return None
    if len(pos) >= 2:
        return os.path.normpath(os.path.join(gdir, yol_och(pos[1])))
    nom = os.path.basename(pos[0].rstrip("/")).rsplit(":", 1)[-1].removesuffix(".git")
    return os.path.normpath(os.path.join(gdir, nom))


def bash_yozish_sababi(argv, cwd):
    """Buyruq yozish taqiqlangan joyga yozsa: (yo'l, sabab), bo'lmasa None."""
    for yol, ochiradi in yozish_nomzodlari(argv):
        for b in brace_kengaytir(yol):
            sabab = yozish_taqiqlimi(os.path.normpath(os.path.join(cwd, yol_och(b))),
                                     ochiradi)
            if sabab:
                return b, sabab
    klon = git_clone_manzili(argv, cwd)
    sabab = yozish_taqiqlimi(klon) if klon else None
    return (klon, sabab) if sabab else None


def git_muhit_sababi(tayinlashlar):
    """`VAR=qiymat` lar ichida git'ning xavfli muhit o'zgaruvchisi bo'lsa, bloklash matni.
    GIT_MUHIT_XAVFSIZ dagi qiymatlar (`GIT_EDITOR=true`, `GIT_PAGER=cat`) ochiq."""
    for t in tayinlashlar:
        m = GIT_MUHIT_RE.match(t)
        if m and m.group(2) not in GIT_MUHIT_XAVFSIZ.get(m.group(1), ()):
            return GIT_MUHIT_XABAR.format(m.group(1))
    return None


def tizim_skripti(argv, cwd):
    """Buyruq claude-tizim'ning ornatish.sh yoki zaxira.sh skriptini ishga tushirsa, uning yo'li:
    `bash ornatish.sh --dry-run`, `./zaxira.sh`, `source zaxira.sh`, to'liq yo'l bilan ham."""
    nom = os.path.basename(argv[0])
    if nom in SHELLAR:
        nomzod = None if shell_skripti(argv) else next(
            (a for a in argv[1:] if not a.startswith("-")), None)
    elif nom in ("source", "."):
        nomzod = argv[1] if len(argv) > 1 else None
    else:
        nomzod = argv[0]
    if not nomzod:
        return None
    r = os.path.realpath(os.path.join(cwd, yol_och(nomzod)))
    return nomzod if r in {os.path.join(TIZIM, s) for s in TIZIM_SKRIPTLAR} else None


def git_oqishmi(sub, args):
    """git subbuyrug'i repo'ni o'zgartirmaydimi (tizim_git_sababi uchun). `remote`: faqat ro'yxat,
    `show` va `get-url`. `branch`: faqat ro'yxat; `-u`, `-m`, `-d`, `-f` va yaratish yopiq."""
    if sub == "remote":
        pos = [a for a in args if not a.startswith("-")]
        return not pos or pos[0] in GIT_REMOTE_OQISH
    if sub != "branch":
        return sub in GIT_OQISH_SUBLAR
    harflar, uzunlar, pos, i = set(), set(), [], 0
    while i < len(args):
        a = args[i]
        if a == "--":
            pos += args[i + 1:]
            break
        if a.startswith("--"):
            uzunlar.add(a.split("=", 1)[0])
            if a in GIT_BRANCH_ARGLI:
                i += 1  # `--sort -committerdate`: qiymat bayroq emas
        elif a.startswith("-") and len(a) > 1:
            harflar.update(a[1:])
        else:
            pos.append(a)
        i += 1
    if not (harflar <= GIT_BRANCH_OQISH_HARFLAR and uzunlar <= GIT_BRANCH_OQISH_UZUN):
        return False
    return not pos or bool(harflar & set("lar") or uzunlar & GIT_BRANCH_ROYXAT)


def tizim_git_sababi(argv, cwd):
    """Boshqa loyiha sessiyasidan claude-tizim repo'sida ishchi daraxtni yoki remote/upstream'ni
    o'zgartiradigan git buyrug'i (`git -C ~/projects/claude-tizim checkout X`, `cd ... && git stash
    pop`, `remote set-url`, `branch -u`): bloklash matni. O'qish shakllari: git_oqishmi."""
    qism = git_qismlari(argv, cwd)
    if qism is None or git_oqishmi(qism[1], qism[2]) or tizim_sessiyasimi():
        return None
    gdir, sub, _ = qism
    if not ichidami(os.path.realpath(gdir), TIZIM):
        return None
    sabab = (f"boshqa loyiha sessiyasidan claude-tizim repo'sida `git {sub}` (jonli fayllar faqat "
             "claude-tizim sessiyasidan o'zgartiriladi)")
    return GIT_XAVFLI_XABAR.format(sabab, shlex.join(argv), gdir)


def env_yozish(argv):
    """Bash buyrug'i .env faylga yozsa yoki uni o'chirsa, fayl nomini qaytaradi."""
    nom = os.path.basename(argv[0])
    args = argv[1:]
    oddiy = [a for a in args if not a.startswith("-")]
    if nom in ("tee", "rm", "unlink", "truncate", "shred", "touch"):
        nomzodlar = oddiy
    elif joyida_tahrirmi(nom, args):
        nomzodlar = oddiy
    elif nom in ("cp", "mv", "install", "ln", "rsync", "scp"):
        nomzodlar = oddiy[-1:]
    elif nom == "dd":
        nomzodlar = [a[3:] for a in args if a.startswith("of=")]
    elif nom == "git" and oddiy[:1] == ["rm"] and "--cached" in args:
        return None  # `git rm --cached .env`: faqat indeksdan, fayl joyida qoladi
    elif nom == "git" and any(a in ("checkout", "restore", "rm", "mv") for a in oddiy[:1]):
        nomzodlar = oddiy[1:]
    elif nom == "find" and "-delete" in args:
        _, naqshlar, _, _ = find_qismlari(argv)
        return next((n for b, n in naqshlar if find_naqsh_maxfiymi(b, n)), None)
    else:
        return None
    for a in nomzodlar:
        if any(env_faylmi(b) for b in brace_kengaytir(a)):
            return a
    return None


def shell_skripti(argv):
    """`bash -c '...'` dagi skript matnini qaytaradi."""
    for i, a in enumerate(argv[1:], start=1):
        if re.match(r"^-[a-zA-Z]*c[a-zA-Z]*$", a) and i + 1 < len(argv):
            return argv[i + 1]
    return None


def git_qismlari(argv, cwd):
    """git buyrug'idan (repo papkasi, subbuyruq, argumentlar) ni ajratadi; git bo'lmasa None."""
    if os.path.basename(argv[0]) != "git":
        return None
    gdir, i = cwd, 1
    while i < len(argv) and argv[i].startswith("-"):
        if argv[i] == "-C" and i + 1 < len(argv):
            gdir = os.path.join(gdir, yol_och(argv[i + 1]))
            i += 2
        elif argv[i] in ("-c", "--git-dir", "--work-tree", "--namespace") and i + 1 < len(argv):
            i += 2
        else:
            i += 1
    if i >= len(argv):
        return None
    return gdir, argv[i], argv[i + 1:]


def git_sozlamasi(argv):
    """`git -c KALIT=..` dagi ruxsat etilmagan birinchi kalit, `--config-env` yoki `--exec-path=`;
    bo'lmasa None. Ular subbuyruqdan oldin keladi."""
    i = 1
    while i < len(argv) and argv[i].startswith("-"):
        a = argv[i]
        if a == "-c" and i + 1 < len(argv):
            kalit = argv[i + 1].split("=", 1)[0].lower()
            if not GIT_C_RUXSAT.match(kalit):
                return kalit
            i += 2
        elif a.startswith(("--config-env", "--exec-path=")):
            return a.split("=", 1)[0]
        elif a in ("-C", "--git-dir", "--work-tree", "--namespace") and i + 1 < len(argv):
            i += 2
        else:
            i += 1
    return None


def git_yonaltirish(argv):
    """Subbuyruqdan oldingi `--git-dir` yoki `--work-tree` (`=` bilan ham) nomi, bo'lmasa None.
    Ular GIT_DIR va GIT_WORK_TREE muhit o'zgaruvchilari kabi bloklanadi (A-004)."""
    i = 1
    while i < len(argv) and argv[i].startswith("-"):
        nom = argv[i].split("=", 1)[0]
        if nom in ("--git-dir", "--work-tree"):
            return nom
        i += 2 if argv[i] in ("-C", "-c", "--namespace") else 1
    return None


def git_config_yozadimi(args):
    """`git config` sozlamani o'zgartiradimi: `KALIT QIYMAT`, set/unset/edit, --add, --unset, -e ...
    O'qish (`--get`, `--list`, `get`, qiymatsiz `KALIT`) ochiq."""
    if any(a.split("=", 1)[0] in GIT_CONFIG_YOZISH for a in args):
        return True
    if any(a.split("=", 1)[0] in GIT_CONFIG_OQISH for a in args):
        return False
    pos, i = [], 0
    while i < len(args):
        if args[i] in GIT_CONFIG_ARGLI:
            i += 2
            continue
        if not args[i].startswith("-"):
            pos.append(args[i])
        i += 1
    if pos[:1] in (["get"], ["list"]):
        return False
    return pos[:1] in (["set"], ["unset"], ["edit"], ["rename-section"], ["remove-section"]) \
        or len(pos) >= 2


def bayroq_qiymati(args, bayroqlar):
    """`-b X` yoki `--orphan=X` dagi X (bayroqlar to'plamidan birinchisi), bo'lmasa None."""
    for i, a in enumerate(args):
        kalit, teng, qiymat = a.partition("=")
        if teng and kalit in bayroqlar:
            return qiymat
        if a in bayroqlar and i + 1 < len(args):
            return args[i + 1]
    return None


def repo_kaliti(gdir):
    r = git(gdir, "rev-parse", "--show-toplevel")
    return r.stdout.strip() if r is not None and r.returncode == 0 else os.path.normpath(gdir)


def branch_bormi(gdir, nom):
    r = git(gdir, "show-ref", "--verify", "--quiet", f"refs/heads/{nom}")
    return r is not None and r.returncode == 0


def branch_yangila(argv, cwd):
    """`git switch X`, `git checkout X`, `-b/-c X` dan keyingi branch'ni BRANCHLAR ga yozadi:
    `git switch main && git merge feat/x` dagi merge main'ga ekani shunda ko'rinadi. Branch
    aniq bo'lmasa (fayl checkout, commit hash), joriy branch o'zgarmagan hisoblanadi."""
    qism = git_qismlari(argv, cwd)
    if qism is None or qism[1] not in ("switch", "checkout"):
        return
    gdir, sub, args = qism
    if sub == "checkout" and "--" in args:
        return  # `git checkout [REV] -- fayl`
    yaratish = {"-b", "-B", "--orphan"} if sub == "checkout" else {
        "-c", "-C", "--create", "--force-create", "--orphan"}
    yangi = bayroq_qiymati(args, yaratish)
    if yangi is None:
        pos = [a for a in args if not a.startswith("-")]
        if "--detach" in args:
            yangi = ""
        elif "-" in args:  # oldingi branch
            r = git(gdir, "rev-parse", "--abbrev-ref", "@{-1}")
            if r is None or r.returncode != 0:
                return
            yangi = r.stdout.strip()
        elif pos and (pos[0] in ASOSIY_BRANCHLAR or branch_bormi(gdir, pos[0])):
            yangi = pos[0]
        else:
            return
    BRANCHLAR[repo_kaliti(gdir)] = yangi


def git_main(argv, cwd):
    """main/master da commit, merge, rebase va boshqa yozish amallari (push: git_xavfli).

    Joriy branch: shu buyruqda oldin `git switch/checkout` bo'lsa, BRANCHLAR dan.
    """
    qism = git_qismlari(argv, cwd)
    if qism is None:
        return None
    gdir, sub, args = qism
    if any(a in ("-h", "--help", "--abort", "--quit") for a in xabarsiz(sub, args)):
        return None
    if sub in GIT_YOZISH:
        branch = BRANCHLAR.get(repo_kaliti(gdir)) if BRANCHLAR else None
        if branch is None:
            branch = joriy_branch(gdir)
        if branch in ASOSIY_BRANCHLAR:
            if sub == "commit" and not commit_bormi(gdir):
                return None  # yangi repodagi birinchi commit
            return MAIN_XABAR.format(branch, sub, shlex.join(argv), gdir)
    return None


def qisqa_harflar(args):
    """`-df`, `-xdf` kabi qisqa bayroqlardagi harflar (`--` dan keyingisi hisobga olinmaydi)."""
    harflar = set()
    for a in args:
        if a == "--":
            break
        if a.startswith("-") and not a.startswith("--") and len(a) > 1:
            harflar.update(a[1:])
    return harflar


def asosiy_rebase(args):
    """`git rebase <upstream> main`, `--onto X Y main` yoki `--root main`: main qayta yoziladi."""
    pos, i = [], 0
    while i < len(args):
        if args[i] in REBASE_ARGLI:
            i += 2
            continue
        if not args[i].startswith("-"):
            pos.append(args[i].removeprefix("refs/heads/"))
        i += 1
    branch = pos[0:1] if "--root" in args else pos[1:2]
    return bool(branch) and branch[0] in ASOSIY_BRANCHLAR


def git_xavfli(argv, cwd):
    """Claude bajarmaydigan git buyrug'i bo'lsa, bloklash matnini qaytaradi.

    Har qanday push, reset --hard, branch -D, clean -f (-n siz), main/master ni nomi bilan
    rebase qilish, filter-branch, update-ref -d. Joriy branch main bo'lganda rebase: git_main.
    """
    qism = git_qismlari(argv, cwd)
    if qism is None:
        return None
    gdir, sub, args = qism
    bayroq = git_yonaltirish(argv)
    if bayroq:
        sabab = (f"`git {bayroq}` (GIT_DIR/GIT_WORK_TREE kabi buyruqni hook kuzatmaydigan repo "
                 "yoki ishchi daraxtga yo'naltiradi; o'rniga `git -C <papka>`)")
        return GIT_XAVFLI_XABAR.format(sabab, shlex.join(argv), gdir)
    kalit = git_sozlamasi(argv)
    if kalit:
        sabab = (f"`git {kalit}` (alias va shu kabi sozlama buyruq bajarishi yoki fayl o'qishi "
                 "mumkin)")
        return GIT_XAVFLI_XABAR.format(sabab, shlex.join(argv), gdir)
    if sub not in GIT_XAVFLI:
        return None
    harflar = qisqa_harflar(args)
    uzun_args = [a for a in args if a.startswith("--") and a != "--"]
    pos = [a for a in args if not a.startswith("-")]

    def uzun(toliq):
        return any(uzun_mos(a, toliq) for a in uzun_args)

    def asosiymi(nom):
        return nom is not None and nom.removeprefix("refs/heads/") in ASOSIY_BRANCHLAR

    majburiy = "f" in harflar or uzun("--force")
    yoqoladi = "(commit qilinmagan o'zgarishlar qaytmas yo'qoladi)"
    # `git branch` majburan yozadigan branch: -M/-C (yoki -m/-c -f) da oxirgisi, -f da birinchisi.
    if "M" in harflar or "C" in harflar or (majburiy and (
            {"m", "c"} & harflar or uzun("--move") or uzun("--copy"))):
        branch_nishon = pos[-1] if pos else None
    else:
        branch_nishon = pos[0] if majburiy and pos else None
    sabab = None
    if sub == "push":
        sabab = "`git push` (har qanday shakli, force push ham)"
    elif sub == "reset" and uzun("--hard"):
        sabab = "`git reset --hard` (commit qilinmagan o'zgarishlar qaytmas yo'qoladi)"
    elif sub == "branch" and ("D" in harflar or (
            ("d" in harflar or uzun("--delete")) and ("f" in harflar or uzun("--force")))):
        sabab = "`git branch -D` (merge qilinmagan branch majburan o'chiriladi)"
    elif sub == "branch" and asosiymi(branch_nishon):
        sabab = "`git branch -f/-M/-C` bilan `main`/`master` ni qayta yozish"
    elif sub == "restore" and BUTUN_DARAXT.intersection(pos) and (
            "W" in harflar or uzun("--worktree") or not ("S" in harflar or uzun("--staged"))):
        sabab = f"`git restore .` {yoqoladi}"
    elif sub in ("checkout", "switch") and (majburiy or uzun("--discard-changes")):
        sabab = f"`git {sub} -f` {yoqoladi}"
    elif sub == "checkout" and BUTUN_DARAXT.intersection(pos):
        sabab = f"`git checkout -- .` {yoqoladi}"
    elif sub in ("checkout", "switch") and asosiymi(
            bayroq_qiymati(args, {"-B"} if sub == "checkout" else {"-C", "--force-create"})):
        sabab = f"`git {sub} -B/-C main` (`main`/`master` qayta yaratiladi)"
    elif sub == "config" and git_config_yozadimi(args):
        sabab = ("`git config` bilan sozlamani o'zgartirish (umumiy/git.md, 5: git sozlamasini "
                 "foydalanuvchi o'zgartiradi)")
    elif sub == "stash" and pos[:1] in (["drop"], ["clear"]):
        sabab = f"`git stash {pos[0]}` (saqlangan o'zgarishlar qaytmas o'chiriladi)"
    elif sub == "clean" and ("f" in harflar or uzun("--force")) \
            and not ("n" in harflar or uzun("--dry-run")):
        sabab = "`git clean -f` (kuzatilmagan fayllar qaytmas o'chiriladi)"
    elif sub == "rebase" and asosiy_rebase(args):
        sabab = "`main`/`master` ustida `git rebase`"
    elif sub == "filter-branch":
        sabab = "`git filter-branch` (tarix qayta yoziladi)"
    elif sub == "filter-repo" and not {"--version", "-h", "--help"} & set(args):
        sabab = ("`git filter-repo` (tarix qayta yoziladi; `.env` tarixini tozalash tartibi: "
                 "/git-yordam, env-tarix.md)")
    elif sub == "update-ref" and "d" in harflar:
        sabab = "`git update-ref -d` (ref o'chiriladi)"
    elif sub == "update-ref" and asosiymi((pos[:1] or [None])[0]):
        sabab = "`git update-ref refs/heads/main` (`main`/`master` qayta yoziladi)"
    return GIT_XAVFLI_XABAR.format(sabab, shlex.join(argv), gdir) if sabab else None


def maxfiy_tekshiruv(gdir, addlar, commit_args):
    """maxfiy-tekshir.py ni faqat shu yerda, `git commit` ko'rilganda yuklaydi."""
    if any(a in ("-h", "--help", "--dry-run") for a in xabarsiz("commit", commit_args)):
        return None
    yol = os.path.join(os.path.dirname(os.path.abspath(__file__)), "maxfiy-tekshir.py")
    sys.dont_write_bytecode = True  # hooks/ da __pycache__ qolmasin
    try:
        spec = importlib.util.spec_from_file_location("maxfiy_tekshir", yol)
        modul = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(modul)
        if BOSHLANISH is not None:
            modul.MUDDAT = BOSHLANISH + MAXFIY_MUDDATI
        return modul.hook_xabari(gdir, addlar, commit_args)
    except Exception as xato:  # himoya jimgina o'chmasin: commit bloklanadi
        return MAXFIY_XATO.format(f"{type(xato).__name__}: {xato}")


def git_commit_maxfiy(argv, cwd, addlar):
    """`git add` larni yig'adi; `git commit` da maxfiy ma'lumot tekshiruvini ishga tushiradi."""
    qism = git_qismlari(argv, cwd)
    if qism is None:
        return None
    gdir, sub, args = qism
    if sub == "add":
        addlar.append((gdir, args))
    elif sub == "commit":
        return maxfiy_tekshiruv(gdir, addlar, args)
    return None


def zaxira_tekshiruv(qator):
    """Qo'shtirnoqlar yopilmagan buyruq uchun oddiy regex tekshiruvi."""
    for m in re.finditer(r"(?:^|[\s;&|(`'\"])(?:[\w./-]*/)?rm((?:\s+-[-\w]+)+)", qator):
        if rm_rf(["rm", *m.group(1).split()]):
            return RM_XABAR
    for m in re.finditer(r">>?\|?\s*['\"]?([^\s'\";&|<>]+)", qator):
        if env_faylmi(m.group(1)):
            return ENV_XABAR.format(m.group(1))
    sozlar = re.findall(r"[^\s'\";&|<>()`]+", qator)
    if any(os.path.basename(s) in OQUVCHILAR | NAQSHLI for s in sozlar):
        for s in sozlar:
            if maxfiy_faylmi(s, "/"):
                return OQISH_XABAR.format(s)
    return None


def cd_manzili(args, cwd, eski_cwd):
    """`cd` dan keyingi papka, bash kabi (A-002): `-L`, `-P`, `-e`, `-@` va `--` o'tkaziladi,
    argumentsiz `cd` HOME ga o'tadi, `cd -` shu buyruqdagi oldingi papkaga. Oldingi papka
    noma'lum bo'lsa (sessiyaning OLDPWD si), TekshiribBolmadi."""
    i = 0
    while i < len(args) and re.fullmatch(r"-[LPe@]+", args[i]):
        i += 1
    if args[i:i + 1] == ["--"]:
        i += 1
    if i >= len(args):
        return os.path.expanduser("~")
    if args[i] == "-":
        if eski_cwd is None:
            raise TekshiribBolmadi("`cd -`: oldingi papka (OLDPWD) noma'lum, papkani nomi bilan yoz")
        return eski_cwd
    return os.path.join(cwd, yol_och(args[i]))


def bash_tekshir(buyruq, cwd, chuqurlik=0, addlar=None):
    if chuqurlik > CHUQURLIK_CHEGARASI:
        raise TekshiribBolmadi(f"buyruq {CHUQURLIK_CHEGARASI} qavatdan chuqur ichma-ich "
                               "(bash -c, eval, $(...), heredoc)")
    vaqt_tekshir()
    if addlar is None:
        addlar = []  # shu buyruqdagi `git add` lar: [(papka, argumentlar)]
    eski_cwd = None  # `cd -` uchun: shu buyruqdagi oldingi papka
    qatorlar, heredoclar = buyruq_qismlari(buyruq)
    for qator in qatorlar:
        sabab = ichki_tekshir(qator, cwd, chuqurlik, addlar)
        if sabab:
            return sabab
        try:
            segs = segmentlar(qator)
        except ValueError:
            sabab = zaxira_tekshiruv(qator)
            if sabab:
                return sabab
            continue
        oldingi = None  # quvurdagi oldingi buyruq (o'ramlarsiz)
        for k, (argv, redir, kirish, quvurdan, _, herestr) in enumerate(segs):
            vaqt_tekshir()
            for matn in herestr:
                sabab = stdin_matni_tekshir(matn, stdin_oluvchilar(segs, k), cwd, chuqurlik, addlar)
                if sabab:
                    return sabab
            for manzil in redir:
                if env_faylmi(manzil):
                    return ENV_XABAR.format(manzil)
                sabab = yozish_taqiqlimi(os.path.normpath(os.path.join(cwd, yol_och(manzil))))
                if sabab:
                    return HIMOYA_XABAR.format(manzil, sabab)
            for fayl in kirish:
                if maxfiy_faylmi(fayl, cwd):
                    return OQISH_XABAR.format(fayl)
            if argv and "{" in argv[0]:  # `{cat,.env}`, `{sudo,rm,-rf,x}`: bash so'zlarga bo'ladi
                argv = brace_sozlar(argv)
            oram = oramni_ochish(argv)
            sabab = git_muhit_sababi(oram.muhit)  # GIT_DIR=x git ..., env GIT_PAGER=x ...
            if sabab:
                return sabab
            for fayl in oram.oqilgan:
                if maxfiy_faylmi(fayl, cwd):
                    return OQISH_XABAR.format(fayl)
            for skript in oram.skriptlar:
                sabab = bash_tekshir(skript, cwd, chuqurlik + 1, addlar)
                if sabab:
                    return sabab
            if quvurdan:
                sabab = quvur_tekshir(oldingi, oram, cwd, chuqurlik, addlar)
                if sabab:
                    return sabab
            argv = oldingi = oram.argv
            if not argv:
                continue
            if os.path.basename(argv[0]) == "git-filter-repo":  # alohida skript = `git filter-repo`
                argv = oldingi = ["git", "filter-repo", *argv[1:]]
            if "{" in argv[0]:  # `sudo {rm,-rf,x}`
                argv = oldingi = brace_sozlar(argv)
            # rm va git qoidalari uchun: `rm {-rf,x}`, `git {push,origin,main}` ham. Boshqa
            # tekshiruvlar tokenlarni o'zi kengaytiradi (xabardagi {a,b} pathspec bo'lib qolmasin).
            sozlar = brace_sozlar(argv) if any("{" in t for t in argv[1:]) else argv
            if oram.env_fayllar and chop_etadimi(argv):  # uv run --env-file .env printenv
                fayl = maxfiy_argument(oram.env_fayllar, cwd)
                if fayl:
                    return OQISH_XABAR.format(fayl)
            nom = os.path.basename(argv[0])
            if nom == "cd":
                cwd, eski_cwd = cd_manzili(argv[1:], cwd, eski_cwd), cwd
                continue
            if tizim_skripti(argv, cwd):
                return TIZIM_SKRIPT_XABAR.format(shlex.join(argv))
            if nom in EKSPORT_BUYRUQLARI:  # export GIT_PAGER=x, declare -x GIT_DIR=x
                sabab = git_muhit_sababi(a for a in argv[1:] if "=" in a)
                if sabab:
                    return sabab
            if nom in SHELLAR:
                skript = shell_skripti(argv)
                if skript:
                    sabab = bash_tekshir(skript, cwd, chuqurlik + 1, addlar)
                else:  # `bash -x .env`: maxfiy fayl skript sifatida bajariladi
                    fayl = maxfiy_argument([a for a in argv[1:] if not a.startswith("-")], cwd)
                    sabab = OQISH_XABAR.format(fayl) if fayl else None
                if sabab:
                    return sabab
                continue
            if nom == "eval":
                sabab = bash_tekshir(" ".join(argv[1:]), cwd, chuqurlik + 1, addlar)
                if sabab:
                    return sabab
                continue
            if rm_rf(sozlar):
                return RM_XABAR
            if nom in ("tizim", "_tizim_bajar") and sozlar[1:2] in (["saqla"], ["yangila"], ["zaxira"]):
                return TIZIM_XABAR.format(shlex.join(sozlar))
            if nom == "find":  # -exec/-ok ichidagi buyruq ham to'liq tekshiriladi (rm -rf, git ...)
                for ichki in find_qismlari(argv)[2]:
                    sabab = bash_tekshir(shlex.join(ichki), cwd, chuqurlik + 1, addlar) if ichki else None
                    if sabab:
                        return sabab
            fayl = env_yozish(argv)
            if fayl:
                return ENV_XABAR.format(fayl)
            yozish = bash_yozish_sababi(sozlar, cwd)
            if yozish:
                return HIMOYA_XABAR.format(*yozish)
            sabab = tizim_git_sababi(sozlar, cwd)
            if sabab:
                return sabab
            fayl = oqish_tekshir(argv, cwd)
            if fayl:
                return OQISH_XABAR.format(fayl)
            sabab = (git_xavfli(sozlar, cwd) or git_main(sozlar, cwd)
                     or git_commit_maxfiy(argv, cwd, addlar))
            if sabab:
                return sabab
            branch_yangila(sozlar, cwd)
    for sarlavha, qoshtirnoqli, matn in heredoclar:
        sabab = heredoc_tekshir(sarlavha, matn, cwd, chuqurlik, addlar)
        if not sabab and not qoshtirnoqli:  # <<EOF matnidagi $(...) bajariladi, <<'EOF' niki emas
            sabab = ichki_tekshir(matn, cwd, chuqurlik, addlar)
        if sabab:
            return sabab
    return None


def main():
    global BOSHLANISH, MUDDAT, SESSIYA_CWD
    BOSHLANISH = time.monotonic()
    MUDDAT = BOSHLANISH + TEKSHIRUV_MUDDATI
    try:
        data = json.load(sys.stdin)
    except (ValueError, OSError) as xato:
        raise TekshiribBolmadi(f"hook kirishi JSON emas ({xato})") from xato
    tool = data.get("tool_name", "")
    kirish = data.get("tool_input") or {}
    cwd = SESSIYA_CWD = data.get("cwd") or os.getcwd()
    sabab = None
    if tool in ("Edit", "Write", "NotebookEdit", "MultiEdit"):
        yol = kirish.get("file_path") or kirish.get("notebook_path") or ""
        if yol and env_faylmi(yol):
            sabab = ENV_XABAR.format(yol)
        elif yol and (tur := himoyalangan_yol(yol, cwd)):
            sabab = HIMOYA_XABAR.format(yol, tur)
    elif tool == "Bash":
        sabab = bash_tekshir(kirish.get("command") or "", cwd)
    elif tool in ("Read", "Grep"):
        # Read deny qoidalari faqat cwd ichini yopadi; hook istalgan papkadagi faylni tekshiradi.
        yollar = [kirish.get("file_path") or "", kirish.get("path") or "", kirish.get("glob") or ""]
        fayl = maxfiy_argument([y for y in yollar if y], cwd)
        if fayl:
            sabab = OQISH_XABAR.format(fayl)
    if sabab:
        print(sabab, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except SystemExit:
        raise
    except TekshiribBolmadi as xato:
        print(TEKSHIRIB_BOLMADI_XABAR.format(xato), file=sys.stderr)
        sys.exit(2)
    except Exception as xato:  # xatoda yopiq: himoya jimgina o'chmasin (RecursionError ham)
        print(HOOK_XATO_XABAR.format(f"{type(xato).__name__}: {xato}"), file=sys.stderr)
        sys.exit(2)
