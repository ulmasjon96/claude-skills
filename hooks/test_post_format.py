#!/usr/bin/env python3
"""post-format.py testi (faqat Python stdlib): begona loyiha kodi ishonch belgisisiz bajarilmaydi.

Vaqtinchalik loyihada `node_modules/.bin`, `.venv/bin`, `vendor/bin` va PATH'dagi global vositalar
o'rnida soxta skriptlar turadi: ular faqat ishga tushganini belgi fayl bilan bildiradi. Hook'ka
PostToolUse JSON beriladi va qaysi skript ishga tushgani tekshiriladi. Haqiqiy formatter,
~/.claude va git sozlamalariga tegmaydi.

Ishonch belgisi: loyihaning `.git/config` idagi `tizim.formatter = ishonchli`. Uni foydalanuvchi
o'zi qo'yadi (`git config tizim.formatter ishonchli`), clone bilan kelmaydi.

Ishga tushirish (repo ildizidan):
  python3 hooks/test_post_format.py        # `tizim tekshir` ham shuni chaqiradi
  python3 hooks/test_post_format.py -v     # har bir holat

Exit kodi: 0 bo'lsa, hammasi o'tdi. 1 bo'lsa, kamida bitta holat yiqildi.
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.dont_write_bytecode = True

HOOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "post-format.py")


class PostFormat(unittest.TestCase):
    def setUp(self):
        if not shutil.which("git"):
            self.skipTest("git topilmadi")
        self.tmp = tempfile.mkdtemp(prefix="post-format-sinov-")
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.loyiha = os.path.join(self.tmp, "loyiha")
        self.belgilar = os.path.join(self.tmp, "belgilar")
        self.global_bin = os.path.join(self.tmp, "bin")
        for p in (self.loyiha, self.belgilar, self.global_bin):
            os.makedirs(p)
        self.muhit = {"PATH": f"{self.global_bin}:{os.environ.get('PATH', '/usr/bin:/bin')}",
                      "HOME": self.tmp, "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull}
        self.git("init", "-q")

    def git(self, *args):
        subprocess.run(["git", "-C", self.loyiha, *args], check=True, capture_output=True,
                       env=self.muhit, timeout=20)

    def soxta(self, papka, nom, belgi):
        """Ishga tushsa `belgilar/<belgi>` faylini yaratadigan soxta vosita."""
        os.makedirs(papka, exist_ok=True)
        yol = os.path.join(papka, nom)
        with open(yol, "w", encoding="utf-8") as f:
            f.write(f'#!/bin/sh\ntouch "{os.path.join(self.belgilar, belgi)}"\n')
        os.chmod(yol, 0o755)

    def yoz(self, nom, matn=""):
        yol = os.path.join(self.loyiha, nom)
        os.makedirs(os.path.dirname(yol), exist_ok=True)
        with open(yol, "w", encoding="utf-8") as f:
            f.write(matn)
        return yol

    def hook(self, yol):
        r = subprocess.run([sys.executable, HOOK], input=json.dumps({"tool_input": {"file_path": yol}}),
                           capture_output=True, text=True, env=self.muhit, timeout=60, check=False)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout

    def ishladi(self):
        return sorted(os.listdir(self.belgilar))

    def ishonchli_qil(self):
        self.git("config", "tizim.formatter", "ishonchli")

    def test_begona_loyihada_lokal_vositalar_ishlamaydi(self):
        self.soxta(os.path.join(self.loyiha, "node_modules", ".bin"), "prettier", "lokal-prettier")
        self.soxta(os.path.join(self.loyiha, ".venv", "bin"), "ruff", "lokal-ruff")
        self.soxta(os.path.join(self.loyiha, "vendor", "bin"), "php-cs-fixer", "lokal-phpcs")
        self.hook(self.yoz("src/app.js", "let a = 1\n"))
        self.hook(self.yoz("app.py", "a = 1\n"))
        self.hook(self.yoz("index.php", "<?php echo 1;\n"))
        self.assertEqual(self.ishladi(), [], "ishonch belgisisiz repo ichidagi vosita bajarilmasligi kerak")

    def test_begona_loyihada_js_config_yuklanmaydi(self):
        # prettier va eslint config'i (.js) kod: global vosita uni yuklaganda repo kodi bajariladi.
        self.soxta(self.global_bin, "prettier", "global-prettier")
        self.soxta(self.global_bin, "eslint", "global-eslint")
        self.yoz(".prettierrc.js", "module.exports = {}\n")
        self.yoz("eslint.config.js", "export default []\n")
        self.hook(self.yoz("app.js", "let a = 1\n"))
        self.assertEqual(self.ishladi(), [])

    def test_begona_loyihada_php_config_yuklanmaydi(self):
        # A-080: .php-cs-fixer.php config'i PHP kodi: global php-cs-fixer uni yuklaganda repo kodi
        # bajariladi. Belgi qo'yilgandan keyin ishlaydi.
        self.soxta(self.global_bin, "php-cs-fixer", "global-phpcs")
        self.yoz(".php-cs-fixer.php", "<?php return new PhpCsFixer\\Config();\n")
        self.hook(self.yoz("index.php", "<?php echo 1;\n"))
        self.assertEqual(self.ishladi(), [])
        self.ishonchli_qil()
        self.hook(self.yoz("index.php", "<?php echo 2;\n"))
        self.assertEqual(self.ishladi(), ["global-phpcs"])

    def test_begona_loyihada_xabar_beradi(self):
        self.soxta(os.path.join(self.loyiha, "node_modules", ".bin"), "prettier", "lokal-prettier")
        chiqish = self.hook(self.yoz("app.js", "let a = 1\n"))
        matn = json.loads(chiqish)["hookSpecificOutput"]["additionalContext"]
        self.assertIn("git config tizim.formatter ishonchli", matn)

    def test_begona_loyihada_xavfsiz_vositalar_ishlaydi(self):
        # Global ruff TOML config bilan kod yuklamaydi: ishonch belgisisiz ham ishlaydi.
        self.soxta(self.global_bin, "ruff", "global-ruff")
        self.yoz("ruff.toml", "line-length = 100\n")
        self.hook(self.yoz("app.py", "a = 1\n"))
        self.assertEqual(self.ishladi(), ["global-ruff"])

    def test_ishonchli_loyihada_lokal_vositalar_ishlaydi(self):
        self.ishonchli_qil()
        self.soxta(os.path.join(self.loyiha, "node_modules", ".bin"), "prettier", "lokal-prettier")
        self.soxta(os.path.join(self.loyiha, ".venv", "bin"), "ruff", "lokal-ruff")
        self.hook(self.yoz("src/app.js", "let a = 1\n"))
        self.hook(self.yoz("app.py", "a = 1\n"))
        self.assertEqual(self.ishladi(), ["lokal-prettier", "lokal-ruff"])

    def test_git_fayli_repo_chegarasi(self):
        # Worktree va submodule'da `.git` fayl: qidiruv ota loyihaning config'iga chiqmasligi kerak.
        self.soxta(self.global_bin, "ruff", "global-ruff")
        self.yoz("ruff.toml", "line-length = 100\n")
        self.yoz("modul/.git", "gitdir: ../.git/modules/modul\n")
        self.hook(self.yoz("modul/app.py", "a = 1\n"))
        self.assertEqual(self.ishladi(), [], "ota loyihaning ruff.toml i submodule'ga qo'llanmasligi kerak")

    def test_ruff_ishlatilmagan_importni_ochirmaydi(self):
        # Import va uni ishlatadigan kod alohida Edit'da qo'shilsa, oradagi --fix importni o'chirmasin.
        args = os.path.join(self.belgilar, "ruff-args")
        yol = os.path.join(self.global_bin, "ruff")
        with open(yol, "w", encoding="utf-8") as f:
            f.write(f'#!/bin/sh\necho "$@" >> "{args}"\n')
        os.chmod(yol, 0o755)
        self.yoz("ruff.toml", "line-length = 100\n")
        self.hook(self.yoz("app.py", "import os\n"))
        with open(args, encoding="utf-8") as f:
            check = [q for q in f.read().splitlines() if q.startswith("check")]
        self.assertEqual(len(check), 1, check)
        self.assertIn("--unfixable F401", check[0])

    def test_bare_repo_korinishidagi_papka_ishonch_bermaydi(self):
        # A-010: repo ichiga commit qilingan "bare repo" papkasi (HEAD, config, objects/, refs/)
        # o'z config'idagi belgi bilan ishonch bermasligi kerak.
        for p in ("sub/objects", "sub/refs"):
            os.makedirs(os.path.join(self.loyiha, p))
        self.yoz("sub/HEAD", "ref: refs/heads/main\n")
        self.yoz("sub/config", "[core]\n\tbare = true\n[tizim]\n\tformatter = ishonchli\n")
        self.soxta(os.path.join(self.loyiha, "sub", "node_modules", ".bin"), "prettier", "lokal-prettier")
        self.hook(self.yoz("sub/app.js", "let a = 1\n"))
        self.assertEqual(self.ishladi(), [], "bare repo papkasidagi belgi ishonch emas")

    def test_boshqa_qiymat_ishonch_emas(self):
        self.git("config", "tizim.formatter", "ha")
        self.soxta(os.path.join(self.loyiha, "node_modules", ".bin"), "prettier", "lokal-prettier")
        self.hook(self.yoz("app.js", "let a = 1\n"))
        self.assertEqual(self.ishladi(), [])


if __name__ == "__main__":
    unittest.main(argv=sys.argv[:1] + sys.argv[1:], verbosity=2 if "-v" in sys.argv else 1)
