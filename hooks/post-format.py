#!/usr/bin/env python3
"""PostToolUse hook: Edit/Write dan keyin faylni kengaytmasiga qarab formatlaydi va lint qiladi.

  .py                                  -> ruff format + ruff check --fix (F401 faqat xabar)
  .js .jsx .ts .tsx .mjs .cjs          -> prettier --write + eslint --fix
  .css .html                           -> prettier --write
  .php                                 -> php-cs-fixer fix + php -l
  .go                                  -> gofmt -w (faqat yuqori papkada go.mod bo'lsa)

Qoidalar:
  - Vosita o'rnatilmagan bo'lsa, hook jim o'tib ketadi.
  - Faylni qayta yozadigan vosita faqat loyiha uni "tanlagan" bo'lsa ishlaydi:
    loyihada vositaning config fayli bor yoki vosita loyihaning o'zida
    o'rnatilgan (node_modules/.bin, .venv/bin, vendor/bin). Shunda eski loyihadagi
    kod standart sozlamalar bilan butunlay qayta formatlanib ketmaydi.
    `php -l` faylni o'zgartirmaydi, shuning uchun php bo'lsa doim ishlaydi.
    Go'da `gofmt` til standarti: `go.mod` bor bo'lsa, loyiha uni "tanlagan" hisoblanadi.
  - Ishonch belgisi: loyiha ichidagi kod faqat `.git/config` da `tizim.formatter = ishonchli`
    bo'lsa bajariladi (foydalanuvchi o'zi: `git config tizim.formatter ishonchli`). Belgi clone
    bilan kelmaydi, Claude esa `.git/config` ga yoza olmaydi (pre-himoya). Belgisiz (begona,
    /qabul) loyihada `node_modules/.bin`, `.venv/bin`, `vendor/bin` dagi vositalar va prettier,
    eslint, php-cs-fixer ishlamaydi: ular repo'dagi config va plaginlarni kod sifatida yuklaydi.
    Belgisiz ham ishlaydi: global ruff (TOML config), gofmt, `php -l`.
  - Windows dasturlari (/mnt/... yo'llar) ishlatilmaydi.
  - Tuzatib bo'lmagan lint xatolari Claude'ga additionalContext bo'lib qaytadi
    (https://code.claude.com/docs/en/hooks). Hook ishni hech qachon to'xtatmaydi: har doim exit 0.

Ulanishi: ~/.claude/settings.json -> hooks.PostToolUse, matcher "Edit|Write".
"""

import json
import os
import shutil
import subprocess
import sys

OTKAZILADIGAN_PAPKALAR = {"node_modules", "vendor", ".venv", "venv", "dist", "build",
                          ".git", "__pycache__", ".next", "coverage"}
JS = {".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs"}
PRETTIER = JS | {".css", ".html"}
PRETTIER_CONFIG = [".prettierrc", ".prettierrc.json", ".prettierrc.json5", ".prettierrc.yaml",
                   ".prettierrc.yml", ".prettierrc.toml", ".prettierrc.js", ".prettierrc.cjs",
                   ".prettierrc.mjs", ".prettierrc.ts", "prettier.config.js",
                   "prettier.config.cjs", "prettier.config.mjs", "prettier.config.ts"]
ESLINT_CONFIG = ["eslint.config.js", "eslint.config.mjs", "eslint.config.cjs", "eslint.config.ts",
                 "eslint.config.mts", "eslint.config.cts", ".eslintrc", ".eslintrc.js",
                 ".eslintrc.cjs", ".eslintrc.json", ".eslintrc.yaml", ".eslintrc.yml"]
RUFF_CONFIG = ["ruff.toml", ".ruff.toml"]
PHPCS_CONFIG = [".php-cs-fixer.php", ".php-cs-fixer.dist.php"]
TIMEOUT = 30
MUHIT = {**os.environ, "NO_COLOR": "1", "FORCE_COLOR": "0"}
ISHONCH_KALITI, ISHONCH_QIYMATI = "tizim.formatter", "ishonchli"
ISHONCHSIZ_XABAR = (
    "post-format: loyihadagi formatter ishga tushirilmadi ({}): loyiha ishonchli deb belgilanmagan, "
    "repo ichidagi vosita va config'lar kod sifatida bajarilardi. Bu foydalanuvchining o'z loyihasi "
    "bo'lsa, u o'zi bajaradi: `git config tizim.formatter ishonchli` (Claude .git/config ga yozmaydi). "
    "Begona (/qabul) loyihada kod ko'rib chiqilmaguncha belgi qo'yilmaydi."
)


def ota_papkalar(boshlanish):
    """Fayl papkasidan yuqoriga: git ildizigacha, u bo'lmasa home papkagacha."""
    uy = os.path.expanduser("~")
    d = os.path.abspath(boshlanish)
    while True:
        yield d
        if os.path.exists(os.path.join(d, ".git")) or d in (uy, "/"):  # worktree, submodule: .git fayl
            return
        ota = os.path.dirname(d)
        if ota == d:
            return
        d = ota


def lokal_vosita(nom, ichki_papkalar, papkalar):
    for d in papkalar:
        for ichki in ichki_papkalar:
            p = os.path.join(d, ichki, nom)
            if os.path.isfile(p) and os.access(p, os.X_OK):
                return p
    return None


def global_vosita(nom):
    p = shutil.which(nom)
    if p and not os.path.realpath(p).startswith("/mnt/"):
        return p
    return None


def config_papkasi(nomlar, papkalar, package_kalit=None, pyproject_bolim=None):
    """Config topilgan papkani qaytaradi, topilmasa None."""
    for d in papkalar:
        if any(os.path.isfile(os.path.join(d, n)) for n in nomlar):
            return d
        if package_kalit:
            try:
                with open(os.path.join(d, "package.json"), encoding="utf-8") as f:
                    if package_kalit in json.load(f):
                        return d
            except (OSError, ValueError):
                pass
        if pyproject_bolim:
            try:
                with open(os.path.join(d, "pyproject.toml"), encoding="utf-8") as f:
                    if pyproject_bolim in f.read():
                        return d
            except OSError:
                pass
    return None


def ishonchli_loyihami(papka):
    """Loyiha `.git/config` ida `tizim.formatter = ishonchli` bo'lsa True (global sozlama hisobga olinmaydi).
    `safe.bareRepository=explicit`: repo ichiga commit qilingan "bare repo" papkasi (o'z `config`i
    bilan) repo deb topilmaydi, git xato beradi va belgi yo'q hisoblanadi (A-010)."""
    git = global_vosita("git")
    if not git:
        return False
    r = ishga_tushir([git, "-c", "safe.bareRepository=explicit", "-C", papka, "config", "--local",
                      "--get", ISHONCH_KALITI], papka)
    return r is not None and r.returncode == 0 and r.stdout.strip() == ISHONCH_QIYMATI


def ishga_tushir(buyruq, cwd):
    try:
        return subprocess.run(buyruq, cwd=cwd, capture_output=True, text=True,
                              timeout=TIMEOUT, env=MUHIT)
    except (OSError, subprocess.SubprocessError):
        return None


def qisqartir(matn, chegara=1500):
    matn = matn.strip()
    return matn if len(matn) <= chegara else matn[:chegara] + "\n... (qisqartirildi)"


def python_fayl(yol, papkalar, xabarlar, ishonch, otkazildi):
    lokal = lokal_vosita("ruff", [".venv/bin", "venv/bin"], papkalar)
    if lokal and not ishonch:
        otkazildi.append(lokal)
        lokal = None
    cfg = config_papkasi(RUFF_CONFIG, papkalar, pyproject_bolim="[tool.ruff")
    ruff = lokal or (global_vosita("ruff") if cfg else None)
    if not ruff:
        return
    cwd = cfg or os.path.dirname(yol)
    ishga_tushir([ruff, "format", yol], cwd)
    # F401 tuzatilmaydi, faqat xabar: import va uni ishlatadigan kod alohida Edit'da qo'shilsa,
    # oradagi --fix yangi importni o'chirib yuboradi.
    r = ishga_tushir([ruff, "check", "--fix", "--unfixable", "F401", "--output-format", "concise", yol],
                     cwd)
    if r is not None and r.returncode == 1 and r.stdout.strip():
        xabarlar.append("ruff check:\n" + qisqartir(r.stdout))


def js_fayl(yol, kengaytma, papkalar, xabarlar, ishonch, otkazildi):
    if not ishonch:
        # prettier va eslint repo'dagi config (.js) va plaginlarni yuklaydi: bu repo kodi.
        lokal = lokal_vosita("prettier", ["node_modules/.bin"], papkalar)
        if lokal or config_papkasi(PRETTIER_CONFIG + ESLINT_CONFIG, papkalar,
                                   package_kalit="prettier"):
            otkazildi.append(lokal or "prettier/eslint config")
        return
    lokal = lokal_vosita("prettier", ["node_modules/.bin"], papkalar)
    cfg = config_papkasi(PRETTIER_CONFIG, papkalar, package_kalit="prettier")
    prettier = lokal or (global_vosita("prettier") if cfg else None)
    if prettier:
        r = ishga_tushir([prettier, "--write", yol], cfg or os.path.dirname(yol))
        if r is not None and r.returncode == 2 and r.stderr.strip():
            xabarlar.append("prettier (sintaksis xatosi):\n" + qisqartir(r.stderr))
    if kengaytma not in JS:
        return
    cfg = config_papkasi(ESLINT_CONFIG, papkalar, package_kalit="eslintConfig")
    if not cfg:
        return  # eslint config'siz ishlamaydi
    eslint = lokal_vosita("eslint", ["node_modules/.bin"], papkalar) or global_vosita("eslint")
    if not eslint:
        return
    r = ishga_tushir([eslint, "--fix", "--format", "json", yol], cfg)
    if r is None or r.returncode != 1:
        return  # 0 = toza; 2 = eslint'ning o'z xatosi (plagin yo'q va h.k.) -> jim
    try:
        natija = json.loads(r.stdout)
    except ValueError:
        return
    qatorlar = [f"{m.get('line', '?')}:{m.get('column', '?')} {m.get('ruleId') or ''} {m.get('message', '')}"
                for fayl in natija for m in fayl.get("messages", [])]
    if qatorlar:
        xabarlar.append("eslint:\n" + qisqartir("\n".join(qatorlar)))


def php_fayl(yol, papkalar, xabarlar, ishonch, otkazildi):
    lokal = lokal_vosita("php-cs-fixer", ["vendor/bin"], papkalar)
    cfg = config_papkasi(PHPCS_CONFIG, papkalar)
    fixer = lokal or (global_vosita("php-cs-fixer") if cfg else None)
    if fixer and not ishonch:  # .php-cs-fixer.php config'i PHP kodi
        otkazildi.append(fixer)
        fixer = None
    if fixer:
        ishga_tushir([fixer, "fix", "--quiet", yol], cfg or os.path.dirname(yol))
    php = global_vosita("php")
    if php:
        r = ishga_tushir([php, "-l", yol], os.path.dirname(yol))
        if r is not None and r.returncode != 0:
            xabarlar.append("php -l:\n" + qisqartir(r.stdout + r.stderr))


def go_fayl(yol, papkalar, xabarlar):
    if not config_papkasi(["go.mod"], papkalar):
        return  # Go moduli emas
    gofmt = global_vosita("gofmt")
    if not gofmt:
        return
    r = ishga_tushir([gofmt, "-w", yol], os.path.dirname(yol))
    if r is not None and r.returncode != 0 and r.stderr.strip():
        xabarlar.append("gofmt (sintaksis xatosi):\n" + qisqartir(r.stderr))


def main():
    try:
        data = json.load(sys.stdin)
    except (ValueError, OSError):
        return 0
    yol = (data.get("tool_input") or {}).get("file_path") or ""
    if not yol or not os.path.isfile(yol) or os.path.getsize(yol) > 1_000_000:
        return 0
    if OTKAZILADIGAN_PAPKALAR & set(os.path.normpath(yol).split(os.sep)):
        return 0
    kengaytma = os.path.splitext(yol)[1].lower()
    papkalar = list(ota_papkalar(os.path.dirname(yol)))
    xabarlar, otkazildi = [], []
    kod_yuklashi_mumkin = kengaytma in (".py", ".php") or kengaytma in PRETTIER
    ishonch = kod_yuklashi_mumkin and ishonchli_loyihami(os.path.dirname(yol))
    if kengaytma == ".py":
        python_fayl(yol, papkalar, xabarlar, ishonch, otkazildi)
    elif kengaytma in PRETTIER:
        js_fayl(yol, kengaytma, papkalar, xabarlar, ishonch, otkazildi)
    elif kengaytma == ".php":
        php_fayl(yol, papkalar, xabarlar, ishonch, otkazildi)
    elif kengaytma == ".go":
        go_fayl(yol, papkalar, xabarlar)
    qismlar = []
    if xabarlar:
        qismlar.append(f"Lint natijasi (post-format hook), {yol} faylida tuzatilmagan xatolar bor:\n"
                       + "\n\n".join(xabarlar))
    if otkazildi:
        qismlar.append(ISHONCHSIZ_XABAR.format(", ".join(otkazildi)))
    if qismlar:
        matn = "\n\n".join(qismlar)
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "PostToolUse",
                                                 "additionalContext": matn}}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    try:
        main()
    except Exception:  # formatlash hook'i hech qachon ishni buzmasin
        pass
    sys.exit(0)
