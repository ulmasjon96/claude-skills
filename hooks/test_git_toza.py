#!/usr/bin/env python3
"""git-toza.py testi (faqat Python stdlib): sandbox placeholder'lari yashiriladi, haqiqiy o'zgarishlar yo'q.

Placeholder sandbox ichida `/dev/null` char device bo'ladi. Uni root'siz yaratib bo'lmaydi, shuning uchun
u `os.lstat` ni mock qilib sinaladi. Qolgan holatlar vaqtinchalik git repo'da, haqiqiy fayllar bilan
sinaladi. Global git sozlamasi /dev/null: foydalanuvchining sozlamasi testga ta'sir qilmaydi.

Ishga tushirish (repo ildizidan):
  python3 hooks/test_git_toza.py        # `tizim tekshir` ham shuni chaqiradi
  python3 hooks/test_git_toza.py -v     # har bir holat

Exit kodi: 0 bo'lsa, hammasi o'tdi. 1 bo'lsa, kamida bitta holat yiqildi.
"""

import importlib.util
import io
import os
import shutil
import stat
import subprocess
import sys
import tempfile
import types
import unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest import mock

sys.dont_write_bytecode = True

SKRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "git-toza.py")
GIT_MUHIT = {"GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull, "GIT_AUTHOR_NAME": "s",
             "GIT_AUTHOR_EMAIL": "s@misol.uz", "GIT_COMMITTER_NAME": "s", "GIT_COMMITTER_EMAIL": "s@misol.uz"}


def yukla():
    spec = importlib.util.spec_from_file_location("git_toza", SKRIPT)
    modul = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modul)
    return modul


class GitToza(unittest.TestCase):
    def setUp(self):
        if not shutil.which("git"):
            self.skipTest("git topilmadi")
        self.tmp = os.path.realpath(tempfile.mkdtemp(prefix="git-toza-sinov-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        patcher = mock.patch.dict(os.environ, GIT_MUHIT)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.repo = os.path.join(self.tmp, "repo")
        self.git("init", "-q", self.repo, cwd=self.tmp)
        self.yoz("a.txt", "a\n")
        self.git("add", "a.txt")
        self.git("commit", "-q", "-m", "boshlang'ich")

    def git(self, *args, cwd=None):
        subprocess.run(["git", *args], cwd=cwd or self.repo, check=True, capture_output=True, timeout=20)

    def yoz(self, nisbiy, matn):
        yol = os.path.join(self.repo, nisbiy)
        os.makedirs(os.path.dirname(yol), exist_ok=True)
        with open(yol, "w", encoding="utf-8") as f:
            f.write(matn)

    def ishlat(self, *args):
        r = subprocess.run([sys.executable, SKRIPT, *args], cwd=self.repo, capture_output=True, text=True,
                           timeout=30, check=False)
        return r.returncode, r.stdout, r.stderr

    def test_toza_repo(self):
        kod, chiqish, _ = self.ishlat()
        self.assertEqual((kod, chiqish), (0, ""))

    def test_haqiqiy_ozgarishlar_korinadi(self):
        # Hech biri char device emas: /dev/null ga symlink (lstat uni kuzatmaydi) va oddiy fayllar doim
        # ko'rinadi. FIFO sinalmaydi: git uni `??` da umuman ko'rsatmaydi.
        self.yoz("a.txt", "o'zgardi\n")
        self.yoz("yangi.txt", "x\n")
        self.yoz(".claude/sozlama.json", "{}\n")
        os.symlink(os.devnull, os.path.join(self.repo, "null-havola"))
        kod, chiqish, _ = self.ishlat()
        self.assertEqual(kod, 1)
        self.assertEqual(sorted(chiqish.splitlines()),
                         [" M a.txt", "?? .claude/sozlama.json", "?? null-havola", "?? yangi.txt"])

    def test_papka_argumenti_va_repo_emas(self):
        self.yoz("yangi.txt", "x\n")
        r = subprocess.run([sys.executable, SKRIPT, self.repo], cwd=self.tmp, capture_output=True, text=True,
                           timeout=30, check=False)
        self.assertEqual((r.returncode, r.stdout), (1, "?? yangi.txt\n"))
        bosh = os.path.join(self.tmp, "repo-emas")
        os.makedirs(bosh)
        r = subprocess.run([sys.executable, SKRIPT, bosh], capture_output=True, text=True, timeout=30,
                           check=False, env={**os.environ, "GIT_CEILING_DIRECTORIES": self.tmp})
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)

    def test_placeholder_yashiriladi_faqat_kuzatilmaganda(self):
        # Sandbox placeholder'i: /dev/null bilan bir xil rdev'li char device. Faqat `??` yozuvidan olinadi:
        # kuzatiladigan fayl char device bo'lib qolsa ham (o'zgargan), u ko'rinadi.
        m = yukla()
        null_rdev = os.stat(os.devnull).st_rdev
        self.yoz("a.txt", "o'zgardi\n")
        for nom in (".bashrc", ".mcp.json", ".claude/skills", "!.env.example", "haqiqiy.txt", "boshqa-qurilma"):
            self.yoz(nom, "")
        asl_lstat = os.lstat

        def soxta_lstat(yol, *a, **k):
            nom = os.path.relpath(os.fsdecode(yol), self.repo)
            if nom in (".bashrc", ".mcp.json", ".claude/skills", "!.env.example", "a.txt"):
                return types.SimpleNamespace(st_mode=stat.S_IFCHR | 0o666, st_rdev=null_rdev)
            if nom == "boshqa-qurilma":  # char device, lekin /dev/null emas (masalan /dev/zero)
                return types.SimpleNamespace(st_mode=stat.S_IFCHR | 0o666, st_rdev=null_rdev + 1)
            return asl_lstat(yol, *a, **k)

        chiqish, xato = io.StringIO(), io.StringIO()
        with mock.patch.object(m.os, "lstat", soxta_lstat), redirect_stdout(chiqish), redirect_stderr(xato):
            kod = m.main([self.repo])
        self.assertEqual(kod, 1)
        self.assertEqual(sorted(chiqish.getvalue().splitlines()),
                         [" M a.txt", "?? boshqa-qurilma", "?? haqiqiy.txt"])
        self.assertIn("sandbox placeholder: 4 ta", xato.getvalue())

    def test_faqat_placeholder_bolsa_toza(self):
        m = yukla()
        null_rdev = os.stat(os.devnull).st_rdev
        self.yoz(".zshrc", "")
        soxta = types.SimpleNamespace(st_mode=stat.S_IFCHR | 0o666, st_rdev=null_rdev)
        chiqish = io.StringIO()
        with mock.patch.object(m.os, "lstat", lambda *a, **k: soxta), redirect_stdout(chiqish), \
                redirect_stderr(io.StringIO()):
            kod = m.main([self.repo])
        self.assertEqual((kod, chiqish.getvalue()), (0, ""))


if __name__ == "__main__":
    unittest.main()
