#!/usr/bin/env python3
"""maxfiy-tekshir.py testi (faqat Python stdlib).

Vaqtinchalik git repo'da fayllar stage qilinadi. maxfiy-tekshir modul sifatida (pre-himoya
`hook_xabari` ni shunday chaqiradi) va CLI sifatida (git pre-commit, `tizim saqla`) sinaladi.
Soxta token va parollar test ichida bo'laklardan yig'iladi: bu faylning o'zida to'liq maxfiy
qiymat naqshi yo'q, shuning uchun uni commit qilish mumkin. Haqiqiy repo va ~/.claude ga tegmaydi.

Ishga tushirish (repo ildizidan):
  python3 hooks/test_maxfiy_tekshir.py        # `tizim tekshir` ham shuni chaqiradi
  python3 hooks/test_maxfiy_tekshir.py -v     # har bir holat

Exit kodi: 0 bo'lsa, hammasi o'tdi. 1 bo'lsa, kamida bitta holat yiqildi.
"""

import importlib.util
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from unittest import mock

sys.dont_write_bytecode = True  # hooks/ da __pycache__ qolmasin

PAPKA = os.path.dirname(os.path.abspath(__file__))
SKRIPT = os.path.join(PAPKA, "maxfiy-tekshir.py")
PRE_HIMOYA = os.path.join(PAPKA, "pre-himoya.py")

# Soxta qiymatlar bo'laklardan yig'iladi (manbada naqsh to'liq ko'rinmaydi).
GH_SOXTA = "gh" + "p_" + "A1b2C3d4E5" * 3 + "F6g7H8"  # GitHub token ko'rinishi, 36 belgi
GH_PAT_SOXTA = "github" + "_pat_" + "11A1B2C3D4E5F6G7H8I9J0" + "_" + "k1L2m3N4o5" * 5 + "p6Q7r8S9t"  # fine-grained
PAROL = "Qz7" + "xK2mP9vL4tR8"  # namunaviy so'zlarsiz, 15 belgi
DJANGO_KALIT = "django-" + "insecure-" + "q7#x2m!p9v(l4t)r8k3w=z5n@b6"  # startproject kaliti ko'rinishi
KALIT_TANA = "MIIEvQIBADANBg" + "kqhkiG9w0BAQEFAASCBKcwggSjAgEAAoIBAQC7"  # PEM tanasi ko'rinishi
JWT_SOXTA = ("ey" + "JhbGciOiJIUzI1NiJ9" + "." + "ey" + "JzdWIiOiIxMjM0In0" + "."
             + "Qz7xK2mP9vL4tR8abc")  # header.payload.imzo

GIT_MUHIT = {"GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull,
             "GIT_AUTHOR_NAME": "sinov", "GIT_AUTHOR_EMAIL": "sinov@misol.uz",
             "GIT_COMMITTER_NAME": "sinov", "GIT_COMMITTER_EMAIL": "sinov@misol.uz"}


def yukla(yol, nom):
    spec = importlib.util.spec_from_file_location(nom, yol)
    modul = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modul)
    return modul


def setUpModule():
    # Foydalanuvchining global git sozlamalari (hooksPath, gpgsign) testga ta'sir qilmasin.
    patcher = mock.patch.dict(os.environ, GIT_MUHIT)
    patcher.start()
    unittest.addModuleCleanup(patcher.stop)


class Repo(unittest.TestCase):
    """Har test uchun bitta bo'sh commit'li vaqtinchalik repo (`feat/x` branch'i)."""

    def setUp(self):
        if not shutil.which("git"):
            self.skipTest("git topilmadi")
        self.m = yukla(SKRIPT, "maxfiy_tekshir")
        self.repo = tempfile.mkdtemp(prefix="maxfiy-sinov-")
        self.addCleanup(shutil.rmtree, self.repo, ignore_errors=True)
        self.git("init", "-q", "-b", "feat/x")
        self.git("commit", "-q", "--allow-empty", "-m", "boshlang'ich")

    def git(self, *args):
        return subprocess.run(["git", "-C", self.repo, "-c", "commit.gpgsign=false", *args],
                              check=True, capture_output=True, text=True, timeout=20).stdout

    def yoz(self, nom, matn, stage=True):
        yol = os.path.join(self.repo, nom)
        os.makedirs(os.path.dirname(yol), exist_ok=True)
        with open(yol, "w", encoding="utf-8") as f:
            f.write(matn)
        if stage:
            self.git("add", "-f", "--", nom)


class EnvFayllari(unittest.TestCase):
    """A-019: env fayli qoidasi pre-himoya'dagi `env_faylmi` bilan bir xil."""

    def setUp(self):
        self.m = yukla(SKRIPT, "maxfiy_tekshir")

    def test_env_fayllari(self):
        for yol in (".env", ".env.local", "config/prod.env", ".envrc", "a/.env.production"):
            with self.subTest(yol=yol):
                self.assertTrue(self.m.env_faylmi(yol))

    def test_env_nomli_kod_fayllari_env_emas(self):
        for yol in ("migrations/env.py", "alembic/env.py", "src/env.ts", "types/env.d.ts",
                    "environment.py", ".environment", "env"):
            with self.subTest(yol=yol):
                self.assertFalse(self.m.env_faylmi(yol))
                self.assertFalse(self.m.env_andozami(yol))

    def test_andozalar(self):
        for yol in (".env.example", "prod.env.example", ".env.sample", ".env.local.template",
                    "env.example"):
            with self.subTest(yol=yol):
                self.assertFalse(self.m.env_faylmi(yol))
                self.assertTrue(self.m.env_andozami(yol))


class Yordamchilar(unittest.TestCase):
    def setUp(self):
        self.m = yukla(SKRIPT, "maxfiy_tekshir")

    def test_namunami(self):
        for q in ("", "  ", "<parol>", "${DB_PASSWORD}", "$TOKEN", "change_me", "***", "'your_key'",
                  "postgres"):
            with self.subTest(q=q):
                self.assertTrue(self.m.namunami(q))
        self.assertFalse(self.m.namunami(PAROL))

    def test_maskala(self):
        qator = f"DB = {PAROL}"
        bosh = qator.index(PAROL)
        self.assertEqual(self.m.maskala(qator, [(bosh, bosh + len(PAROL))]), "DB = ***")

    def test_diff_qatorlari(self):
        diff = ("diff --git a/a.py b/a.py\n--- a/a.py\n+++ b/a.py\n@@ -1,0 +5,2 @@\n+x = 1\n+y = 2\n"
                "diff --git a/b.yml b/b.yml\n--- /dev/null\n+++ b/b.yml\n@@ -0,0 +1 @@\n+k: v\n")
        self.assertEqual(list(self.m.diff_qatorlari(diff)),
                         [("a.py", 5, "x = 1"), ("a.py", 6, "y = 2"), ("b.yml", 1, "k: v")])


class QoshtirnoqsizQiymat(unittest.TestCase):
    """A-021: konfiguratsiya fayllaridagi qo'shtirnoqsiz maxfiy qiymat."""

    TOPILADI = (
        ("docker-compose.yml", f"      POSTGRES_PASSWORD: {PAROL}"),
        ("docker-compose.yml", f"      - API_KEY={PAROL}"),
        ("deploy/app.yaml", f"db.password: {PAROL}  # izoh"),
        ("Dockerfile", f"ENV API_KEY={PAROL}"),
        ("backend/Dockerfile.python", f"ENV SECRET_TOKEN {PAROL}"),
        ("deploy/run.sh", f"export SECRET={PAROL}"),
        ("config/app.ini", f"password = {PAROL}"),
        ("config/app.cfg", f"db_password={PAROL}"),
    )
    OCHIQ = (
        ("docker-compose.yml", "      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD:?kerak}"),
        ("docker-compose.yml", "      POSTGRES_PASSWORD_FILE: /run/secrets/db_password"),
        ("ci.yml", "          POSTGRES_PASSWORD: postgres"),
        (".github/workflows/ci.yml", "  id-token: write"),
        (".github/workflows/ci.yml", "        token: ${{ secrets.GITHUB_TOKEN }}"),
        ("deploy/run.sh", "BOT_TOKEN=$(cat /run/secrets/bot)"),
        ("deploy/run.sh", 'PASSWORD="$1"'),
        ("Dockerfile", "ARG API_KEY"),
        ("config.toml", "token_ttl = 3600"),
        ("app.ini", "password_min_length = 12"),
        ("k8s.yaml", "  api_key: *umumiy_kalit"),
        ("app.py", "TOKEN = get_token_from_env()"),  # kod fayli: bu qoida qo'llanmaydi
    )

    def setUp(self):
        self.m = yukla(SKRIPT, "maxfiy_tekshir")

    def test_topiladi_va_qiymat_yashiriladi(self):
        for yol, qator in self.TOPILADI:
            with self.subTest(yol=yol, qator=qator):
                natija = self.m.qatorni_tekshir(yol, 1, qator)
                self.assertIsNotNone(natija)
                self.assertNotIn(PAROL, natija)

    def test_namuna_va_qisqa_qiymatlar_ochiq(self):
        for yol, qator in self.OCHIQ:
            with self.subTest(yol=yol, qator=qator):
                self.assertIsNone(self.m.qatorni_tekshir(yol, 1, qator))


class CommitTekshiruvi(Repo):
    """pre-himoya yo'li: `hook_xabari` stage qilingan o'zgarishlarni tekshiradi."""

    def test_soxta_token_bloklanadi_qiymat_chiqmaydi(self):
        self.yoz("app/config.py", f'GITHUB = "{GH_SOXTA}"\n')
        xabar = self.m.hook_xabari(self.repo)
        self.assertIsNotNone(xabar)
        self.assertIn("GitHub token", xabar)
        self.assertNotIn(GH_SOXTA, xabar)

    def test_fine_grained_token_bloklanadi(self):
        self.yoz("app/config.py", f'GITHUB = "{GH_PAT_SOXTA}"\n')
        xabar = self.m.hook_xabari(self.repo)
        self.assertIsNotNone(xabar)
        self.assertIn("GitHub fine-grained token", xabar)
        self.assertNotIn(GH_PAT_SOXTA, xabar)

    def test_alembic_env_py_ochiq(self):
        self.yoz("migrations/env.py", "from alembic import context\nconfig = context.config\n")
        self.yoz("alembic/env.py", "target_metadata = None\n")
        self.assertIsNone(self.m.hook_xabari(self.repo))

    def test_env_py_ichidagi_token_tekshiriladi(self):
        self.yoz("migrations/env.py", f'KALIT = "{GH_SOXTA}"\n')
        xabar = self.m.hook_xabari(self.repo)
        self.assertIsNotNone(xabar)
        self.assertIn("GitHub token", xabar)
        self.assertNotIn("`.env` fayli", xabar)

    def test_env_example_bosh_qiymat_ochiq(self):
        self.yoz(".env.example", "DB_PASSWORD=\nBOT_TOKEN=<token>\nAPI_KEY=change_me\n")
        self.assertIsNone(self.m.hook_xabari(self.repo))

    def test_env_example_haqiqiy_qiymat_bloklanadi(self):
        self.yoz(".env.example", f"DB_PASSWORD={PAROL}\n")
        xabar = self.m.hook_xabari(self.repo)
        self.assertIsNotNone(xabar)
        self.assertNotIn(PAROL, xabar)

    def test_env_fayli_bloklanadi(self):
        self.yoz(".env", "DEBUG=1\n")
        xabar = self.m.hook_xabari(self.repo)
        self.assertIsNotNone(xabar)
        self.assertIn("`.env` fayli", xabar)
        # A-076: kuzatilayotgan faylga .gitignore ta'sir qilmaydi, indeksdan chiqarish ham kerak.
        self.assertIn("git rm --cached .env", xabar)

    def test_compose_qoshtirnoqsiz_parol_bloklanadi(self):
        self.yoz("docker-compose.yml", f"services:\n  db:\n    environment:\n      POSTGRES_PASSWORD: {PAROL}\n")
        xabar = self.m.hook_xabari(self.repo)
        self.assertIsNotNone(xabar)
        self.assertIn("docker-compose.yml:4", xabar)
        self.assertNotIn(PAROL, xabar)

    def test_shu_buyruqdagi_git_add_hisobga_olinadi(self):
        self.yoz("app.py", f'X = "{GH_SOXTA}"\n', stage=False)
        xabar = self.m.hook_xabari(self.repo, [(self.repo, ["app.py"])], ["-m", "x"])
        self.assertIsNotNone(xabar)
        self.assertEqual(self.git("diff", "--cached", "--name-only"), "", "haqiqiy indeks o'zgarmasligi kerak")


class Muddat(Repo):
    """A-020: git chaqiruvlari umumiy muddat bilan cheklanadi, muddat o'tsa tekshiruv xato beradi."""

    def sekin_git(self, soniya):
        papka = tempfile.mkdtemp(prefix="sekin-git-")
        self.addCleanup(shutil.rmtree, papka, ignore_errors=True)
        yol = os.path.join(papka, "git")
        with open(yol, "w", encoding="utf-8") as f:
            f.write(f'#!/bin/sh\nsleep {soniya}\nexec {shutil.which("git")} "$@"\n')
        os.chmod(yol, 0o755)
        return mock.patch.dict(os.environ, {"PATH": f"{papka}:{os.environ.get('PATH', '')}"})

    def test_muddat_otsa_tekshiruv_xato_bilan_tugaydi(self):
        self.yoz("a.py", "x = 1\n")
        self.m.MUDDAT = time.monotonic() + 1.5
        boshlanish = time.monotonic()
        with self.sekin_git(1), self.assertRaises(self.m.TekshiruvXatosi):
            self.m.hook_xabari(self.repo)
        self.assertLess(time.monotonic() - boshlanish, 2.5, "muddatdan keyin kutmasligi kerak")

    def test_muddatsiz_cli_rejimi_ozgarmaydi(self):
        self.yoz("a.py", "x = 1\n")
        self.assertIsNone(self.m.MUDDAT)
        self.assertIsNone(self.m.hook_xabari(self.repo))

    def test_pre_himoya_commit_tekshiruviga_muddat_beradi(self):
        """Hook boshidan MAXFIY_MUDDATI o'tsa, commit MAXFIY_XATO bilan bloklanadi (xatoda yopiq)."""
        p = yukla(PRE_HIMOYA, "pre_himoya")
        self.yoz("a.py", "x = 1\n")
        p.BOSHLANISH = time.monotonic() - p.MAXFIY_MUDDATI + 1.5
        boshlanish = time.monotonic()
        with self.sekin_git(1):
            xabar = p.maxfiy_tekshiruv(self.repo, [], ["-m", "x"])
        self.assertIsNotNone(xabar, "muddat o'tganda commit bloklanishi kerak")
        self.assertIn("tekshiruvi bajarilmadi", xabar)
        self.assertLess(time.monotonic() - boshlanish, 2.5)


class SecretKey(Repo):
    """A-302: `SECRET_KEY`, `SIGNING_KEY` oilasi va `django-insecure-` prefiksli qiymat."""

    TOPILADI = (
        ("config/settings.py", f"SECRET_KEY = '{PAROL}'"),
        ("config/settings.py", f'JWT_SECRET_KEY = "{PAROL}"'),
        ("app/config.py", f'SIGNING_KEY = "{PAROL}"'),
        ("app/config.py", f'{{"secret_key": "{PAROL}"}}'),
        ("config/settings.py", f"KALIT = '{DJANGO_KALIT}'"),  # prefiks: nomdan qat'i nazar
        ("config/settings.py", f"SECRET_KEY = env('SECRET_KEY', default='{DJANGO_KALIT}')"),
        (".env.example", f"DJANGO_SECRET_KEY={PAROL}"),
        (".env.example", f"SECRET_KEY={DJANGO_KALIT}"),
        ("docker-compose.yml", f"      SECRET_KEY: {PAROL}"),
        ("deploy/run.sh", f"export JWT_SECRET_KEY={PAROL}"),
        ("config/app.ini", f"signing_key = {PAROL}"),
    )
    OCHIQ = (
        ("config/settings.py", 'SECRET_KEY = os.environ["SECRET_KEY"]'),
        ("config/settings.py", 'SECRET_KEY = os.getenv("DJANGO_SECRET_KEY")'),
        ("config/settings.py", 'SECRET_KEY = env("DJANGO_SECRET_KEY")'),
        ("config/settings.py", "JWT_SECRET_KEY = config('JWT_SECRET_KEY')"),
        ("config/settings.py", "SECRET_KEY = 'django-insecure-<kalit>'"),
        ("config/settings.py", "# SECURITY WARNING: keep the secret key used in production secret!"),
        (".env.example", "DJANGO_SECRET_KEY="),
        (".env.example", "SECRET_KEY=<django kaliti>"),
        ("docker-compose.yml", "      SECRET_KEY: ${SECRET_KEY:?kerak}"),
        ("config.toml", "secret_key_rotation_days = 30"),
        ("README.md", "`SECRET_KEY` kodda yo'q, faqat muhit o'zgaruvchisida"),
    )

    def test_topiladi_va_qiymat_yashiriladi(self):
        for yol, qator in self.TOPILADI:
            with self.subTest(yol=yol, qator=qator):
                natija = self.m.qatorni_tekshir(yol, 1, qator)
                self.assertIsNotNone(natija)
                self.assertNotIn(PAROL, natija)
                self.assertNotIn(DJANGO_KALIT, natija)

    def test_muhitdan_oqish_va_namunalar_ochiq(self):
        for yol, qator in self.OCHIQ:
            with self.subTest(yol=yol, qator=qator):
                self.assertIsNone(self.m.qatorni_tekshir(yol, 1, qator))

    def test_settings_py_commit_bloklanadi(self):
        self.yoz("config/settings.py", f"DEBUG = False\nSECRET_KEY = '{DJANGO_KALIT}'\n")
        xabar = self.m.hook_xabari(self.repo)
        self.assertIsNotNone(xabar)
        self.assertIn("config/settings.py:2", xabar)
        self.assertNotIn(DJANGO_KALIT, xabar)


class Maskalash(unittest.TestCase):
    """A-011: kalit tanasi va qiymatning ikkinchi nusxasi ham yashiriladi."""

    def setUp(self):
        self.m = yukla(SKRIPT, "maxfiy_tekshir")

    def test_bir_qatorli_kalit_tanasi_yashiriladi(self):
        marker = "-----BEGIN " + "PRIVATE KEY-----"  # bo'laklardan: bu faylning o'zi topilma emas
        qator = '  "private_key": "' + marker + "\\n" + KALIT_TANA + '\\n-----END PRIVATE KEY-----\\n",'
        natija = self.m.qatorni_tekshir("sa.json", 5, qator)
        self.assertIsNotNone(natija)
        self.assertNotIn(KALIT_TANA[:20], natija)

    def test_qiymatning_barcha_nusxalari_yashiriladi(self):
        qator = f"docker run -e POSTGRES_PASSWORD={PAROL} -e DATABASE_URL=postgres://u:{PAROL}@db/x app"
        natija = self.m.qatorni_tekshir("README.md", 1, qator)
        self.assertIsNotNone(natija)
        self.assertNotIn(PAROL, natija)


class QoshimchaNaqshlar(unittest.TestCase):
    """A-012: PAYME_KEY, MERCHANT_KEY, ACCESS_KEY, SERVICE_ROLE_KEY, PRIVATE_KEY nomlari.
    A-013: foydalanuvchisiz ulanish satri, JWT, Authorization va .log dagi qo'shtirnoqsiz qiymat."""

    TOPILADI = (
        (".env.example", f"PAYME_KEY={PAROL}"),
        (".env.example", f"PAYME_TEST_KEY={PAROL}"),
        (".env.example", f"SUPABASE_SERVICE_ROLE_KEY={PAROL}"),
        (".env.example", f"AWS_SECRET_ACCESS_KEY={PAROL}"),
        ("docker-compose.yml", f"      CLICK_MERCHANT_KEY: {PAROL}"),
        ("config/settings.py", f'PAYME_KEY = "{PAROL}"'),
        ("sa.py", f'{{"private_key": "{PAROL}"}}'),
        (".env.example", f"REDIS_URL=redis://:{PAROL}@redis:6379/0"),
        ("app/config.py", f'REDIS = "redis://:{PAROL}@localhost:6379/0"'),
        ("web/supabase.ts", f"const KALIT = '{JWT_SOXTA}'"),
        ("app/client.py", f'headers = {{"Authorization": "Bearer {PAROL}"}}'),
        ("logs/app.log", f"GET /api/x?token={PAROL}&sahifa=2 200"),
        ("logs/app.log", f"Authorization: Basic {PAROL}"),
        ("logs/app.log.1", f"login password={PAROL} user=ali"),
    )
    OCHIQ = (
        (".env.example", "PAYME_KEY="),
        (".env.example", "PAYME_TEST_KEY=<kalit>"),
        ("docker-compose.yml", "      PAYME_KEY_FILE: /run/secrets/payme"),
        ("config/settings.py", "PAYME_KEY = os.environ['PAYME_KEY']"),
        (".env.example", "PUBLIC_KEY=ssh-ed25519"),
        ("app/config.py", 'REDIS = "redis://redis:6379/0"'),
        (".env.example", "REDIS_URL=redis://:<parol>@redis:6379/0"),
        ("app/client.py", 'headers = {"Authorization": f"Bearer {token}"}'),
        ("README.md", "`Authorization: Bearer <token>` sarlavhasi"),
        ("app/client.py", "requests.get(url, token=token_value)"),
        ("logs/app.log", "token=<yashirin> sahifa=2"),
    )

    def setUp(self):
        self.m = yukla(SKRIPT, "maxfiy_tekshir")

    def test_topiladi_va_qiymat_yashiriladi(self):
        for yol, qator in self.TOPILADI:
            with self.subTest(yol=yol, qator=qator):
                natija = self.m.qatorni_tekshir(yol, 1, qator)
                self.assertIsNotNone(natija)
                self.assertNotIn(PAROL, natija)
                self.assertNotIn(JWT_SOXTA, natija)

    def test_namuna_va_kod_ochiq(self):
        for yol, qator in self.OCHIQ:
            with self.subTest(yol=yol, qator=qator):
                self.assertIsNone(self.m.qatorni_tekshir(yol, 1, qator))


class Cli(Repo):
    """git pre-commit va `tizim saqla` yo'li: `python3 maxfiy-tekshir.py`."""

    def ishlat(self, *args):
        r = subprocess.run([sys.executable, SKRIPT, *args], cwd=self.repo, capture_output=True,
                           text=True, timeout=30, check=False)
        return r.returncode, r.stdout + r.stderr

    def test_topilma_bolsa_1_va_qiymat_chiqmaydi(self):
        self.yoz("k.yml", f"token: {GH_SOXTA}\n")
        kod, chiqish = self.ishlat()
        self.assertEqual(kod, 1, chiqish)
        self.assertNotIn(GH_SOXTA, chiqish)

    def test_toza_bolsa_0(self):
        self.yoz("migrations/env.py", "config = None\n")
        kod, chiqish = self.ishlat()
        self.assertEqual(kod, 0, chiqish)

    def test_fayl_rejimi(self):
        self.yoz("deploy/run.sh", f"export SECRET={PAROL}\n", stage=False)
        kod, chiqish = self.ishlat("deploy/run.sh")
        self.assertEqual(kod, 1, chiqish)
        self.assertNotIn(PAROL, chiqish)


class DiffYollari(Repo):
    """A-014: `+++` sarlavhasidagi bo'sh joyli va qo'shtirnoqli yo'l, mnemonicPrefix, diff.relative."""

    def test_diff_qatorlari_tab_va_qoshtirnoq(self):
        diff = ("diff --git a/my app/c.yml b/my app/c.yml\n--- /dev/null\n+++ b/my app/c.yml\t\n"
                "@@ -0,0 +1 @@\n+k: v\n"
                'diff --git "a/q\\"x.yml" "b/q\\"x.yml"\n--- /dev/null\n+++ "b/q\\"x.yml"\n'
                "@@ -0,0 +1 @@\n+k: w\n"
                'diff --git "a/t\\303\\251.yml" "b/t\\303\\251.yml"\n--- /dev/null\n+++ "b/t\\303\\251.yml"\n'
                "@@ -0,0 +1 @@\n+k: z\n")
        self.assertEqual(list(self.m.diff_qatorlari(diff)),
                         [("my app/c.yml", 1, "k: v"), ('q"x.yml', 1, "k: w"), ("té.yml", 1, "k: z")])

    def test_bosh_joyli_papkadagi_andoza_va_compose(self):
        self.yoz("my app/.env.example", f"DB_PASSWORD={PAROL}\n")
        self.yoz("my app/docker-compose.yml", f"services:\n  db:\n    environment:\n      POSTGRES_PASSWORD: {PAROL}\n")
        xabar = self.m.hook_xabari(self.repo)
        self.assertIsNotNone(xabar)
        self.assertIn("my app/.env.example:1", xabar)
        self.assertIn("my app/docker-compose.yml:4", xabar)
        self.assertNotIn(PAROL, xabar)

    def test_mnemonic_prefix(self):
        self.git("config", "diff.mnemonicPrefix", "true")
        self.yoz(".env.example", f"DB_PASSWORD={PAROL}\n")
        xabar = self.m.hook_xabari(self.repo)
        self.assertIsNotNone(xabar)
        self.assertIn(" .env.example:1", "\n " + xabar.replace("\n", "\n "))
        self.assertNotIn("i/.env.example", xabar)

    def test_diff_relative_ichki_papkadan(self):
        self.git("config", "diff.relative", "true")
        self.yoz("sub/a.txt", "x\n")
        self.yoz("app.py", f'X = "{GH_SOXTA}"\n')
        xabar = self.m.hook_xabari(os.path.join(self.repo, "sub"))
        self.assertIsNotNone(xabar, "sub/ dan commit'da ildizdagi app.py ham tekshirilishi kerak")
        self.assertIn("app.py:1", xabar)


class CommitArgumentlari(Repo):
    """A-017: `commit_tahlili` jadvali va `-a`, `-- yo'l` takrorlash yo'li."""

    def test_commit_tahlili(self):
        jadval = (
            (["-am", "x"], (True, [])),
            (["-a", "-m", "x"], (True, [])),
            (["-m", "x", "--all"], (True, [])),
            (["-mXabar"], (False, [])),
            (["--message", "x", "b.py"], (False, ["b.py"])),
            (["-m", "x", "--", "a.py", "-b.py"], (False, ["a.py", "-b.py"])),
            (["-F", "xabar.txt", "c.py"], (False, ["c.py"])),
            (["-Fm"], (False, [])),
            (["-sm", "x"], (False, [])),
        )
        for args, kutilgan in jadval:
            with self.subTest(args=args):
                self.assertEqual(self.m.commit_tahlili(args), kutilgan)

    def test_commit_a_kuzatiladigan_fayldagi_token(self):
        self.yoz("app.py", "x = 1\n")
        self.git("commit", "-q", "-m", "app")
        self.yoz("app.py", f'X = "{GH_SOXTA}"\n', stage=False)
        xabar = self.m.hook_xabari(self.repo, [], ["-am", "x"])
        self.assertIsNotNone(xabar)
        self.assertNotIn(GH_SOXTA, xabar)
        self.assertEqual(self.git("diff", "--cached", "--name-only"), "", "haqiqiy indeks o'zgarmasligi kerak")

    def test_commit_yol_bilan(self):
        self.yoz("b.py", "y = 1\n")
        self.git("commit", "-q", "-m", "b")
        self.yoz("b.py", f'Y = "{GH_SOXTA}"\n', stage=False)
        self.assertIsNotNone(self.m.hook_xabari(self.repo, [], ["-m", "x", "--", "b.py"]))
        self.assertIsNone(self.m.hook_xabari(self.repo, [], ["-m", "x"]), "stage qilinmagan: commit'ga kirmaydi")


class CliRejimlari(Repo):
    """A-015, A-016, A-017: `<fayl>`, `--hammasi` va `--tarix` rejimlari."""

    def ishlat(self, *args):
        r = subprocess.run([sys.executable, SKRIPT, *args], cwd=self.repo, capture_output=True,
                           text=True, timeout=60, check=False)
        return r.returncode, r.stdout + r.stderr

    def katta_matn(self, nom, stage):
        qator = "2026-11-28 12:00:00 INFO so'rov bajarildi\n"
        self.yoz(nom, qator * (3 * 1024 * 1024 // len(qator)) + f"SECRET_KEY = '{PAROL}'\n", stage=stage)

    def test_katta_fayl_tekshirilmadi_2(self):
        self.katta_matn("app.log", stage=False)
        kod, chiqish = self.ishlat("app.log")
        self.assertEqual(kod, 2, chiqish)
        self.assertIn("tekshirilmadi", chiqish)
        self.assertIn("split -C 2M", chiqish)
        self.assertNotIn(PAROL, chiqish)

    def test_ikkilik_va_yoq_fayl_2(self):
        with open(os.path.join(self.repo, "a.bin"), "wb") as f:
            f.write(b"\x00\x01" * 100)
        for nom in ("a.bin", "yoq.txt"):
            with self.subTest(nom=nom):
                kod, chiqish = self.ishlat(nom)
                self.assertEqual(kod, 2, chiqish)
                self.assertIn("tekshirilmadi", chiqish)

    def test_fayl_rejimida_topilma_1(self):
        self.yoz("ok.log", f"SECRET_KEY = '{PAROL}'\n", stage=False)
        kod, chiqish = self.ishlat("ok.log")
        self.assertEqual(kod, 1, chiqish)
        self.assertNotIn(PAROL, chiqish)

    def test_hammasi_kuzatiladigan_env(self):
        self.yoz(".env", "DEBUG=1\n")
        kod, chiqish = self.ishlat("--hammasi")
        self.assertEqual(kod, 1, chiqish)
        self.assertIn(".env  `.env` fayli", chiqish)

    def test_hammasi_dist_va_vendor_ichidagi_env(self):
        self.yoz("dist/.env", "DEBUG=1\n")
        self.yoz("vendor/x/.env.local", "DEBUG=1\n")
        kod, chiqish = self.ishlat("--hammasi")
        self.assertEqual(kod, 1, chiqish)
        self.assertIn("dist/.env", chiqish)
        self.assertIn("vendor/x/.env.local", chiqish)

    def test_hammasi_otkazilganlar_aytiladi(self):
        self.yoz("vendor/lib/k.py", f'X = "{GH_SOXTA}"\n')
        self.katta_matn("db/dump.sql", stage=True)
        kod, chiqish = self.ishlat("--hammasi")
        self.assertEqual(kod, 0, chiqish)
        self.assertIn("tekshirilmadi: 2 ta fayl", chiqish)
        self.assertIn("db/dump.sql", chiqish)
        self.assertNotIn(GH_SOXTA, chiqish)
        self.assertNotIn(PAROL, chiqish)

    def test_tarix_ochirilgan_token_va_env(self):
        self.yoz("app.py", f'X = "{GH_SOXTA}"\n')
        self.yoz(".env", "DEBUG=1\n")
        self.yoz("dist/.env.production", "DEBUG=1\n")
        self.git("commit", "-q", "-m", "xato")
        self.git("rm", "-q", "--cached", ".env", "dist/.env.production")
        self.yoz("app.py", "X = None\n")
        self.git("commit", "-q", "-m", "tozalandi")
        kod, chiqish = self.ishlat("--tarix")
        self.assertEqual(kod, 1, chiqish)
        self.assertIn("app.py:1  GitHub token", chiqish)
        self.assertIn(".env  `.env` fayli", chiqish)
        self.assertIn("dist/.env.production", chiqish)
        self.assertNotIn(GH_SOXTA, chiqish)

    def test_tarix_merge_konflikt_yechimi(self):
        """A-077: token faqat merge commit'ida (konflikt yechimida), ikkala ota-commit'da yo'q."""
        self.yoz("app.py", "X = 0\n")
        self.git("commit", "-q", "-m", "asos")
        self.git("switch", "-q", "-c", "feat/y")
        self.yoz("app.py", "X = 2\n")
        self.git("commit", "-q", "-m", "y")
        self.git("switch", "-q", "feat/x")
        self.yoz("app.py", "X = 1\n")
        self.git("commit", "-q", "-m", "x")
        r = subprocess.run(["git", "-C", self.repo, "merge", "-q", "feat/y"], capture_output=True,
                           text=True, timeout=20, check=False)
        self.assertNotEqual(r.returncode, 0, "konflikt kutilgan edi")
        self.yoz("app.py", f'X = "{GH_SOXTA}"\n')
        self.git("commit", "-q", "--no-edit")
        kod, chiqish = self.ishlat("--tarix")
        self.assertEqual(kod, 1, chiqish)
        self.assertIn("app.py:1  GitHub token", chiqish)
        self.assertNotIn(GH_SOXTA, chiqish)

    def test_tarix_toza_0(self):
        self.yoz("app.py", "x = 1\n")
        self.git("commit", "-q", "-m", "toza")
        kod, chiqish = self.ishlat("--tarix")
        self.assertEqual(kod, 0, chiqish)


if __name__ == "__main__":
    unittest.main(argv=sys.argv[:1] + sys.argv[1:], verbosity=2 if "-v" in sys.argv else 1)
