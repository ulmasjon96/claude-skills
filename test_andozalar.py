#!/usr/bin/env python3
"""Andozalardagi skriptlar testi (faqat Python stdlib): skills/backup/andozalar/backup.sh,
tiklash-sinov.sh (soxta docker bilan), deploy andozalarining o'zaro mosligi (compose, nginx,
Dockerfile, deploy SKILL.md).

backup.sh vaqtinchalik papkada soxta `docker`, `age` va `rclone` bilan ishga tushiriladi: haqiqiy
baza, kalit va tashqi joy ishlatilmaydi. Soxta rclone chaqiruvlarini logga yozadi, `listremotes`
da faqat `b2:` ni qaytaradi, RCLONE_DELETE_XATO berilsa `delete` da yiqiladi (append-only joy).

Ishga tushirish (repo ildizidan):
  python3 test_andozalar.py        # `tizim tekshir` ham shuni chaqiradi
  python3 test_andozalar.py -v     # har bir holat

Exit kodi: 0 bo'lsa, hammasi o'tdi. 1 bo'lsa, kamida bitta holat yiqildi.
"""

import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

REPO = os.path.dirname(os.path.abspath(__file__))
BACKUP_SH = os.path.join(REPO, "skills", "backup", "andozalar", "backup.sh")
DEPLOY = os.path.join(REPO, "skills", "deploy")
TIKLASH_SH = os.path.join(REPO, "skills", "backup", "andozalar", "tiklash-sinov.sh")
# Rasmiy postgres image'i init paytida vaqtinchalik serverni faqat unix socket'da ko'taradi: socket
# orqali pg_isready darhol 0 qaytaradi, TCP (-h 127.0.0.1) esa haqiqiy server tayyor bo'lganda
# (3-chaqiriqdan). pg_restore undan oldin yiqiladi. Chaqiriqlar soni vaqt o'rnida.
TIKLASH_STUBLAR = {
    "docker": '#!/bin/sh\nn_fayl="$DOCKER_HOLAT/n"\ncase "$1" in\n'
              '  run) echo soxta-id ;;\n'
              '  exec)\n'
              '    case "$*" in\n'
              '      *pg_isready*)\n'
              '        n=$(cat "$n_fayl" 2>/dev/null || echo 0); n=$((n + 1)); echo "$n" > "$n_fayl"\n'
              '        case "$*" in *"-h 127.0.0.1"*) [ "$n" -ge 3 ] ;; *) exit 0 ;; esac ;;\n'
              '      *pg_restore*)\n'
              '        cat >/dev/null; n=$(cat "$n_fayl" 2>/dev/null || echo 0)\n'
              '        [ "$n" -ge 3 ] || { echo "server hali init holatida" >&2; exit 1; } ;;\n'
              '      *psql*) cat >/dev/null; echo "public,users,3" ;;\n'
              '    esac ;;\n'
              'esac\n',
    "age": '#!/bin/sh\nfor a; do f=$a; done\ncat "$f"\n',  # oxirgi argument: shifrlangan fayl
    "sleep": "#!/bin/sh\nexit 0\n",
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


def oqi(*qismlar):
    with open(os.path.join(*qismlar), encoding="utf-8") as f:
        return f.read()


def compose_servislari(matn):
    """docker-compose.prod.yml dagi servislar: {nom: blok matni} (faqat stdlib, oddiy qatorlar)."""
    servislar, joriy, ichida = {}, None, False
    for q in matn.splitlines():
        if re.match(r"^\S", q):
            ichida, joriy = q.startswith("services:"), None
        elif ichida and (m := re.match(r"^  ([A-Za-z0-9_-]+):\s*$", q)):
            joriy = m.group(1)
            servislar[joriy] = ""
        elif joriy:
            servislar[joriy] += q + "\n"
    return servislar


def nginx_location(matn, naqsh):
    """`location <naqsh> { ... }` bloki matni yoki None."""
    m = re.search(r"location\s+" + naqsh + r"\s*\{([^}]*)\}", matn)
    return m.group(1) if m else None
STUBLAR = {
    # pg_dump: 4 KB (MIN_HAJM dan katta), psql: jadvallar ro'yxati.
    "docker": '#!/bin/sh\ncase "$*" in\n'
              '  *pg_dump*) [ -z "${PGDUMP_XATO:-}" ] || exit 1; head -c 4096 /dev/zero | tr "\\0" x ;;\n'
              '  *psql*) [ -z "${PSQL_XATO:-}" ] || exit 1; echo "public,users,3" ;;\nesac\n',
    # Telegram xabarlari soni: har chaqiruv bitta qator (URL stdin'dagi config'da, logga yozilmaydi).
    "curl": '#!/bin/sh\ncat >/dev/null\necho chaqirildi >> "$CURL_LOG"\n',
    "age": "#!/bin/sh\ncat\n",
    # Haqiqiy tar, TAR_KOD berilsa shu kod bilan chiqadi (1: "file changed as we read it").
    "tar": '#!/bin/sh\n"$REAL_TAR" "$@"; k=$?\n[ -z "${TAR_KOD:-}" ] || exit "$TAR_KOD"\nexit "$k"\n',
    "rclone": '#!/bin/sh\necho "$*" >> "$RCLONE_LOG"\ncase "$1" in\n'
              '  listremotes) printf "b2:\\n" ;;\n'
              '  delete) [ -z "${RCLONE_DELETE_XATO:-}" ] || exit 1 ;;\nesac\n',
}


class BackupSh(unittest.TestCase):
    def setUp(self):
        if not shutil.which("bash") or not shutil.which("flock"):
            self.skipTest("bash yoki flock topilmadi")
        self.tmp = tempfile.mkdtemp(prefix="backup-test-")
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        bin_papka = os.path.join(self.tmp, "bin")
        os.makedirs(bin_papka)
        for nom, matn in STUBLAR.items():
            yol = os.path.join(bin_papka, nom)
            with open(yol, "w", encoding="utf-8") as f:
                f.write(matn)
            os.chmod(yol, 0o755)
        loyiha = os.path.join(self.tmp, "loyiha")
        os.makedirs(loyiha)
        kalitlar = os.path.join(self.tmp, "recipients.txt")
        with open(kalitlar, "w", encoding="utf-8") as f:
            f.write("age1soxtakalit\n")
        self.backup_dir = os.path.join(self.tmp, "backups")
        self.rclone_log = os.path.join(self.tmp, "rclone.log")
        self.muhit = {
            "PATH": f"{bin_papka}:{os.environ.get('PATH', '/usr/bin:/bin')}",
            "HOME": self.tmp,
            "LANG": "C.UTF-8",
            "LOYIHA": "sinov",
            "LOYIHA_PAPKA": loyiha,
            "BACKUP_DIR": self.backup_dir,
            "BACKUP_AGE_RECIPIENTS": kalitlar,
            "RCLONE_LOG": self.rclone_log,
            "GIT_CEILING_DIRECTORIES": self.tmp,
            "GIT_CONFIG_NOSYSTEM": "1",
            "REAL_TAR": shutil.which("tar") or "/bin/tar",
        }

    def ishlat(self, **qoshimcha):
        """backup.sh ni ishga tushiradi: (exit kodi, chiqish, rclone buyruqlari)."""
        r = subprocess.run(["bash", BACKUP_SH], env={**self.muhit, **qoshimcha}, capture_output=True,
                           text=True, timeout=60, check=False)
        rclone = []
        if os.path.exists(self.rclone_log):
            with open(self.rclone_log, encoding="utf-8") as f:
                rclone = [q.split()[0] for q in f if q.strip()]
        return r.returncode, r.stdout + r.stderr, rclone

    def muvaffaqiyat(self):
        return os.path.exists(os.path.join(self.backup_dir, "oxirgi-muvaffaqiyat"))

    def test_tashqi_nusxa_eski_nusxalarni_ozi_ochirmaydi(self):
        kod, chiqish, rclone = self.ishlat(RCLONE_REMOTE="b2:bucket/sinov")
        self.assertEqual(kod, 0, chiqish)
        self.assertIn("copy", rclone)
        self.assertIn("check", rclone)
        self.assertNotIn("delete", rclone, "RCLONE_PRUNE siz tashqi nusxalar o'chirilmasligi kerak")

    def test_prune_yoqilsa_eski_nusxalar_ochiriladi(self):
        kod, chiqish, rclone = self.ishlat(RCLONE_REMOTE="b2:bucket/sinov", RCLONE_PRUNE="1")
        self.assertEqual(kod, 0, chiqish)
        self.assertIn("delete", rclone)

    def test_append_only_joyda_ochirish_backupni_yiqitmaydi(self):
        kod, chiqish, _ = self.ishlat(RCLONE_REMOTE="b2:bucket/sinov", RCLONE_PRUNE="1",
                                      RCLONE_DELETE_XATO="1")
        self.assertEqual(kod, 0, chiqish)
        self.assertTrue(self.muvaffaqiyat(), chiqish)
        self.assertIn("OGOHLANTIRISH", chiqish)

    def test_tashqi_joy_yoq_bolsa_xato(self):
        kod, chiqish, _ = self.ishlat()
        self.assertEqual(kod, 1, chiqish)
        self.assertFalse(self.muvaffaqiyat(), "tashqi nusxasiz muvaffaqiyat yozilmasligi kerak (B-03)")
        self.assertIn("BACKUP_FAQAT_LOKAL", chiqish)

    def test_faqat_lokal_ataylab_berilsa_muvaffaqiyat(self):
        kod, chiqish, rclone = self.ishlat(BACKUP_FAQAT_LOKAL="1")
        self.assertEqual(kod, 0, chiqish)
        self.assertTrue(self.muvaffaqiyat(), chiqish)
        self.assertEqual(rclone, [])

    def test_rclone_configida_remote_yoq_bolsa_boshida_xato(self):
        kod, chiqish, rclone = self.ishlat(RCLONE_REMOTE="yoq:bucket/sinov")
        self.assertEqual(kod, 1, chiqish)
        self.assertIn("yoq", chiqish)
        self.assertNotIn("copy", rclone, "remote topilmasa nusxa olishga o'tilmasligi kerak")
        self.assertFalse(os.path.isdir(self.backup_dir) and any(
            n.startswith("20") for n in os.listdir(self.backup_dir)), "dump qilinmasligi kerak")

    def manifest(self):
        papka = next(n for n in os.listdir(self.backup_dir) if n.startswith("20"))
        return oqi(self.backup_dir, papka, "manifest.txt")

    def media(self):
        papka = os.path.join(self.tmp, "media")
        for nom in ("a.jpg", "ichki/b.jpg"):
            os.makedirs(os.path.dirname(os.path.join(papka, nom)), exist_ok=True)
            with open(os.path.join(papka, nom), "w", encoding="utf-8") as f:
                f.write("x\n")
        return papka

    def test_funksiya_ichidagi_xato_loglanadi(self):
        # set -E siz ERR trap dc() funksiyasiga o'tmaydi: psql yiqilsa "XATO" logi va xabar yo'q (A-268).
        kod, chiqish, _ = self.ishlat(BACKUP_FAQAT_LOKAL="1", PSQL_XATO="1")
        self.assertEqual(kod, 1, chiqish)
        self.assertIn("XATO", chiqish)
        self.assertFalse(self.muvaffaqiyat())

    def test_manifest_versiyasi_boshqa_egali_repoda(self):
        # Skript root bilan, repo esa deploy foydalanuvchisiniki: git "dubious ownership" deydi (A-269).
        loyiha = self.muhit["LOYIHA_PAPKA"]
        git = ["git", "-C", loyiha, "-c", "user.name=t", "-c", "user.email=t@misol.uz", "-c",
               "commit.gpgsign=false"]
        subprocess.run(["git", "init", "-q", loyiha], check=True, env=self.muhit, timeout=20)
        subprocess.run([*git, "commit", "-q", "--allow-empty", "-m", "x"], check=True, env=self.muhit, timeout=20)
        hash_ = subprocess.run([*git, "rev-parse", "--short", "HEAD"], check=True, capture_output=True,
                               text=True, env=self.muhit, timeout=20).stdout.strip()
        kod, chiqish, _ = self.ishlat(BACKUP_FAQAT_LOKAL="1", GIT_TEST_ASSUME_DIFFERENT_OWNER="1")
        self.assertEqual(kod, 0, chiqish)
        self.assertIn(f"versiya={hash_}", self.manifest())

    def test_media_ozgarib_tursa_backup_bekor_bolmaydi(self):
        # GNU tar "file changed as we read it" da 1 qaytaradi: pipefail tayyor dump'ni ham o'chirardi (A-270).
        kod, chiqish, _ = self.ishlat(BACKUP_FAQAT_LOKAL="1", MEDIA_DIR=self.media(), TAR_KOD="1")
        self.assertEqual(kod, 0, chiqish)
        self.assertTrue(self.muvaffaqiyat(), chiqish)
        self.assertIn("OGOHLANTIRISH", chiqish)
        self.assertIn("media_fayllar=2", self.manifest())

    def test_media_arxivi_yiqilsa_xato(self):
        kod, chiqish, _ = self.ishlat(BACKUP_FAQAT_LOKAL="1", MEDIA_DIR=self.media(), TAR_KOD="2")
        self.assertEqual(kod, 1, chiqish)
        self.assertFalse(self.muvaffaqiyat())

    def test_pg_dump_quvuri_yiqilsa_bitta_xabar(self):
        # set -E da ERR trap quvur elementining subshell'iga ham o'tadi: dc yiqilsa, xato() avval
        # subshell'da, keyin pipefail bilan asosiy shell'da yana ishlaydi va ikki xabar ketadi (A-191).
        curl_log = os.path.join(self.tmp, "curl.log")
        kod, chiqish, _ = self.ishlat(BACKUP_FAQAT_LOKAL="1", PGDUMP_XATO="1", CURL_LOG=curl_log,
                                      ALERT_BOT_TOKEN="1:soxta", ALERT_CHAT_ID="1")
        self.assertEqual(kod, 1, chiqish)
        self.assertFalse(self.muvaffaqiyat())
        self.assertEqual(chiqish.count("XATO"), 1, chiqish)
        with open(curl_log, encoding="utf-8") as f:
            self.assertEqual(len(f.readlines()), 1, "Telegram'ga bitta xabar ketishi kerak")




class TiklashSinov(unittest.TestCase):
    """tiklash-sinov.sh: vaqtinchalik PostgreSQL haqiqatan tayyor bo'lgach tiklaydi (A-119)."""

    def setUp(self):
        for vosita in ("bash", "sha256sum", "join"):
            if not shutil.which(vosita):
                self.skipTest(f"{vosita} topilmadi")
        self.tmp = tempfile.mkdtemp(prefix="tiklash-test-")
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        bin_papka = os.path.join(self.tmp, "bin")
        holat = os.path.join(self.tmp, "holat")
        self.nusxa = os.path.join(self.tmp, "nusxa")
        for papka in (bin_papka, holat, self.nusxa):
            os.makedirs(papka)
        for nom, matn in TIKLASH_STUBLAR.items():
            yol = os.path.join(bin_papka, nom)
            with open(yol, "w", encoding="utf-8") as f:
                f.write(matn)
            os.chmod(yol, 0o755)
        fayllar = {"db.dump.age": "soxta dump\n", "jadvallar.csv": "public,users,3\n",
                   "manifest.txt": "loyiha=sinov\nsana=2026-01-01\nversiya=16\n"}
        for nom, matn in fayllar.items():
            with open(os.path.join(self.nusxa, nom), "w", encoding="utf-8") as f:
                f.write(matn)
        with open(os.path.join(self.nusxa, "SHA256SUMS"), "w", encoding="utf-8") as f:
            subprocess.run(["sha256sum", *sorted(fayllar)], cwd=self.nusxa, stdout=f, check=True, timeout=20)
        kalit = os.path.join(self.tmp, "kalit.txt")
        with open(kalit, "w", encoding="utf-8") as f:
            f.write("AGE-SECRET-KEY-SOXTA\n")
        self.muhit = {"PATH": f"{bin_papka}:{os.environ.get('PATH', '/usr/bin:/bin')}", "HOME": self.tmp,
                      "LANG": "C.UTF-8", "AGE_IDENTITY": kalit, "PG_IMAGE": "postgres:16",
                      "DOCKER_HOLAT": holat,
                      # mktemp shu yerga yozadi: sandbox /tmp ga yozishni yopadi, faqat $TMPDIR ochiq.
                      "TMPDIR": self.tmp}

    def test_restore_faqat_server_tayyor_bolganda(self):
        r = subprocess.run(["bash", TIKLASH_SH, self.nusxa], env=self.muhit, capture_output=True, text=True,
                           stdin=subprocess.DEVNULL, timeout=60, check=False)
        chiqish = r.stdout + r.stderr
        self.assertEqual(r.returncode, 0, chiqish)
        self.assertRegex(chiqish, r"pg_restore\s+✅")
        self.assertIn("SINOV O'TDI", chiqish)

    def test_production_serverda_ishlamaydi(self):
        # APP_ENV va BACKUP_PROD_HOST .env da, serverdagi interaktiv shell'da esa yo'q: himoya serverdagi
        # belgi fayli (backup.service EnvironmentFile) bo'yicha ishlaydi (A-272).
        belgi = os.path.join(self.tmp, "backup.env")
        open(belgi, "w", encoding="utf-8").close()
        r = subprocess.run(["bash", TIKLASH_SH, self.nusxa], env={**self.muhit, "PROD_BELGI": belgi},
                           capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=60, check=False)
        chiqish = r.stdout + r.stderr
        self.assertEqual(r.returncode, 2, chiqish)
        self.assertIn("production", chiqish)

    def test_media_symlink_backup_bilan_bir_xil_sanaladi(self):
        # backup.sh katalog bo'lmagan har yozuvni (symlink ham) sanaydi, sinov esa faqat `-` (oddiy fayl)
        # bilan boshlanganlarini: symlink bo'lsa sog' backup "❌ Media fayllar" chiqardi (A-190).
        media = os.path.join(self.tmp, "media")
        os.makedirs(os.path.join(media, "ichki"))
        with open(os.path.join(media, "a.jpg"), "w", encoding="utf-8") as f:
            f.write("x\n")
        os.symlink("a.jpg", os.path.join(media, "ichki", "havola.jpg"))
        # age soxtasi faylni o'zgarishsiz chiqaradi: media.tar.age = oddiy tar
        subprocess.run(["tar", "-C", media, "-cf", os.path.join(self.nusxa, "media.tar.age"), "."],
                       check=True, timeout=20)
        with open(os.path.join(self.nusxa, "manifest.txt"), "a", encoding="utf-8") as f:
            f.write("media_fayllar=2\n")  # backup.sh hisobi: a.jpg va havola.jpg
        nomlar = ["db.dump.age", "jadvallar.csv", "manifest.txt", "media.tar.age"]
        with open(os.path.join(self.nusxa, "SHA256SUMS"), "w", encoding="utf-8") as f:
            subprocess.run(["sha256sum", *nomlar], cwd=self.nusxa, stdout=f, check=True, timeout=20)
        r = subprocess.run(["bash", TIKLASH_SH, self.nusxa], env=self.muhit, capture_output=True, text=True,
                           stdin=subprocess.DEVNULL, timeout=60, check=False)
        chiqish = r.stdout + r.stderr
        self.assertEqual(r.returncode, 0, chiqish)
        self.assertRegex(chiqish, r"Media fayllar\s+✅ 2 ta")


class PgIsready(unittest.TestCase):
    def test_andozalarda_pg_isready_tcp_orqali(self):
        # Init paytidagi vaqtinchalik server faqat socket'da: TCP'siz pg_isready uni "tayyor" deydi
        # (A-119: tiklash-sinov.sh, compose; A-303: CI servisi).
        topildi = 0
        for ildiz, _, fayllar in os.walk(os.path.join(REPO, "skills")):
            if os.path.basename(ildiz) != "andozalar":
                continue
            for nom in sorted(fayllar):
                for raqam, qator in enumerate(oqi(ildiz, nom).splitlines(), start=1):
                    if "pg_isready" in qator and not qator.lstrip().startswith("#"):
                        topildi += 1
                        with self.subTest(fayl=os.path.relpath(os.path.join(ildiz, nom), REPO), qator=raqam):
                            self.assertIn("-h 127.0.0.1", qator)
        self.assertGreaterEqual(topildi, 3)


class BackupSkill(unittest.TestCase):
    def test_majburiy_ozgaruvchilar_env_example_royxatida(self):
        # backup.sh `${X:?}` bilan talab qiladigan har o'zgaruvchi backup.env andozasida bo'lishi kerak,
        # aks holda ko'rsatma bo'yicha sozlangan servis yiqiladi (A-122). backup.service faqat
        # /etc/<loyiha>/backup.env ni o'qiydi: ALERT_* ilova .env ida qolsa, xato xabari jim yo'qoladi (A-188).
        majburiy = set(re.findall(r"\$\{([A-Z_]+):\?", oqi(BACKUP_SH)))
        self.assertTrue(majburiy)
        andoza = os.path.join(REPO, "skills", "backup", "andozalar", "backup.env.example")
        self.assertTrue(os.path.isfile(andoza), "andozalar/backup.env.example yo'q")
        nomlar = set(re.findall(r"(?m)^([A-Z_]+)=", oqi(andoza)))
        kerak = majburiy | {"RCLONE_REMOTE", "RCLONE_CONFIG", "ALERT_BOT_TOKEN", "ALERT_CHAT_ID", "BACKUP_PING_URL"}
        self.assertFalse(kerak - nomlar, f"backup.env.example da yo'q: {sorted(kerak - nomlar)}")
        self.assertIn("backup.env.example", oqi(REPO, "skills", "backup", "SKILL.md"))

    def test_unit_start_timeout(self):
        # Type=oneshot da start timeout o'chiq: osilgan pg_dump unit'ni cheksiz "activating" da ushlaydi,
        # keyingi kechalar backup ishlamaydi (A-271).
        unit = oqi(REPO, "skills", "backup", "andozalar", "backup.service")
        self.assertRegex(unit, r"(?m)^Type=oneshot$")
        self.assertRegex(unit, r"(?m)^TimeoutStartSec=\d+")


class ShablonDeploy(unittest.TestCase):
    """shablonlar/*.md dagi deploy qatorlari: `uv sync --frozen --no-dev` bor bullet."""

    def setUp(self):
        papka = os.path.join(REPO, "shablonlar")
        self.shablonlar = {nom: oqi(papka, nom) for nom in sorted(os.listdir(papka)) if nom.endswith(".md")}
        self.deploy = {nom: q for nom, matn in self.shablonlar.items()
                       for q in matn.splitlines() if "uv sync --frozen --no-dev" in q}
        self.django = {nom: matn for nom, matn in self.shablonlar.items() if "manage.py" in matn}
        self.assertGreaterEqual(len(self.deploy), 5)
        self.assertGreaterEqual(len(self.django), 3)

    def test_uv_run_dev_boglamliklarni_qaytarmaydi(self):
        # `uv sync --no-dev` dan keyingi oddiy `uv run` muhitni dev guruhi bilan qayta sinxronlaydi (A-037).
        for nom, qator in self.deploy.items():
            with self.subTest(shablon=nom):
                self.assertNotRegex(qator, r"uv run (?!--no-sync)")

    def test_django_prod_sozlamasi_bilan(self):
        # manage.py dev sozlamasini standart qiladi: check --deploy va deploy buyruqlari prod modulida (A-038).
        for nom, matn in self.django.items():
            with self.subTest(shablon=nom):
                self.assertTrue("DJANGO_SETTINGS_MODULE=config.settings.prod" in matn, "prod sozlamasi yozilmagan")
                for buyruq in re.findall(r"`([^`]*manage\.py check --deploy[^`]*)`", matn):
                    self.assertIn("DJANGO_SETTINGS_MODULE=config.settings.prod ", buyruq)

    def test_django_tarjimalar_deployda_kompilyatsiya(self):
        # locale/ bor, *.mo esa git'da yo'q: deploy'da compilemessages bo'lmasa tarjima ishlamaydi (A-040).
        for nom, matn in self.django.items():
            if "locale/" in matn:
                with self.subTest(shablon=nom):
                    self.assertIn("compilemessages", self.deploy[nom])


class NpxYuklamaydi(unittest.TestCase):
    def test_shablon_buyruqlarida_npx_no(self):
        # TTY bo'lmasa `npx <vosita>` paketni so'ramasdan yuklaydi, lokal typescript bo'lmasa `npx tsc`
        # boshqa paketni o'rnatadi. `npx --no` faqat node_modules/.bin dagi vositani ishlatadi (A-042).
        fayllar = [os.path.join("shablonlar", n) for n in sorted(os.listdir(os.path.join(REPO, "shablonlar")))]
        fayllar.append(os.path.join("skills", "yangi-loyiha", "SKILL.md"))
        topildi = 0
        for fayl in fayllar:
            for raqam, qator in enumerate(oqi(REPO, fayl).splitlines(), start=1):
                for buyruq in re.findall(r"`npx ([^`]*)`", qator):
                    topildi += 1
                    with self.subTest(fayl=fayl, qator=raqam):
                        self.assertTrue(buyruq == "--no" or buyruq.startswith("--no "), f"`npx {buyruq}`")
        self.assertGreaterEqual(topildi, 10)


class MonorepoSkelet(unittest.TestCase):
    def test_har_qism_turining_andozalari_bor(self):
        # Root .gitignore va .env.example qism turlarining andozalaridan yig'iladi: andozasi yo'q tur
        # (masalan, django-api) bo'lsa, Claude uni to'qiydi yoki qismni tashlab ketadi (A-061).
        fayllar = os.path.join(REPO, "skills", "yangi-loyiha", "fayllar")
        matn = oqi(REPO, "skills", "yangi-loyiha", "monorepo-skelet.md")
        jadval = matn[matn.index("## 1."):matn.index("## 2.")]
        qatorlar = [[k.strip() for k in q.strip().strip("|").split("|")] for q in jadval.splitlines() if q.startswith("|")]
        sarlavha, qismlar = qatorlar[0], qatorlar[2:]
        self.assertIn("Andoza turi", sarlavha, "1-bo'lim jadvalida qism turi (andoza) ustuni yo'q")
        ustun = sarlavha.index("Andoza turi")
        self.assertGreaterEqual(len(qismlar), 5)
        for qism in qismlar:
            tur = qism[ustun].strip("`")
            with self.subTest(qism=qism[0], tur=tur):
                self.assertTrue(os.path.isfile(os.path.join(fayllar, "gitignore", f"{tur}.gitignore")))
                self.assertTrue(os.path.isfile(os.path.join(fayllar, "env-example", f"{tur}.env.example")))


class FormatterConfiglar(unittest.TestCase):
    def test_eslint_sayt_cjs_commonjs_va_node(self):
        # `.cjs` (tailwind.config.cjs, postcss.config.cjs) Node'da CommonJS bilan ishlaydi: ular
        # `sourceType: "module"` va faqat brauzer globals bilan tahlil qilinsa, `module.exports`
        # `no-undef` beradi va post-format har tahrirda qaytaradi (A-140).
        matn = oqi(REPO, "skills", "yangi-loyiha", "fayllar", "formatter", "eslint-sayt.config.mjs")
        bloklar = re.findall(r"\{\s*files:\s*\[([^\]]*)\](.*?)\n  \}", matn, re.DOTALL)
        self.assertGreaterEqual(len(bloklar), 2, "brauzer va .cjs uchun alohida bloklar kerak")
        self.assertTrue(any("cjs" in fayllar for fayllar, _ in bloklar), ".cjs bloki yo'q")
        for fayllar, tana in bloklar:
            with self.subTest(files=fayllar):
                if "cjs" in fayllar:
                    self.assertIn('sourceType: "commonjs"', tana)
                    self.assertIn("globals.node", tana)
                    self.assertNotIn('sourceType: "module"', tana)
                if 'sourceType: "module"' in tana:
                    self.assertNotIn("cjs", fayllar)


class CiActionPin(unittest.TestCase):
    def test_uchinchi_tomon_actionlari_sha_bilan(self):
        # actions/* dan tashqari action o'zgaruvchan teg bilan ulansa, teg ko'chirilganda begona kod CI'da
        # repo huquqlari bilan ishlaydi. Izohdagi (ixtiyoriy) qadamlar ham shu qoidada (A-072).
        papka = os.path.join(REPO, "skills", "ci", "andozalar")
        topildi = []
        for nom in sorted(os.listdir(papka)):
            for raqam, qator in enumerate(oqi(papka, nom).splitlines(), start=1):
                m = re.search(r"uses:\s*([\w.-]+)/([\w.-]+)@(\S+)", qator)
                if not m or m.group(1) == "actions":
                    continue
                topildi.append(f"{m.group(1)}/{m.group(2)}")
                with self.subTest(fayl=nom, qator=raqam):
                    self.assertRegex(m.group(3), r"^(<[A-Z_]+_SHA>|[0-9a-f]{40})$")
                    self.assertRegex(qator, r"@\S+ # \S+")
        self.assertIn("golangci/golangci-lint-action", topildi, "ci.yml da golangci-lint qadami andozasi yo'q")

    def test_job_vaqt_chegarasi_va_main_bekor_qilinmaydi(self):
        # Standart chegara 360 daqiqa; main'ga ketma-ket merge'da birinchi commit tekshiruvsiz qolmasin (A-216, A-218).
        papka = os.path.join(REPO, "skills", "ci", "andozalar")
        for nom in ("ci.yml", "ci-monorepo.yml"):
            with self.subTest(fayl=nom):
                matn = oqi(papka, nom)
                self.assertEqual(len(re.findall(r"(?m)^    runs-on:", matn)),
                                 len(re.findall(r"(?m)^    timeout-minutes: \d+$", matn)))
                self.assertIn("cancel-in-progress: ${{ github.event_name == 'pull_request' }}", matn)

    def test_main_pushlari_alohida_guruhda(self):
        # GitHub'da bir concurrency guruhida faqat bitta pending run bo'ladi: yangisi kelsa, kutayotgani
        # bekor qilinadi. main'ga ketma-ket 3 merge'da o'rtadagisi tekshiruvsiz qoladi, monorepo'da esa
        # keyingi run `github.event.before` dan diff olib, o'sha commit'dagi qismni ko'rmaydi (A-146).
        papka = os.path.join(REPO, "skills", "ci", "andozalar")
        for nom in ("ci.yml", "ci-monorepo.yml"):
            with self.subTest(fayl=nom):
                guruh = re.search(r"(?m)^concurrency:\n  group: (.+)$", oqi(papka, nom))
                self.assertIsNotNone(guruh, "concurrency.group topilmadi")
                self.assertIn("github.sha", guruh.group(1), "main push'i commit bo'yicha guruhlanmagan")
                self.assertIn("github.event_name == 'pull_request' && github.ref", guruh.group(1))


class GitignoreAndozalari(unittest.TestCase):
    def test_baho_fayli_har_andozada_ignore(self):
        # /baho repo yo'q paytda faqat bitta qatorli .gitignore yaratadi, /yangi-loyiha esa mavjud
        # faylning ustidan yozmaydi: soat va stavka mijozga topshiriladigan repo'ga tushmasin (A-058).
        papka = os.path.join(REPO, "skills", "yangi-loyiha", "fayllar", "gitignore")
        andozalar = sorted(os.listdir(papka))
        self.assertGreaterEqual(len(andozalar), 5)
        for nom in andozalar:
            with self.subTest(andoza=nom), tempfile.TemporaryDirectory() as repo:
                subprocess.run(["git", "init", "-q", repo], check=True)
                shutil.copy(os.path.join(papka, nom), os.path.join(repo, ".gitignore"))
                natija = subprocess.run(["git", "-C", repo, "check-ignore", "-q", "--no-index", "docs/BAHO.md"], check=False)
                self.assertEqual(natija.returncode, 0, f"{nom}: docs/BAHO.md ignore qilinmaydi")

    def test_manba_fayllar_ignore_qilinmaydi(self):
        # `coverage.*` kabi keng naqsh `coverage.go` manba faylini yashiradi, CI'da build yiqiladi (A-207).
        papka = os.path.join(REPO, "skills", "yangi-loyiha", "fayllar", "gitignore")
        # Natija papkasi nomidagi manba papkalari: `dist/`, `build/` kabi istalgan chuqurlikka mos keladigan
        # naqsh Go'ning `internal/build/` paketini yoki `src/media/` ni yashiradi (A-308).
        keng = ("dist", "build", "media", "logs", "backups", "vendor", "coverage")
        umumiy = (["app/coverage.py", "src/coverage.ts", ".env.example", "internal/build/build.go",
                   "agent/internal/dist/x.go", "public/vendor/x.js"]
                  + [f"internal/{n}/{n}.go" for n in keng] + [f"src/{n}/index.ts" for n in keng])
        go_manbalari = ["coverage.go", "internal/coverage/coverage.go", "main.go"]
        for nom in sorted(os.listdir(papka)):
            manbalar = umumiy + (go_manbalari if nom == "go.gitignore" else [])
            with self.subTest(andoza=nom), tempfile.TemporaryDirectory() as repo:
                subprocess.run(["git", "init", "-q", repo], check=True)
                shutil.copy(os.path.join(papka, nom), os.path.join(repo, ".gitignore"))
                natija = subprocess.run(["git", "-C", repo, "check-ignore", "--no-index", *manbalar],
                                        capture_output=True, text=True, check=False)
                self.assertEqual(natija.stdout.split(), [], f"{nom}: manba fayl ignore qilinadi")
        # Monorepo: root .gitignore qismlar andozalaridan ketma-ket yig'iladi (monorepo-skelet.md). Node va
        # web-app'dagi `coverage/` Go qismining `internal/coverage/` paketini yashirmasligi kerak (A-307).
        with self.subTest(andoza="monorepo: hammasi birga"), tempfile.TemporaryDirectory() as repo:
            subprocess.run(["git", "init", "-q", repo], check=True)
            with open(os.path.join(repo, ".gitignore"), "w", encoding="utf-8") as f:
                for nom in sorted(os.listdir(papka)):
                    f.write(oqi(papka, nom) + "\n")
            go_qism = ["internal/coverage/coverage.go", "agent/internal/coverage/coverage.go", "agent/main.go"]
            natija = subprocess.run(["git", "-C", repo, "check-ignore", "--no-index", *umumiy, *go_qism],
                                    capture_output=True, text=True, check=False)
            self.assertEqual(natija.stdout.split(), [], "monorepo: manba fayl ignore qilinadi")

    def test_js_coverage_natijasi_ignore(self):
        # Naqsh toraytirilgach ham vitest/jest coverage chiqishi commit'ga tushmasligi kerak (A-307).
        papka = os.path.join(REPO, "skills", "yangi-loyiha", "fayllar", "gitignore")
        kutilgan = {"node.gitignore": "coverage/lcov.info", "sayt.gitignore": "coverage/lcov.info",
                    "web-app.gitignore": "frontend/coverage/lcov.info"}
        for nom, yol in kutilgan.items():
            with self.subTest(andoza=nom), tempfile.TemporaryDirectory() as repo:
                subprocess.run(["git", "init", "-q", repo], check=True)
                shutil.copy(os.path.join(papka, nom), os.path.join(repo, ".gitignore"))
                natija = subprocess.run(["git", "-C", repo, "check-ignore", "-q", "--no-index", yol], check=False)
                self.assertEqual(natija.returncode, 0, f"{nom}: {yol} ignore qilinmaydi")

    def test_django_gitignore_qatorlari_ildizga_boglangan(self):
        # yangi-sayt/django.md, 3-bo'lim: Django qatorlari web-app andozasiga qo'shiladi. Bog'lanmagan
        # `media/`, `staticfiles/` monorepo'dagi boshqa qismlarning manba papkalarini yashiradi (A-047).
        matn = oqi(REPO, "skills", "yangi-sayt", "django.md")
        blok = matn.split("Django qatorlarini qo'sh:", 1)[1].split("```text\n", 1)[1].split("```", 1)[0]
        papka = os.path.join(REPO, "skills", "yangi-loyiha", "fayllar", "gitignore")
        with tempfile.TemporaryDirectory() as repo:
            subprocess.run(["git", "init", "-q", repo], check=True)
            with open(os.path.join(repo, ".gitignore"), "w", encoding="utf-8") as f:
                f.write(oqi(papka, "web-app.gitignore") + "\n" + blok)
            manba = ["webapp/src/media/index.ts", "agent/internal/staticfiles/x.go",
                     "backend/apps/media/models.py"]
            natija = subprocess.run(["git", "-C", repo, "check-ignore", "--no-index", *manba],
                                    capture_output=True, text=True, check=False)
            self.assertEqual(natija.stdout.split(), [], "Django qatori manba papkasini yashiradi")
            for yol in ("staticfiles/app.css", "media/x.png", "backend/media/x.png", "locale/uz/x.mo"):
                with self.subTest(yol=yol):
                    natija = subprocess.run(["git", "-C", repo, "check-ignore", "-q", "--no-index", yol],
                                            check=False)
                    self.assertEqual(natija.returncode, 0, f"{yol} ignore qilinmaydi")

    def test_natija_papkalari_ignore(self):
        # Naqshlar ildizga bog'langach ham build, upload, log va backup natijasi commit'ga tushmasligi
        # kerak (A-308). Ildizdagi namunalar: umumiy/git.md, 8-bo'lim.
        papka = os.path.join(REPO, "skills", "yangi-loyiha", "fayllar", "gitignore")
        hammasi = ["dist/x", "build/x", "media/x", "backups/db.dump", "backups/x"]
        qoshimcha = {
            "node.gitignore": ["logs/x"],
            "sayt.gitignore": ["logs/x", "vendor/autoload.php"],
            "tg-bot.gitignore": ["logs/x"],
            "web-app.gitignore": ["logs/x", "frontend/dist/index.html", "frontend/build/index.html",
                                  "backend/dist/x.whl", "backend/build/x", "backend/media/x.png"],
        }
        for nom in sorted(os.listdir(papka)):
            with self.subTest(andoza=nom), tempfile.TemporaryDirectory() as repo:
                subprocess.run(["git", "init", "-q", repo], check=True)
                shutil.copy(os.path.join(papka, nom), os.path.join(repo, ".gitignore"))
                for yol in hammasi + qoshimcha.get(nom, []):
                    natija = subprocess.run(["git", "-C", repo, "check-ignore", "-q", "--no-index", yol],
                                            check=False)
                    self.assertEqual(natija.returncode, 0, f"{nom}: {yol} ignore qilinmaydi")

    def test_ignore_natijasi_q_kodidan_olinadi(self):
        # umumiy/git.md, 8-bo'lim va /tahlil 6-bo'lim: natija faqat `-q` kodidan olinadi. `-v`
        # `!.env.example` inkor qoidasini chiqarib 0 qaytaradi, garchi fayl ignore qilinmasa ham.
        papka = os.path.join(REPO, "skills", "yangi-loyiha", "fayllar", "gitignore")
        for nom in sorted(os.listdir(papka)):
            with self.subTest(andoza=nom), tempfile.TemporaryDirectory() as repo:
                subprocess.run(["git", "init", "-q", repo], check=True)
                shutil.copy(os.path.join(papka, nom), os.path.join(repo, ".gitignore"))
                q = subprocess.run(["git", "-C", repo, "check-ignore", "-q", "--no-index", ".env.example"],
                                   check=False)
                self.assertEqual(q.returncode, 1, f"{nom}: -q .env.example ni ignore deydi")
                v = subprocess.run(["git", "-C", repo, "check-ignore", "-v", "--no-index", ".env.example"],
                                   capture_output=True, text=True, check=False)
                self.assertEqual(v.returncode, 0, f"{nom}: -v inkor qoidasida 0 qaytarmadi")
                self.assertRegex(v.stdout, r"^\.gitignore:\d+:!\.env\.example\t\.env\.example$")


class DemoData(unittest.TestCase):
    def test_fastapi_himoyasi_skelet_muhitini_qabul_qiladi(self):
        # Skelet APP_ENV=development beradi, pydantic-settings uni `app_env` maydoniga o'qiydi. Himoya
        # boshqa maydon yoki qiymatni kutsa, seed lokalda ham doim rad etiladi (A-080).
        env = oqi(REPO, "skills", "yangi-loyiha", "fayllar", "env-example", "web-app.env.example")
        qiymat = re.search(r"(?m)^APP_ENV=(\S+)", env).group(1)
        usullar = oqi(REPO, "skills", "demo-data", "usullar.md")
        kod = re.search(r"## 4\..*?```python\n(.*?)```", usullar, re.DOTALL).group(1)
        m = re.search(r"settings\.(\w+) not in \{([^}]*)\}", kod)
        self.assertIsNotNone(m, "usullar.md 4-bo'limida muhit tekshiruvi yo'q")
        self.assertEqual(m.group(1), "app_env")
        self.assertIn(f'"{qiymat}"', m.group(2))


class GoAgent(unittest.TestCase):
    """go-servis: systemd unit andozasi va agent-xavfsizlik.md bir-biriga mos."""

    def setUp(self):
        papka = os.path.join(REPO, "skills", "go-servis")
        self.unit = oqi(papka, "andozalar", "servis.service")
        self.hujjat = oqi(papka, "agent-xavfsizlik.md")
        self.skill = oqi(papka, "SKILL.md")

    def test_yangilanishdan_keyin_qayta_ishga_tushadi(self):
        # Restart=on-failure 0 kodi yoki SIGTERM bilan chiqqan agentni qayta ishga tushirmaydi: agent
        # yangilanishdan keyin aniq kod bilan chiqadi va unit shu kodni majburiy restart qiladi (A-082).
        kodlar = set(re.findall(r"os\.Exit\((\d+)\)", self.hujjat))
        self.assertEqual(len(kodlar), 1, f"agent-xavfsizlik.md da yangilanish chiqish kodi: {kodlar}")
        self.assertRegex(self.unit, rf"(?m)^RestartForceExitStatus={kodlar.pop()}$")

    def test_crash_loop_chegaralangan(self):
        # RestartSec=5 bilan standart StartLimit (10 s da 5 marta) hech qachon ishlamaydi (A-082).
        unit_bolimi = self.unit.split("[Service]")[0]
        self.assertRegex(unit_bolimi, r"(?m)^StartLimitIntervalSec=\d+")
        self.assertRegex(unit_bolimi, r"(?m)^StartLimitBurst=\d+")

    def test_root_amali_faqat_polkit_bilan(self):
        # NoNewPrivileges=yes setuid sudo'ni ishlamaydigan qiladi: sudoers varianti ko'rsatilmaydi,
        # polkit qoidasi esa namunasi va DEPLOY.md qadami bilan beriladi (A-083).
        self.assertRegex(self.unit, r"(?m)^NoNewPrivileges=yes$")
        self.assertFalse("sudoers" in self.hujjat, "agent-xavfsizlik.md sudoers variantini ko'rsatadi")
        self.assertTrue("/etc/polkit-1/rules.d/" in self.hujjat, "agent-xavfsizlik.md da polkit qoidasi namunasi yo'q")
        self.assertTrue("polkit" in self.skill, "go-servis SKILL.md DEPLOY.md qadamlarida polkit yo'q")


class FaylYuklashNginx(unittest.TestCase):
    def test_parcha_host_shabloniga_mos(self):
        # Parcha host nginx fayliga qo'shiladi (A-088): server darajasidagi client_max_body_size ikkinchi
        # marta yozilsa `nginx -t` "directive is duplicate" beradi; location ichidagi bitta add_header
        # server darajasidagi header'larni meros olishni to'xtatadi.
        host = oqi(DEPLOY, "andozalar", "nginx-host.conf")
        parcha = re.search(r"```nginx\n(.*?)```", oqi(REPO, "skills", "fayl-yuklash", "saqlash.md"), re.DOTALL).group(1)
        self.assertRegex(host, r"(?m)^    client_max_body_size ")
        self.assertNotRegex(parcha, r"(?m)^\s*client_max_body_size ")
        server_headerlari = re.findall(r"(?m)^    add_header (\S+) .* always;", host)
        self.assertGreaterEqual(len(server_headerlari), 3)
        locationlar = re.findall(r"location\s+(\S+)\s*\{([^}]*)\}", parcha)
        self.assertGreaterEqual(len(locationlar), 2)
        for nom, blok in locationlar:
            if "add_header" not in blok:
                continue
            for header in server_headerlari:
                with self.subTest(location=nom, header=header):
                    self.assertRegex(blok, rf"add_header {re.escape(header)} .* always;")


class MijozHujjatlari(unittest.TestCase):
    def test_topshirish_hujjatida_server_manzili_ushlanadi(self):
        # README buyruqlari "aynan ko'chiriladi", ularda `ssh root@<IP>` bo'ladi; maxfiy-tekshir esa
        # IP va user@host ni topmaydi (A-123). SKILL.md dagi grep naqshi ularni ushlashi kerak.
        skill = oqi(REPO, "skills", "topshir", "SKILL.md")
        m = re.search(r"grep -nE '([^']+)'", skill)
        self.assertIsNotNone(m, "topshir SKILL.md da IP va host uchun grep naqshi yo'q")
        topilsin = ("ssh root@203.0.113.7", "scp dump.sql deploy@example.com:/srv/app", "rsync -a ./ deploy@vps:/srv",
                    "Сервер: 198.51.100.24")
        topilmasin = ("ssh <SERVER>", "cp .env.example .env", "docker compose up -d", "Почта: <EMAIL>")
        with tempfile.TemporaryDirectory() as papka:
            for qator, kutilgan in [(q, 0) for q in topilsin] + [(q, 1) for q in topilmasin]:
                with self.subTest(qator=qator):
                    fayl = os.path.join(papka, "TOPSHIRISH.md")
                    with open(fayl, "w", encoding="utf-8") as f:
                        f.write(qator + "\n")
                    self.assertEqual(subprocess.run(["grep", "-nqE", m.group(1), fayl], check=False).returncode, kutilgan)

    def test_hisobot_davri_chegaraviy_kunlarni_oladi(self):
        # `git log --since=2026-11-01` sanaga joriy vaqtni qo'shadi: birinchi kunning ertalabki va
        # oxirgi kunning kechki commit'lari tushib qoladi (A-130).
        skill = oqi(REPO, "skills", "mijoz-hisobot", "SKILL.md")
        buyruq = re.search(r"`(git log --since=[^`]+)`", skill).group(1)
        argumentlar = [a.replace("<boshi>", "2026-11-01").replace("<oxiri>", "2026-11-23")
                       for a in shlex.split(buyruq)][2:]
        muhit = dict(os.environ, TZ="Asia/Tashkent", GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.com",
                     GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@example.com")
        with tempfile.TemporaryDirectory() as repo:
            subprocess.run(["git", "init", "-q", repo], check=True)
            for sana, xabar in (("2026-10-31T23:55:00+05:00", "oldin"), ("2026-11-01T00:05:00+05:00", "birinchi"),
                                ("2026-11-23T23:55:00+05:00", "oxirgi"), ("2026-11-24T00:05:00+05:00", "keyin")):
                subprocess.run(["git", "-C", repo, "commit", "-q", "--allow-empty", "--no-verify", "-m", xabar],
                               env=dict(muhit, GIT_AUTHOR_DATE=sana, GIT_COMMITTER_DATE=sana), check=True)
            chiqish = subprocess.run(["git", "-C", repo, "log", *argumentlar], env=muhit, capture_output=True,
                                     text=True, check=True).stdout
        xabarlar = {q.split()[-1] for q in chiqish.splitlines() if q.strip()}
        self.assertEqual(xabarlar, {"birinchi", "oxirgi"})


class DeployAndozalari(unittest.TestCase):
    """Deploy andozalari bir-biriga mos: compose, host nginx, Dockerfile va SKILL.md."""

    def setUp(self):
        self.compose = oqi(DEPLOY, "andozalar", "docker-compose.prod.yml")
        self.nginx = oqi(DEPLOY, "andozalar", "nginx-host.conf")

    def test_servislar_butun_env_ni_olmaydi(self):
        # `env_file: .env` bot tokeni va JWT'ni bazaga ham beradi (A-273).
        for nom, blok in compose_servislari(self.compose).items():
            with self.subTest(servis=nom):
                self.assertNotRegex(blok, r"(?m)^\s+env_file:", f"{nom}: faqat kerakli nomlar environment: da")

    def test_image_tag_env_da_saqlanadi(self):
        # Teg faqat shell'da `export` qilinsa, keyingi SSH sessiyadagi `up -d` jimgina `:latest` (birinchi
        # deploy) image'iga qaytadi: teg .env da, compose'da majburiy (A-067).
        teglar = re.findall(r"image: <loyiha>-\w+:\$\{IMAGE_TAG([^}]*)\}", self.compose)
        self.assertTrue(teglar, "compose'da IMAGE_TAG li image yo'q")
        for qoldiq in teglar:
            with self.subTest(qoldiq=qoldiq):
                self.assertTrue(qoldiq.startswith(":?"), "IMAGE_TAG majburiy (`:?`), `:-latest` emas")
        formati = oqi(DEPLOY, "deploy-formati.md")
        self.assertNotIn("export IMAGE_TAG", formati)
        self.assertNotRegex(formati, r"IMAGE_TAG=\S+ docker compose", "teg bitta buyruq oldida emas, .env da")
        self.assertIn("^IMAGE_TAG=", formati, "yangilash va rollback teg .env ga yoziladi")

    def test_cron_scheduler_deploy_andozasiga_mos(self):
        # /cron dagi scheduler servisi ham butun .env ni olmaydi, logi cheklangan, image tegi bilan (A-058).
        cron = oqi(REPO, "skills", "cron", "variantlar.md")
        blok = cron.split("## 4. Compose'da scheduler servisi", 1)[1].split("```yaml\n", 1)[1].split("```", 1)[0]
        self.assertNotRegex(blok, r"(?m)^\s+env_file:", "scheduler: faqat kerakli nomlar environment: da")
        self.assertIn("logging: *loglar", blok)
        self.assertIn("image: <loyiha>-backend:${IMAGE_TAG", blok)

    def test_realtime_ws_mijoz_ip_soxtalashtirilmaydi(self):
        # /realtime dagi /ws/ bloki ham /api/ kabi X-Forwarded-For ni o'zi yozadi (A-057, A-113).
        blok = nginx_location(oqi(REPO, "skills", "realtime", "server.md"), r"/ws/") or ""
        self.assertIn("proxy_pass", blok, "server.md da `location /ws/` topilmadi")
        self.assertIn("X-Forwarded-For $remote_addr;", blok)
        self.assertNotIn("$proxy_add_x_forwarded_for", blok)

    def test_frontend_root_siz_va_port_mos(self):
        # nginx:stable-alpine master jarayoni root; unprivileged image 8080 da (A-274).
        dockerfile = oqi(DEPLOY, "andozalar", "Dockerfile.frontend")
        self.assertRegex(dockerfile, r"(?m)^FROM nginxinc/nginx-unprivileged:")
        port = re.search(r"(?m)^\s+listen (\d+);", oqi(DEPLOY, "andozalar", "nginx-spa.conf")).group(1)
        self.assertGreaterEqual(int(port), 1024)
        frontend = compose_servislari(self.compose)["frontend"]
        self.assertRegex(frontend, rf":{port}\"")

    def test_pages_action_versiyalari_orinbosar(self):
        # Versiya xotiradan yozilmaydi (skills/ci/qoidalar.md, 3-bo'lim): andozada qotirilgan `@vN` emas,
        # ci.yml dagidek o'rinbosar, qiymati github-pages.md, 6-bo'lim bo'yicha README'dan (A-068).
        matn = oqi(DEPLOY, "andozalar", "pages.yml")
        teglar = re.findall(r"uses:\s*actions/[\w.-]+@(\S+)", matn)
        self.assertTrue(teglar, "pages.yml da actions/* yo'q")
        for teg in teglar:
            with self.subTest(teg=teg):
                self.assertRegex(teg, r"^<[A-Z_]+_V>$")
        self.assertIn("WebFetch(domain:github.com)", oqi(DEPLOY, "SKILL.md").split("\n---", 1)[0])

    def test_pages_build_jobida_yozish_huquqi_yoq(self):
        # npm ci va build (uchinchi tomon kodi) pages: write va id-token: write ni ko'rmasin (A-275).
        matn = oqi(DEPLOY, "andozalar", "pages.yml")
        build = matn.split("\n  build:\n", 1)[1].split("\n  deploy:\n", 1)[0]
        self.assertNotIn("id-token: write", build)
        self.assertNotIn("pages: write", build)
        self.assertIn("persist-credentials: false", build)
        self.assertNotRegex(matn.split("\njobs:\n", 1)[0], r"(?m)^  (pages|id-token): write")

    def test_dockerignore_har_build_kontekstida(self):
        # Docker .dockerignore ni build konteksti ildizidan o'qiydi: loyiha ildizidagisi
        # ./backend, ./frontend kontekstlariga ta'sir qilmaydi (A-112).
        kontekstlar = re.findall(r"(?:build|context):\s*\./([\w-]+)", self.compose)
        self.assertTrue(kontekstlar)
        skill = oqi(DEPLOY, "SKILL.md")
        for k in kontekstlar:
            with self.subTest(kontekst=k):
                self.assertTrue(f"`{k}/.dockerignore`" in skill, f"deploy SKILL.md da `{k}/.dockerignore` yo'q")

    def test_har_servisda_log_cheklovi(self):
        # json-file drayveri rotatsiya qilmaydi, umumiy serverda daemon.json ga tegilmaydi (A-114).
        servislar = compose_servislari(self.compose)
        self.assertGreaterEqual(len(servislar), 3)
        for nom, blok in servislar.items():
            with self.subTest(servis=nom):
                self.assertRegex(blok, r"(?m)^    logging:")
        self.assertTrue("max-size" in self.compose and "max-file" in self.compose, "log rotatsiyasi yo'q")

    def test_health_backendga_boradi(self):
        # /health `location /` orqali SPA'ga tushsa, index.html bilan doim 200 qaytaradi (A-115).
        for naqsh in (r"=\s*/health", r"/health/"):
            with self.subTest(location=naqsh):
                blok = nginx_location(self.nginx, naqsh)
                self.assertIsNotNone(blok, f"nginx-host.conf da `location {naqsh}` yo'q")
                self.assertIn("<BACKEND_PORT>", blok)
        self.assertIn("http://127.0.0.1:8000/health", self.compose, "backend health ildizdagi /health da")

    def test_mijoz_ip_soxtalashtirilmaydi(self):
        # Uvicorn proxy sarlavhalariga faqat 127.0.0.1 dan ishonadi, host nginx esa Docker
        # gateway orqali keladi; `*` ga ishonilsa, X-Forwarded-For ni nginx o'zi yozishi kerak (A-113).
        dockerfile = oqi(DEPLOY, "andozalar", "Dockerfile.python")
        uvicorn = next(q for q in dockerfile.splitlines() if "uvicorn" in q and "CMD" in q)
        gunicorn = next(q for q in dockerfile.splitlines() if "gunicorn" in q and "CMD" in q)
        for nom, qator in (("uvicorn", uvicorn), ("gunicorn", gunicorn)):
            with self.subTest(server=nom):
                self.assertIn('"--forwarded-allow-ips", "*"', qator)
        for naqsh in (r"/api/", r"=\s*/health", r"/health/"):
            with self.subTest(location=naqsh):
                blok = nginx_location(self.nginx, naqsh) or ""
                self.assertIn("X-Forwarded-For $remote_addr;", blok)
                self.assertNotIn("$proxy_add_x_forwarded_for", blok)


if __name__ == "__main__":
    unittest.main(argv=sys.argv[:1] + sys.argv[1:], verbosity=2 if "-v" in sys.argv else 1)
