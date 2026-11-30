#!/usr/bin/env python3
"""git-shaxs.py testi (faqat Python stdlib): SessionStart JSON chiqishi va `--tekshir` qatori.

Vaqtinchalik repo'da `user.email` o'rnatiladi, kutilgan email TIZIM_GIT_EMAIL muhit
o'zgaruvchisidan beriladi. SessionStart uni bermaydi: bu yo'l hook nusxasi va uning yonidagi
soxta tizim.sh bilan sinaladi (A-075). Global git sozlamasi vaqtinchalik fayl yoki /dev/null,
foydalanuvchining haqiqiy sozlamasi va ~/.claude ga tegmaydi.

Ishga tushirish (repo ildizidan):
  python3 hooks/test_git_shaxs.py        # `tizim tekshir` ham shuni chaqiradi
  python3 hooks/test_git_shaxs.py -v     # har bir holat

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

HOOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "git-shaxs.py")
KUTILGAN = "sinov@misol.uz"


class GitShaxs(unittest.TestCase):
    def setUp(self):
        if not shutil.which("git"):
            self.skipTest("git topilmadi")
        self.tmp = tempfile.mkdtemp(prefix="git-shaxs-sinov-")
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.repo = os.path.join(self.tmp, "repo")
        self.muhit = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": self.tmp,
                      "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull,
                      "TIZIM_GIT_EMAIL": KUTILGAN}
        subprocess.run(["git", "init", "-q", self.repo], check=True, capture_output=True,
                       env=self.muhit, timeout=20)

    def email(self, qiymat):
        subprocess.run(["git", "-C", self.repo, "config", "user.email", qiymat], check=True,
                       capture_output=True, env=self.muhit, timeout=20)

    def sessiya(self, kirish, hook=HOOK, muhit=None, cwd=None):
        r = subprocess.run([sys.executable, hook], input=kirish, capture_output=True, text=True,
                           env=muhit or self.muhit, cwd=cwd or self.tmp, timeout=20, check=False)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout.strip()

    def tekshir(self, hook=HOOK, muhit=None):
        r = subprocess.run([sys.executable, hook, "--tekshir", self.repo], capture_output=True,
                           text=True, env=muhit or self.muhit, timeout=20, check=False)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout.strip()

    def global_email(self, qiymat):
        yol = os.path.join(self.tmp, "gitconfig")
        with open(yol, "w", encoding="utf-8") as f:
            f.write(f"[user]\n\temail = {qiymat}\n")
        self.muhit["GIT_CONFIG_GLOBAL"] = yol

    def nusxa(self, nom, tizim_sh):
        """git-shaxs.py nusxasi `<nom>/hooks/` da, yonida soxta tizim.sh (None: fayl yo'q) va
        TIZIM_GIT_EMAIL siz muhit: (hook yo'li, muhit)."""
        papka = os.path.join(self.tmp, nom, "hooks")
        os.makedirs(papka)
        shutil.copy(HOOK, papka)
        if tizim_sh is not None:
            with open(os.path.join(self.tmp, nom, "tizim.sh"), "w", encoding="utf-8") as f:
                f.write(tizim_sh)
        muhit = {k: v for k, v in self.muhit.items() if k != "TIZIM_GIT_EMAIL"}
        return os.path.join(papka, "git-shaxs.py"), muhit

    def test_farq_bolsa_sessionstart_json(self):
        self.email("boshqa@misol.uz")
        chiqish = json.loads(self.sessiya(json.dumps({"cwd": self.repo})))
        self.assertIn("boshqa@misol.uz", chiqish["systemMessage"])
        ichki = chiqish["hookSpecificOutput"]
        self.assertEqual(ichki["hookEventName"], "SessionStart")
        self.assertIn(f'git config user.email "{KUTILGAN}"', ichki["additionalContext"])
        self.assertIn("o'zing o'zgartirma", ichki["additionalContext"])

    def test_mos_bolsa_jim(self):
        self.email(KUTILGAN.upper())  # katta-kichik harf farqi hisobga olinmaydi
        self.assertEqual(self.sessiya(json.dumps({"cwd": self.repo})), "")

    def test_repo_emas_jim(self):
        self.assertEqual(self.sessiya(json.dumps({"cwd": self.tmp})), "")

    def test_buzuq_kirish_sessiyani_buzmaydi(self):
        # Buzuq JSON'da papka hook'ning cwd'si: repo emas bo'lsa jim, repo'da farq bo'lsa ogohlantiradi.
        self.assertEqual(self.sessiya("{buzuq", cwd=self.tmp), "")
        self.email("boshqa@misol.uz")
        self.assertIn("boshqa@misol.uz", json.loads(self.sessiya("{buzuq", cwd=self.repo))["systemMessage"])

    def test_tekshir_qatori(self):
        self.email("boshqa@misol.uz")
        self.assertTrue(self.tekshir().startswith("⚠️"))

    def test_lokal_email_notogri_faqat_lokal_buyruq(self):
        # A-079: lokal qiymat global'ni yopadi, global buyruq ogohlantirishni yo'qotmaydi.
        self.global_email("global@misol.uz")
        self.email("lokal@misol.uz")
        matn = self.tekshir()
        self.assertIn(f'git config user.email "{KUTILGAN}"', matn)
        self.assertNotIn("--global", matn)

    def test_lokal_yoq_global_notogri(self):
        self.global_email("global@misol.uz")
        matn = self.tekshir()
        self.assertIn("global@misol.uz", matn)
        self.assertIn(f'git config --global user.email "{KUTILGAN}"', matn)

    def test_email_tizim_sh_dan_oqiladi(self):
        # A-075: SessionStart buyrug'i (settings.tizim.json) TIZIM_GIT_EMAIL ni bermaydi.
        hook, muhit = self.nusxa("tizim", f'# izoh\nexport TIZIM_GIT_EMAIL="{KUTILGAN}"\n')
        self.email("boshqa@misol.uz")
        chiqish = json.loads(self.sessiya(json.dumps({"cwd": self.repo}), hook, muhit))
        self.assertIn(KUTILGAN, chiqish["systemMessage"])
        self.email(KUTILGAN)
        self.assertEqual(self.sessiya(json.dumps({"cwd": self.repo}), hook, muhit), "")

    def test_tizim_sh_da_email_yoq_sozlanmagan(self):
        for nom, tizim_sh in (("fayl-yoq", None), ("bosh-qiymat", 'TIZIM_GIT_EMAIL=""\n')):
            with self.subTest(nom=nom):
                hook, muhit = self.nusxa(nom, tizim_sh)
                self.email("boshqa@misol.uz")
                matn = self.tekshir(hook, muhit)
                self.assertTrue(matn.startswith("ℹ️"), matn)
                self.assertIn("sozlanmagan", matn)
                self.assertEqual(self.sessiya(json.dumps({"cwd": self.repo}), hook, muhit), "")


if __name__ == "__main__":
    unittest.main(argv=sys.argv[:1] + sys.argv[1:], verbosity=2 if "-v" in sys.argv else 1)
