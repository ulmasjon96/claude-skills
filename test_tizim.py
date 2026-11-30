#!/usr/bin/env python3
"""tizim.sh testi (faqat Python stdlib): `tizim` har chaqirilganda tizim.sh ni qayta o'qiydi.

Holat: terminal ochiq turganda tizim.sh yangilanadi (`tizim yangila`, merge). Terminal
`source ~/.zshrc` qilinmasa ham, keyingi `tizim` chaqiriq yangi kodni ishlatishi kerak.

Test tizim.sh nusxasini vaqtinchalik HOME ichidagi `projects/claude-skills/` ga qo'yadi,
uni zsh va bash'da (`-f` / `--norc`, alias'larsiz) yuklaydi, keyin faylni almashtiradi
va `tizim` ni yana chaqiradi. Haqiqiy repo, ~/.claude va git sozlamalariga tegmaydi.

Ishga tushirish (repo ildizidan):
  python3 test_tizim.py        # `tizim tekshir` ham shuni chaqiradi
  python3 test_tizim.py -v     # har bir holat

Exit kodi: 0 bo'lsa, hammasi o'tdi. 1 bo'lsa, kamida bitta holat yiqildi.
"""

import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

REPO = os.path.dirname(os.path.abspath(__file__))
TIZIM_SH = os.path.join(REPO, "tizim.sh")
ESKI_EMAIL = "sinov@misol.uz"
YANGI_EMAIL = "boshqa@misol.uz"
YORDAM_QATORI = 'echo "tizim [holat|yangila|tekshir|zaxira|saqla \\"xabar\\"]"'
SHELLAR = {
    "zsh": ["zsh", "-f", "-c"],
    "bash": ["bash", "--norc", "--noprofile", "-c"],
}


# Foydalanuvchining global git sozlamasi testga ta'sir qilmasin (A-086): `check-ignore` global ignore
# faylini (core.excludesFile, standarti ~/.config/git/ignore) ham o'qiydi va repo .gitignore buzilganda
# ham "ignore" deydi; global commit.gpgsign=true commit qiladigan testlarni yiqitadi.
GIT_TOZA = {"GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_COUNT": "2",
            "GIT_CONFIG_KEY_0": "core.excludesFile", "GIT_CONFIG_VALUE_0": os.devnull,
            "GIT_CONFIG_KEY_1": "commit.gpgsign", "GIT_CONFIG_VALUE_1": "false"}


def setUpModule():
    patcher = mock.patch.dict(os.environ, GIT_TOZA)
    patcher.start()
    unittest.addModuleCleanup(patcher.stop)


def email_qoy(matn, email):
    yangi, soni = re.subn(r'(?m)^TIZIM_GIT_EMAIL=.*$', f'TIZIM_GIT_EMAIL="{email}"', matn)
    if soni != 1:
        raise AssertionError("tizim.sh da `TIZIM_GIT_EMAIL=` qatori bitta bo'lishi kerak")
    return yangi


class TizimQaytaOqish(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="tizim-test-")
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.home = os.path.join(self.tmp, "home")
        self.t = os.path.join(self.home, "projects", "claude-skills")
        os.makedirs(self.t)
        os.symlink(os.path.join(REPO, "hooks"), os.path.join(self.t, "hooks"))
        with open(TIZIM_SH, encoding="utf-8") as f:
            self.asl = email_qoy(f.read(), ESKI_EMAIL)
        self.fayl = os.path.join(self.t, "tizim.sh")
        self.yangi = os.path.join(self.tmp, "tizim.yangi.sh")
        self.yoz(self.fayl, self.asl)
        self.muhit = {
            "PATH": os.environ.get("PATH", "/usr/bin:/bin"),
            "HOME": self.home,
            "LANG": "C.UTF-8",
            "GIT_CONFIG_NOSYSTEM": "1",
            "PYTHONDONTWRITEBYTECODE": "1",
            "F": self.fayl,
            "YANGI": self.yangi,
        }

    @staticmethod
    def yoz(yol, matn):
        with open(yol, "w", encoding="utf-8") as f:
            f.write(matn)

    def ishlat(self, skript):
        """Har bir shell'da skriptni bajaradi: {shell: (stdout, stderr)}."""
        natija = {}
        for nom, buyruq in SHELLAR.items():
            if not shutil.which(nom):
                continue
            r = subprocess.run([*buyruq, skript], env=self.muhit, cwd=self.tmp,
                               capture_output=True, text=True, timeout=30)
            natija[nom] = (r.stdout, r.stderr)
            if os.path.exists(self.fayl + ".yoq"):
                os.replace(self.fayl + ".yoq", self.fayl)
            self.yoz(self.fayl, self.asl)
        if not natija:
            self.skipTest("zsh ham, bash ham topilmadi")
        return natija

    def test_ozgargan_fayl_keyingi_chaqiriqda_ishlaydi(self):
        self.assertIn(YORDAM_QATORI, self.asl, "tizim.sh dagi yordam qatori o'zgargan, testni yangilang")
        self.yoz(self.yangi, self.asl.replace(YORDAM_QATORI, 'echo "YANGI-NUSXA"; return 7'))
        skript = 'source "$F"; tizim nomalum; cp "$YANGI" "$F"; tizim nomalum; echo "kod=$?"'
        for nom, (chiqish, xato) in self.ishlat(skript).items():
            with self.subTest(shell=nom):
                qatorlar = chiqish.splitlines()
                self.assertEqual(qatorlar[:1], ['tizim [holat|yangila|tekshir|zaxira|saqla "xabar"]'], xato)
                self.assertEqual(qatorlar[1:], ["YANGI-NUSXA", "kod=7"], xato)

    def test_kochirilgan_repo_hooks_symlinkidan_topiladi(self):
        """A-141: repo boshqa joyda bo'lsa, `tizim` uni ~/.claude/hooks symlink'i orqali topadi."""
        boshqa = os.path.join(self.home, "kod", "claude-tizim")
        os.makedirs(os.path.join(boshqa, "hooks"))
        os.makedirs(os.path.join(self.home, ".claude"))
        os.symlink(os.path.join(boshqa, "hooks"), os.path.join(self.home, ".claude", "hooks"))
        self.muhit["B"] = os.path.join(boshqa, "tizim.sh")
        self.yoz(self.muhit["B"], self.asl)
        self.yoz(self.yangi, self.asl.replace(YORDAM_QATORI, 'echo "BOSHQA-JOY"; return 7'))
        skript = 'source "$B"; cp "$YANGI" "$B"; tizim nomalum; echo "kod=$?"'
        for nom, (chiqish, xato) in self.ishlat(skript).items():
            with self.subTest(shell=nom):
                self.assertEqual(chiqish.splitlines(), ["BOSHQA-JOY", "kod=7"], xato)
            self.yoz(self.muhit["B"], self.asl)

    def test_holat_faqat_skill_va_tirik_linklarni_sanaydi(self):
        """A-145: SKILL.md siz papka va uzilgan symlink sanalmaydi."""
        for nom in ("a", "b"):
            self.yoz_papkada(os.path.join(self.t, "skills", nom, "SKILL.md"))
        os.makedirs(os.path.join(self.t, "skills", "bosh"))
        skills = os.path.join(self.home, ".claude", "skills")
        os.makedirs(skills)
        os.symlink(os.path.join(self.t, "skills", "a"), os.path.join(skills, "a"))
        os.symlink(os.path.join(self.t, "skills", "yoq"), os.path.join(skills, "eski"))
        for nom, (chiqish, xato) in self.ishlat('source "$F"; tizim holat').items():
            with self.subTest(shell=nom):
                self.assertRegex(chiqish, r"Repo'dagi skill(?:'l)?ar: +2\b", xato)
                self.assertRegex(chiqish, r"Ulangan symlink'?lar: +1\b", xato)

    def yoz_papkada(self, yol, matn="---\nname: x\n---\n"):
        os.makedirs(os.path.dirname(yol), exist_ok=True)
        self.yoz(yol, matn)

    def test_holat_git_shaxsi_va_yangi_email(self):
        if not shutil.which("git"):
            self.skipTest("git topilmadi")
        loyiha = os.path.join(self.tmp, "loyiha")
        os.makedirs(loyiha)
        for args in (["init", "-q"], ["config", "user.name", "Sinov Foydalanuvchi"],
                     ["config", "user.email", ESKI_EMAIL]):
            subprocess.run(["git", "-C", loyiha, *args], env=self.muhit, check=True)
        self.muhit["LOYIHA"] = loyiha
        self.yoz(self.yangi, email_qoy(self.asl, YANGI_EMAIL))
        skript = ('source "$F"; cd "$LOYIHA"; tizim holat; echo "---"; '
                  'cp "$YANGI" "$F"; tizim holat')
        for nom, (chiqish, xato) in self.ishlat(skript).items():
            with self.subTest(shell=nom):
                oldin, _, keyin = chiqish.partition("---\n")
                self.assertIn("git user.name:  Sinov Foydalanuvchi", oldin, xato)
                self.assertIn(f"git user.email: {ESKI_EMAIL}  ✅", oldin, xato)
                self.assertIn(f"git user.email: {ESKI_EMAIL}  ⚠️ kutilgan: {YANGI_EMAIL}", keyin, xato)

    def git(self, *args, tekshir=True):
        r = subprocess.run(["git", "-C", self.t, *args], env=self.muhit, capture_output=True,
                           text=True, timeout=30, check=False)
        if tekshir and r.returncode != 0:
            raise AssertionError(f"git {' '.join(args)}: {r.stderr}")
        return r.stdout.strip()

    def repo_tayyorla(self, branch="feat/x", stage=None, untracked=None):
        """T ni toza git repo qiladi: main'da bitta commit, bo'sh bare remote, keyin `branch`.

        stage: {fayl: matn} `git add` qilinadi; untracked: {fayl: matn} faqat yoziladi.
        """
        shutil.rmtree(os.path.join(self.t, ".git"), ignore_errors=True)
        for nom in os.listdir(self.t):
            if nom not in ("tizim.sh", "hooks"):
                os.remove(os.path.join(self.t, nom))
        self.remote = os.path.join(self.tmp, "remote.git")
        shutil.rmtree(self.remote, ignore_errors=True)
        subprocess.run(["git", "init", "-q", "--bare", self.remote], env=self.muhit, check=True)
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.name", "Sinov")
        self.git("config", "user.email", ESKI_EMAIL)
        self.git("config", "commit.gpgsign", "false")
        self.git("remote", "add", "origin", self.remote)
        self.git("add", "tizim.sh")
        self.git("commit", "-q", "-m", "boshlang'ich")
        if branch != "main":
            self.git("switch", "-q", "-c", branch)
        for nom, matn in (stage or {}).items():
            self.yoz(os.path.join(self.t, nom), matn)
            self.git("add", nom)
        for nom, matn in (untracked or {}).items():
            self.yoz(os.path.join(self.t, nom), matn)

    def har_shellda(self, tayyorla, skript, tekshir):
        """Har bir shell uchun: tayyorla(), skriptni bajarish, tekshir(stdout, stderr)."""
        bor = False
        for nom, buyruq in SHELLAR.items():
            if not shutil.which(nom):
                continue
            bor = True
            tayyorla()
            r = subprocess.run([*buyruq, skript], env=self.muhit, cwd=self.tmp,
                               capture_output=True, text=True, timeout=60, check=False)
            with self.subTest(shell=nom):
                tekshir(r.stdout, r.stderr)
        if not bor:
            self.skipTest("zsh ham, bash ham topilmadi")

    def commitlar_soni(self):
        return int(self.git("rev-list", "--count", "HEAD"))

    def test_saqla_claude_ichida_rad_etadi(self):
        if not shutil.which("git"):
            self.skipTest("git topilmadi")
        self.muhit["CLAUDECODE"] = "1"

        def tekshir(chiqish, xato):
            self.assertIn("kod=1", chiqish, xato)
            self.assertIn("Claude", xato)
            self.assertEqual(self.commitlar_soni(), 1, "commit qilinmasligi kerak edi")

        self.har_shellda(lambda: self.repo_tayyorla(stage={"a.txt": "a\n"}),
                         'source "$F"; tizim saqla "chore: x"; echo "kod=$?"', tekshir)

    def test_yangila_claude_ichida_rad_etadi(self):
        self.muhit["CLAUDECODE"] = "1"

        def tekshir(chiqish, xato):
            self.assertIn("kod=1", chiqish, xato)
            self.assertIn("Claude", xato)
            self.assertNotIn("ornatish.sh", xato.replace("tizim yangila", ""), xato)

        self.har_shellda(lambda: None, 'source "$F"; tizim yangila; echo "kod=$?"', tekshir)

    def test_zaxira_claude_ichida_rad_etadi(self):
        self.muhit["CLAUDECODE"] = "1"

        def tekshir(chiqish, xato):
            self.assertIn("kod=1", chiqish, xato)
            self.assertIn("Claude", xato)

        self.har_shellda(lambda: None, 'source "$F"; tizim zaxira; echo "kod=$?"', tekshir)

    def test_saqla_main_da_rad_etadi(self):
        if not shutil.which("git"):
            self.skipTest("git topilmadi")

        def tekshir(chiqish, xato):
            self.assertIn("kod=1", chiqish, xato)
            self.assertIn("main", xato)
            self.assertEqual(self.commitlar_soni(), 1, "main'ga commit qilinmasligi kerak edi")

        self.har_shellda(lambda: self.repo_tayyorla(branch="main", stage={"a.txt": "a\n"}),
                         'source "$F"; tizim saqla "chore: x"; echo "kod=$?"', tekshir)

    def test_saqla_faqat_stagedni_commit_qiladi_push_qilmaydi(self):
        if not shutil.which("git"):
            self.skipTest("git topilmadi")

        def tekshir(chiqish, xato):
            self.assertIn("kod=0", chiqish, xato)
            self.assertEqual(self.commitlar_soni(), 2, xato)
            fayllar = self.git("show", "--name-only", "--format=", "HEAD").split()
            self.assertEqual(fayllar, ["a.txt"], "faqat stage qilingan fayl commit'ga kirishi kerak")
            self.assertEqual(self.git("log", "-1", "--format=%s"), "chore: x")
            r = subprocess.run(["git", "-C", self.remote, "show-ref"], env=self.muhit,
                               capture_output=True, text=True, check=False)
            self.assertEqual(r.stdout.strip(), "", "push qilinmasligi kerak edi")

        self.har_shellda(lambda: self.repo_tayyorla(stage={"a.txt": "a\n"}, untracked={"b.txt": "b\n"}),
                         'source "$F"; tizim saqla "chore: x"; echo "kod=$?"', tekshir)

    def test_saqla_xabarsiz_yoki_formatsiz_rad_etadi(self):
        # A-083: umumiy/git.md, 2-bo'lim: `tur(soha): tavsif`, nima o'zgargani aytilmagan xabar taqiq.
        if not shutil.which("git"):
            self.skipTest("git topilmadi")

        def tekshir(chiqish, xato):
            self.assertEqual(chiqish.count("kod=1"), 3, chiqish + xato)
            self.assertIn("git.md", xato)
            self.assertEqual(self.commitlar_soni(), 1, "commit qilinmasligi kerak edi")

        self.har_shellda(lambda: self.repo_tayyorla(stage={"a.txt": "a\n"}),
                         'source "$F"; for x in "" update "yangi: x"; do tizim saqla $x; echo "kod=$?"; done',
                         tekshir)

    def test_saqla_stage_bosh_bolsa_rad_etadi(self):
        if not shutil.which("git"):
            self.skipTest("git topilmadi")

        def tekshir(chiqish, xato):
            self.assertIn("kod=1", chiqish, xato)
            self.assertIn("git", xato)
            self.assertEqual(self.commitlar_soni(), 1, "bo'sh commit qilinmasligi kerak edi")

        self.har_shellda(lambda: self.repo_tayyorla(untracked={"b.txt": "b\n"}),
                         'source "$F"; tizim saqla "chore: x"; echo "kod=$?"', tekshir)

    def test_saqla_maxfiy_malumotni_bloklaydi(self):
        if not shutil.which("git"):
            self.skipTest("git topilmadi")
        kalit = "-----BEGIN " + "RSA PRIVATE KEY-----\nMIIEow\n-----END " + "RSA PRIVATE KEY-----\n"

        def tekshir(chiqish, xato):
            self.assertIn("kod=1", chiqish, xato)
            self.assertEqual(self.commitlar_soni(), 1, "maxfiy fayl commit qilinmasligi kerak edi")

        self.har_shellda(lambda: self.repo_tayyorla(stage={"kalit.txt": kalit}),
                         'source "$F"; tizim saqla "chore: x"; echo "kod=$?"', tekshir)

    def test_fayl_oqilmasa_eski_nusxa_ishlaydi(self):
        skript = 'source "$F"; mv "$F" "$F.yoq"; tizim nomalum; echo "kod=$?"'
        for nom, (chiqish, xato) in self.ishlat(skript).items():
            with self.subTest(shell=nom):
                self.assertEqual(chiqish.splitlines(),
                                 ['tizim [holat|yangila|tekshir|zaxira|saqla "xabar"]', "kod=0"], xato)
                self.assertIn("tizim.sh qayta o'qilmadi", xato)


class GitignoreTest(unittest.TestCase):
    """Repo'ning .gitignore: maxfiy va vaqtinchalik fayllar GitHub'ga tushmasin (umumiy/git.md, 8)."""

    def ignoremi(self, yol):
        r = subprocess.run(["git", "-C", REPO, "check-ignore", "-q", "--no-index", yol],
                           capture_output=True, text=True, timeout=30, check=False)
        return r.returncode == 0

    def test_maxfiy_va_vaqtinchalik_fayllar_ignore(self):
        if not shutil.which("git"):
            self.skipTest("git topilmadi")
        for yol in (".env", ".env.local", "config/.env.production", "server.pem", "tls.key",
                    "settings.json", "settings-20261126-0930.json", "zaxira.gpg", ".venv/x",
                    "node_modules/x", "dist/x", "build/x", "media/x", "x.log", ".DS_Store",
                    "__pycache__/x.pyc", "settings.NUSXA-faqat-korish.json",
                    ".claude/settings.local.json", "zaxira/x", "x.bak"):
            with self.subTest(yol=yol):
                self.assertTrue(self.ignoremi(yol), f"{yol} ignore qilinishi kerak")

    def test_kerakli_fayllar_ochiq(self):
        if not shutil.which("git"):
            self.skipTest("git topilmadi")
        # dist/, build/, media/ ildizga bog'langan (umumiy/git.md, 8-bo'lim): ichki papkadagi andoza
        # yoki Go paketi yashirilmaydi (A-084).
        for yol in (".env.example", "settings.tizim.json", "hooks/pre-himoya.py",
                    "skills/yangi-loyiha/fayllar/env-example/web-app.env.example",
                    "internal/build/x.go", "src/media/x.ts", "skills/x/andozalar/dist/x"):
            with self.subTest(yol=yol):
                self.assertFalse(self.ignoremi(yol), f"{yol} ignore qilinmasligi kerak")


if __name__ == "__main__":
    unittest.main(argv=sys.argv[:1] + sys.argv[1:], verbosity=2 if "-v" in sys.argv else 1)
