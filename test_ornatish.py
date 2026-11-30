#!/usr/bin/env python3
"""ornatish.sh va zaxira.sh testi (faqat Python stdlib): symlink'lar, settings.json birlashtirish, zaxira.

Haqiqiy repo va ~/.claude ga TEGMAYDI:
  - ornatish.sh, settings.tizim.json va hooks/*.py vaqtinchalik papkadagi soxta tizim/ nusxasiga
    ko'chiriladi (skript tizim papkasini o'z joyidan aniqlaydi, symlink'lar shu nusxaga ko'rsatadi);
  - skript vaqtinchalik HOME bilan ishga tushiriladi. HOME yoki nusxa vaqtinchalik papkada
    bo'lmasa, test skriptni ishga tushirmasdan yiqiladi.

Ishga tushirish (repo ildizidan):
  python3 test_ornatish.py        # `tizim tekshir` ham shuni chaqiradi
  python3 test_ornatish.py -v     # har bir holat

Exit kodi: 0 bo'lsa, hammasi o'tdi. 1 bo'lsa, kamida bitta holat yiqildi.
"""

import fnmatch
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

REPO = os.path.dirname(os.path.abspath(__file__))
ZARUR_SKILLAR = ("yangi-loyiha", "tahlil", "tuzat", "yakunla", "topshir")
HOOKLAR = ("pre-himoya.py", "post-format.py", "maxfiy-tekshir.py", "git-shaxs.py")


class Ornatish(unittest.TestCase):
    def setUp(self):
        if not shutil.which("bash") or not shutil.which("python3"):
            self.skipTest("bash yoki python3 topilmadi")
        self.tmp = os.path.realpath(tempfile.mkdtemp(prefix="ornatish-sinov-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.uy = os.path.join(self.tmp, "uy")
        self.tizim = os.path.join(self.tmp, "tizim")
        self.claude = os.path.join(self.uy, ".claude")
        os.makedirs(self.uy)
        self.soxta_tizim()
        # Soxta bwrap va socat: test haqiqiy bubblewrap'ga bog'liq emas va sandbox ichida ham ishlaydi
        # (ichma-ich bwrap user namespace ocha olmaydi).
        self.bin = os.path.join(self.tmp, "bin")
        self.soxta_dastur("bwrap", 0)
        self.soxta_dastur("socat", 0)
        # Soxta sysctl va AppArmor papkasi: natija haqiqiy /etc/apparmor.d ga bog'liq bo'lmasin.
        self.apparmor = os.path.join(self.tmp, "apparmor.d")
        os.makedirs(os.path.join(self.apparmor, "disable"))
        self.soxta_sysctl("0")

    def soxta_dastur(self, nom, kod):
        yol = os.path.join(self.bin, nom)
        self.yoz(yol, f"#!/bin/sh\nexit {kod}\n")
        os.chmod(yol, 0o755)

    def soxta_sysctl(self, qiymat):
        """Faqat kernel.apparmor_restrict_unprivileged_userns ni biladi. qiymat None: kalit yo'q (exit 255)."""
        yol = os.path.join(self.bin, "sysctl")
        javob = "exit 255" if qiymat is None else f"echo {qiymat}"
        self.yoz(yol, '#!/bin/sh\n[ "$*" = "-n kernel.apparmor_restrict_unprivileged_userns" ] || exit 255\n'
                 f"{javob}\n")
        os.chmod(yol, 0o755)

    def apparmor_holati(self, profil, cheklov, ochirilgan):
        """Soxta /etc/apparmor.d: bwrap profili, bwrap-userns-restrict va uning disable/ symlink'i."""
        a = self.apparmor
        for yol in (os.path.join(a, "bwrap"), os.path.join(a, "bwrap-userns-restrict"),
                    os.path.join(a, "disable", "bwrap-userns-restrict")):
            if os.path.lexists(yol):
                os.remove(yol)
        if profil:
            self.yoz(os.path.join(a, "bwrap"), "profile bwrap /usr/bin/bwrap flags=(unconfined) {}\n")
        if cheklov:
            self.yoz(os.path.join(a, "bwrap-userns-restrict"), "profile unpriv_bwrap {}\n")
        if ochirilgan:
            os.symlink(os.path.join(a, "bwrap-userns-restrict"), os.path.join(a, "disable", "bwrap-userns-restrict"))

    def soxta_tizim(self):
        t = self.tizim
        os.makedirs(os.path.join(t, "hooks"))
        for nom in ("ornatish.sh", "settings.tizim.json"):
            shutil.copy2(os.path.join(REPO, nom), os.path.join(t, nom))
        for nom in HOOKLAR:
            shutil.copy2(os.path.join(REPO, "hooks", nom), os.path.join(t, "hooks", nom))
        self.yoz(os.path.join(t, "CLAUDE.md"), "# sinov\n")
        for papka in ("shablonlar", "agents", "umumiy"):
            self.yoz(os.path.join(t, papka, "a.md"), "sinov\n")
        for s in (*ZARUR_SKILLAR, "qoshimcha"):
            self.yoz(os.path.join(t, "skills", s, "SKILL.md"), f"---\nname: {s}\n---\n")

    @staticmethod
    def yoz(yol, matn):
        os.makedirs(os.path.dirname(yol), exist_ok=True)
        with open(yol, "w", encoding="utf-8") as f:
            f.write(matn)

    def ishlat(self, *args):
        """Soxta tizim/ornatish.sh ni vaqtinchalik HOME bilan ishga tushiradi: (kod, chiqish)."""
        vaqtinchalik = os.path.realpath(tempfile.gettempdir()) + os.sep
        skript = os.path.join(self.tizim, "ornatish.sh")
        if not (self.uy.startswith(vaqtinchalik) and skript.startswith(vaqtinchalik)):
            self.fail(f"xavfsizlik: HOME ({self.uy}) va skript vaqtinchalik papkada bo'lishi kerak")
        yol = self.bin + os.pathsep + os.environ.get("PATH", "/usr/bin:/bin")
        muhit = {"PATH": yol, "HOME": self.uy, "LANG": "C.UTF-8", "ORNATISH_APPARMOR_DIR": self.apparmor}
        r = subprocess.run(["bash", skript, *args], env=muhit, capture_output=True, text=True,
                           timeout=60, check=False)
        return r.returncode, r.stdout + r.stderr

    def sozlama(self):
        with open(os.path.join(self.claude, "settings.json"), encoding="utf-8") as f:
            return json.load(f)

    def sozlama_baytlari(self):
        with open(os.path.join(self.claude, "settings.json"), "rb") as f:
            return f.read()

    def zaxiralar(self):
        ildiz = os.path.join(self.uy, "claude-tizim-zaxira")
        return sorted(os.listdir(ildiz)) if os.path.isdir(ildiz) else []

    @staticmethod
    def hook_buyruqlari(s, hodisa):
        return [h.get("command", "") for g in s.get("hooks", {}).get(hodisa, []) for h in g.get("hooks", [])]

    def tizim_sozlamasi(self):
        with open(os.path.join(self.tizim, "settings.tizim.json"), encoding="utf-8") as f:
            return json.load(f)

    def test_toza_ornatish(self):
        kod, chiqish = self.ishlat()
        self.assertEqual(kod, 0, chiqish)
        for e in ("hooks", "CLAUDE.md", "skills/tuzat", "skills/qoshimcha"):
            yol = os.path.join(self.claude, e)
            self.assertTrue(os.path.islink(yol), e)
            self.assertEqual(os.path.realpath(yol), os.path.join(self.tizim, e))
        s, t = self.sozlama(), self.tizim_sozlamasi()
        self.assertEqual(s["permissions"]["deny"], t["permissions"]["deny"])
        self.assertEqual(s["attribution"], t["attribution"])
        self.assertEqual(s["sandbox"], t["sandbox"])
        self.assertEqual(len([b for b in self.hook_buyruqlari(s, "PreToolUse") if "pre-himoya.py" in b]), 1)
        self.assertIn("pre-himoya .env tahririni bloklaydi", chiqish)

    def test_bwrap_ishlamasa_toxtaydi(self):
        # sandbox.failIfUnavailable: bwrap ishlamasa Claude Code ochilmaydi. ornatish.sh buni oldindan
        # aytib, hech narsani o'zgartirmasdan to'xtaydi (AppArmor, paket yo'q).
        self.soxta_dastur("bwrap", 1)
        self.yoz(os.path.join(self.claude, "settings.json"), '{"model": "opus"}\n')
        baytlar = self.sozlama_baytlari()
        for args in ((), ("--dry-run",)):
            with self.subTest(args=args):
                kod, chiqish = self.ishlat(*args)
                self.assertEqual(kod, 1, chiqish)
                self.assertIn("bubblewrap", chiqish)
                self.assertIn("README", chiqish)
                self.assertEqual(self.sozlama_baytlari(), baytlar)
                self.assertEqual(sorted(os.listdir(self.claude)), ["settings.json"])
                self.assertEqual(self.zaxiralar(), [])

    def test_apparmor_cheklovi_toxtaydi(self):
        # Oddiy bwrap sinovi o'tadi (soxta bwrap 0), lekin bwrap-userns-restrict bwrap ichidagi jarayonlarga
        # unpriv_bwrap qo'yadi va apply-seccomp yiqiladi: ornatish.sh hech narsaga tegmasdan to'xtaydi.
        self.soxta_sysctl("1")
        self.yoz(os.path.join(self.claude, "settings.json"), '{"model": "opus"}\n')
        baytlar = self.sozlama_baytlari()
        holatlar = (
            # (bwrap profili, bwrap-userns-restrict, disable/ symlink'i, chiqishda kutilgan sabab)
            (False, False, False, "bwrap profili yo'q"),
            (True, True, False, "bwrap-userns-restrict yoqilgan"),
            (False, True, True, "bwrap profili yo'q"),
        )
        for profil, cheklov, ochirilgan, sabab in holatlar:
            self.apparmor_holati(profil, cheklov, ochirilgan)
            for args in ((), ("--dry-run",)):
                with self.subTest(profil=profil, cheklov=cheklov, ochirilgan=ochirilgan, args=args):
                    kod, chiqish = self.ishlat(*args)
                    self.assertEqual(kod, 1, chiqish)
                    self.assertIn(sabab, chiqish)
                    self.assertIn("apply-seccomp", chiqish)
                    self.assertIn("README.md, 2.1", chiqish)
                    self.assertEqual(self.sozlama_baytlari(), baytlar)
                    self.assertEqual(sorted(os.listdir(self.claude)), ["settings.json"])
                    self.assertEqual(self.zaxiralar(), [])

    def test_apparmor_sozlangan_bolsa_davom_etadi(self):
        holatlar = (
            # (sysctl, bwrap profili, bwrap-userns-restrict, disable/ symlink'i)
            ("1", True, True, True),  # README 2.1 dagi tuzatishdan keyingi holat
            ("1", True, False, False),  # bwrap-userns-restrict yo'q Ubuntu
            ("0", False, True, False),  # cheklov o'chiq: profil kerak emas
            (None, False, False, False),  # AppArmor'siz yadro: sysctl kaliti yo'q
        )
        for qiymat, profil, cheklov, ochirilgan in holatlar:
            self.soxta_sysctl(qiymat)
            self.apparmor_holati(profil, cheklov, ochirilgan)
            with self.subTest(sysctl=qiymat, profil=profil, cheklov=cheklov, ochirilgan=ochirilgan):
                kod, chiqish = self.ishlat("--dry-run")
                self.assertEqual(kod, 0, chiqish)
                self.assertNotIn("apply-seccomp", chiqish)

    def test_sandbox_tizim_qiymatiga_almashadi(self):
        # sandbox tizim kaliti: foydalanuvchining eski qiymati (strict'siz, docker *) qolmasin.
        eski = {"model": "opus", "sandbox": {"enabled": False, "excludedCommands": ["docker *"]}}
        self.yoz(os.path.join(self.claude, "settings.json"), json.dumps(eski, indent=2))
        kod, chiqish = self.ishlat()
        self.assertEqual(kod, 0, chiqish)
        s = self.sozlama()
        self.assertEqual(s["sandbox"], self.tizim_sozlamasi()["sandbox"])
        self.assertEqual(s["model"], "opus")
        self.assertIn("sandbox", chiqish)

    def test_foydalanuvchi_sozlamalari_saqlanadi(self):
        eski = {
            "model": "opus",
            "permissions": {"allow": ["Bash(ls)"], "deny": ["Read(./shaxsiy.txt)", "Edit(.env)"]},
            "hooks": {
                "PreToolUse": [{"matcher": "Bash", "hooks": [
                    {"type": "command", "command": "echo foydalanuvchi"},
                    {"type": "command", "command": "python3 /eski/yol/pre-himoya.py"}]}],
                "Stop": [{"hooks": [{"type": "command", "command": "echo stop"}]}],
            },
        }
        self.yoz(os.path.join(self.claude, "settings.json"), json.dumps(eski, indent=2))
        eski_baytlar = self.sozlama_baytlari()
        kod, chiqish = self.ishlat()
        self.assertEqual(kod, 0, chiqish)
        s = self.sozlama()
        self.assertEqual(s["model"], "opus")
        self.assertEqual(s["permissions"]["allow"], ["Bash(ls)"])
        deny = s["permissions"]["deny"]
        self.assertIn("Read(./shaxsiy.txt)", deny)
        self.assertEqual(len(deny), len(set(deny)), "deny qoidalari takrorlanmasligi kerak")
        buyruqlar = self.hook_buyruqlari(s, "PreToolUse")
        self.assertIn("echo foydalanuvchi", buyruqlar)
        self.assertNotIn("python3 /eski/yol/pre-himoya.py", buyruqlar, "eski tizim hook'i almashtirilishi kerak")
        self.assertEqual(len([b for b in buyruqlar if "pre-himoya.py" in b]), 1)
        self.assertEqual(self.hook_buyruqlari(s, "Stop"), ["echo stop"])
        zaxiralar = self.zaxiralar()
        self.assertEqual(len(zaxiralar), 1, chiqish)
        with open(os.path.join(self.uy, "claude-tizim-zaxira", zaxiralar[0], ".claude", "settings.json"),
                  "rb") as f:
            self.assertEqual(f.read(), eski_baytlar, "zaxirada asl settings.json bo'lishi kerak")

    def test_istisno_env_qoidalaridan_keyin(self):
        # A-019: settings.json da istisno bor, ba'zi env qoidalari yo'q: qo'shilgan qoidalar
        # istisnodan keyin tushmasligi kerak, aks holda .env.example hamma joyda yopiladi.
        eski = {"permissions": {"deny": ["Read(.env)", "Read(!.env.example)", "Edit(!.env.example)",
                                         "Read(./shaxsiy.txt)"]}}
        self.yoz(os.path.join(self.claude, "settings.json"), json.dumps(eski, indent=2))
        kod, chiqish = self.ishlat()
        self.assertEqual(kod, 0, chiqish)
        deny = self.sozlama()["permissions"]["deny"]
        for tool in ("Read", "Edit"):
            istisno = deny.index(f"{tool}(!.env.example)")
            for qoida in (f"{tool}(.env)", f"{tool}(.env.*)", f"{tool}(*.env)"):
                with self.subTest(qoida=qoida):
                    self.assertLess(deny.index(qoida), istisno, f"{qoida} istisnodan oldin turishi kerak")
        self.assertIn("Read(./shaxsiy.txt)", deny)
        oldingi = self.sozlama_baytlari()
        kod, chiqish = self.ishlat()
        self.assertEqual(kod, 0, chiqish)
        self.assertEqual(self.sozlama_baytlari(), oldingi, "ikkinchi ishga tushirish tartibni o'zgartirmasin")

    def test_ikkinchi_marta_ozgarish_yoq(self):
        kod, chiqish = self.ishlat()
        self.assertEqual(kod, 0, chiqish)
        baytlar, zaxiralar = self.sozlama_baytlari(), self.zaxiralar()
        kod, chiqish = self.ishlat()
        self.assertEqual(kod, 0, chiqish)
        self.assertIn("o'zgarish yo'q", chiqish)
        self.assertNotIn("zaxira  ", chiqish)
        self.assertEqual(self.sozlama_baytlari(), baytlar)
        self.assertEqual(self.zaxiralar(), zaxiralar)

    def test_mavjud_skill_papkasi_zaxiraga_otadi(self):
        papka = os.path.join(self.claude, "skills", "tuzat")
        self.yoz(os.path.join(papka, "SKILL.md"), "eski\n")
        self.yoz(os.path.join(papka, "shaxsiy.md"), "shaxsiy\n")
        kod, chiqish = self.ishlat()
        self.assertEqual(kod, 0, chiqish)
        self.assertTrue(os.path.islink(papka))
        self.assertIn("shaxsiy.md", chiqish, "tizimda yo'q fayl haqida ogohlantirish kerak")
        zaxira = os.path.join(self.uy, "claude-tizim-zaxira", self.zaxiralar()[0], ".claude", "skills",
                              "tuzat", "shaxsiy.md")
        self.assertTrue(os.path.isfile(zaxira))

    def test_dry_run_hech_narsa_ozgartirmaydi(self):
        self.yoz(os.path.join(self.claude, "settings.json"), '{"model": "opus"}\n')
        baytlar = self.sozlama_baytlari()
        kod, chiqish = self.ishlat("--dry-run")
        self.assertEqual(kod, 0, chiqish)
        self.assertEqual(self.sozlama_baytlari(), baytlar)
        self.assertEqual(sorted(os.listdir(self.claude)), ["settings.json"])
        self.assertEqual(self.zaxiralar(), [])

    def test_buzuq_settings_json_tegilmaydi(self):
        self.yoz(os.path.join(self.claude, "settings.json"), "{buzuq\n")
        kod, chiqish = self.ishlat()
        self.assertEqual(kod, 1, chiqish)
        self.assertEqual(self.sozlama_baytlari(), b"{buzuq\n")
        self.assertEqual(sorted(os.listdir(self.claude)), ["settings.json"], "symlink'lar ham yaratilmasligi kerak")

    def test_buzuq_tizim_sozlamasi_hech_narsaga_tegmaydi(self):
        """A-139: settings.tizim.json buzuq bo'lsa, symlink va zaxiralardan oldin to'xtaydi."""
        self.yoz(os.path.join(self.tizim, "settings.tizim.json"), "{buzuq\n")
        self.yoz(os.path.join(self.claude, "settings.json"), '{"model": "opus"}\n')
        kod, chiqish = self.ishlat()
        self.assertEqual(kod, 1, chiqish)
        self.assertIn("settings.tizim.json", chiqish)
        self.assertEqual(sorted(os.listdir(self.claude)), ["settings.json"], "symlink'lar yaratilmasligi kerak")
        self.assertEqual(self.zaxiralar(), [])

    def test_zaxira_yopiq_huquq_bilan(self):
        """A-142: zaxira papkasi 700, settings.json nusxasi 600 (zaxira.sh dagidek)."""
        self.yoz(os.path.join(self.claude, "settings.json"), '{"model": "opus"}\n')
        os.chmod(os.path.join(self.claude, "settings.json"), 0o644)
        self.yoz(os.path.join(self.claude, "skills", "tuzat", "SKILL.md"), "eski\n")
        kod, chiqish = self.ishlat()
        self.assertEqual(kod, 0, chiqish)
        ildiz = os.path.join(self.uy, "claude-tizim-zaxira")
        zaxira = os.path.join(ildiz, self.zaxiralar()[0])
        for papka in (ildiz, zaxira, os.path.join(zaxira, ".claude")):
            self.assertEqual(oct(os.stat(papka).st_mode & 0o777), oct(0o700), papka)
        nusxa = os.path.join(zaxira, ".claude", "settings.json")
        self.assertEqual(oct(os.stat(nusxa).st_mode & 0o777), oct(0o600), nusxa)

    def test_ochirilgan_skill_symlinki_zaxiraga(self):
        """A-145: repo'dan o'chirilgan skill'ning uzilgan symlink'i ~/.claude/skills da qolmaydi."""
        kod, chiqish = self.ishlat()
        self.assertEqual(kod, 0, chiqish)
        shutil.rmtree(os.path.join(self.tizim, "skills", "qoshimcha"))
        os.symlink("/boshqa/joy", os.path.join(self.claude, "skills", "shaxsiy"))  # tizimniki emas
        kod, chiqish = self.ishlat()
        self.assertEqual(kod, 0, chiqish)
        self.assertFalse(os.path.lexists(os.path.join(self.claude, "skills", "qoshimcha")), chiqish)
        self.assertTrue(os.path.islink(os.path.join(self.claude, "skills", "shaxsiy")),
                        "tizimga tegishli bo'lmagan symlink'ga tegilmaydi")
        zaxira = os.path.join(self.uy, "claude-tizim-zaxira", self.zaxiralar()[-1], ".claude", "skills",
                              "qoshimcha")
        self.assertTrue(os.path.islink(zaxira), chiqish)

    def test_skills_repoga_symlink_bolsa_toxtaydi(self):
        """A-027: ~/.claude/skills -> tizim/skills bo'lsa, repo'dagi skill'lar zaxiraga ko'chmaydi."""
        os.makedirs(self.claude)
        os.symlink(os.path.join(self.tizim, "skills"), os.path.join(self.claude, "skills"))
        kod, chiqish = self.ishlat()
        self.assertNotEqual(kod, 0, chiqish)
        self.assertIn("skills", chiqish)
        for s in (*ZARUR_SKILLAR, "qoshimcha"):
            yol = os.path.join(self.tizim, "skills", s)
            self.assertFalse(os.path.islink(yol), f"{s}: o'ziga ko'rsatadigan symlink yaratildi")
            self.assertTrue(os.path.isfile(os.path.join(yol, "SKILL.md")), f"{s}: repo'dan ko'chirildi")
        self.assertFalse(os.path.exists(os.path.join(self.claude, "settings.json")),
                         "xatoda settings.json ham yozilmasligi kerak")



class EskiPapkaNomi(unittest.TestCase):
    def test_xabarlarda_eski_tizim_papkasi_yoq(self):
        """A-143: repo `claude-tizim/`, foydalanuvchiga chiqadigan xabarlar eski `tizim/` ga yubormasin."""
        eski = re.compile(r"(?<![\w-])tizim/")
        with open(os.path.join(REPO, "ornatish.sh"), encoding="utf-8") as f:
            for raqam, qator in enumerate(f, start=1):
                if re.search(r'\b(xato|ogoh|info) "', qator):
                    self.assertIsNone(eski.search(qator), f"ornatish.sh:{raqam}: {qator.strip()}")
        with open(os.path.join(REPO, "settings.tizim.json"), encoding="utf-8") as f:
            sozlama = json.load(f)
        for guruhlar in sozlama["hooks"].values():
            for g in guruhlar:
                for h in g["hooks"]:
                    self.assertIsNone(eski.search(h.get("command", "")), h.get("command", "")[:120])


def hook_moduli():
    """hooks/pre-himoya.py ni modul sifatida yuklaydi (nomida tire bor, oddiy import ishlamaydi)."""
    spec = importlib.util.spec_from_file_location("pre_himoya", os.path.join(REPO, "hooks", "pre-himoya.py"))
    modul = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modul)
    return modul


class SandboxSozlamasi(unittest.TestCase):
    """settings.tizim.json dagi sandbox: hook'ning maxfiy ro'yxati bilan mos va Linux'da ishlaydi."""

    # Hook ro'yxatida yo'q kredensial va tarix fayllari: Read(...) qoidasi (Read tool uchun) va denyRead
    # (Bash va child process uchun) ikkalasida ham. Read qoidasi denyRead ga qanday o'girilishi
    # hujjatda yozilmagan, shuning uchun sandbox himoyasi unga bog'lanmaydi.
    READ_QOIDA_FAYLLARI = ("~/.git-credentials", "~/.config/git/credentials", "~/.config/gh/hosts.yml",
                           "~/.claude/.credentials.json", "~/.zsh_history", "~/.bash_history",
                           "~/.psql_history", "~/.python_history")

    @classmethod
    def setUpClass(cls):
        with open(os.path.join(REPO, "settings.tizim.json"), encoding="utf-8") as f:
            cls.sozlama = json.load(f)
        cls.sandbox = cls.sozlama.get("sandbox", {})
        cls.fs = cls.sandbox.get("filesystem", {})

    def test_kredensial_va_tarix_fayllari_read_qoidasida(self):
        deny = self.sozlama["permissions"]["deny"]
        with open(os.path.join(REPO, "sandbox-sinov.sh"), encoding="utf-8") as f:
            m = re.search(r"^HAQIQIY=\(([^)]*)\)", f.read(), re.MULTILINE)
        self.assertIsNotNone(m, "sandbox-sinov.sh da HAQIQIY ro'yxati yo'q")
        haqiqiy = m.group(1).split()
        for y in self.READ_QOIDA_FAYLLARI:
            with self.subTest(yol=y):
                self.assertIn(f"Read({y})", deny)
                self.assertIn(y, self.fs.get("denyRead", []), "Read qoidasining o'girilishiga tayanilmaydi")
                self.assertIn(y.removeprefix("~/"), haqiqiy, "sandbox-sinov.sh bayt soni bilan sinashi kerak")

    def test_env_example_istisnosi_togri_shaklda(self):
        # permissions hujjati: `!` gitignore inkori, u faqat shu manbada o'zidan OLDIN turgan `path` yoki
        # `./path` qoidasidan ochadi; `!` dan keyin `/`, `~/` yoki `//` kelsa, hech narsa ochilmaydi.
        # Sandbox `!` ni bilmaydi (literal yo'l bo'lib qo'shiladi): Bash uchun .env.example ni allowRead ochadi.
        deny = self.sozlama["permissions"]["deny"]

        def naqshlar(tool, qoidalar):
            return [q[len(tool) + 1:-1] for q in qoidalar if q.startswith(f"{tool}(")]

        for tool in ("Read", "Edit"):
            with self.subTest(tool=tool):
                for naqsh in (".env", ".env.*", "*.env", "!.env.example"):
                    self.assertIn(naqsh, naqshlar(tool, deny), ".env oilasi yopiq, .env.example ochiq qolishi shart")
        for i, q in enumerate(deny):
            if "(!" not in q:
                continue
            tool = q.split("(", 1)[0]
            istisno = naqshlar(tool, [q])[0][1:]
            with self.subTest(qoida=q):
                self.assertFalse(istisno.startswith(("/", "~")), "`!` dan keyin /, ~/ yoki // kelsa, hech narsa ochilmaydi")
                oldingilar = [p for p in naqshlar(tool, deny[:i]) if not p.startswith(("!", "/", "~"))]
                self.assertTrue(any(fnmatch.fnmatchcase(istisno, p) for p in oldingilar),
                                f"{q} o'zi ochadigan qoidadan keyin turishi kerak")
        for kalit, royxat in self.fs.items():
            with self.subTest(kalit=kalit):
                self.assertEqual([y for y in royxat if y.startswith("!")], [], "sandbox `!` inkorini bilmaydi")

    def test_yoqilgan_va_qatiy(self):
        # failIfUnavailable: bwrap buzilsa himoya jimgina yo'qolmasin. allowUnsandboxedCommands: Claude
        # dangerouslyDisableSandbox bilan chiqa olmasin. autoAllowBashIfSandboxed: ruxsat oqimi o'zgarmasin.
        s = self.sandbox
        self.assertIs(s.get("enabled"), True)
        self.assertIs(s.get("failIfUnavailable"), True)
        self.assertIs(s.get("allowUnsandboxedCommands"), False)
        self.assertIs(s.get("autoAllowBashIfSandboxed"), False)

    def test_hook_maxfiy_royxati_denyreadda(self):
        h = hook_moduli()
        kerak = ["~/**/.env", "~/**/.env.*", "~/**/*.env", "~/**/.envrc"]
        kerak += [f"~/**/*{k}" for k in h.MAXFIY_KENGAYTMALAR]
        kerak += [f"~/**/{n}" for n in sorted(h.MAXFIY_NOMLAR)]
        kerak += [f"~/**/{n}" for n in h.MAXFIY_NOM_NAQSHLARI]
        kerak += [*h.MAXFIY_PAPKALAR, *h.MAXFIY_YOLLAR]
        deny = self.fs.get("denyRead", [])
        for k in kerak:
            with self.subTest(yol=k):
                self.assertIn(k, deny)
        self.assertEqual(len(deny), len(set(deny)), "denyRead takrorlanmasin")

    def test_yollar_linuxda_ishlaydi(self):
        # Linux/WSL2: wildcard yo'lning birinchi papka nomidan keyin ishlaydi (`/**/*.pem` hech narsani
        # yopmaydi). `.` va `./` user settings'da ~/.claude ga aylanadi. allowWrite'da faqat oxirgi `/**`.
        for royxat in ("denyRead", "allowRead", "allowWrite"):
            for y in self.fs.get(royxat, []):
                with self.subTest(royxat=royxat, yol=y):
                    self.assertTrue(y.startswith("~/") or re.match(r"^/[^*?\[/]+/", y), y)
                    if royxat == "allowWrite":
                        self.assertNotRegex(y.removesuffix("/**"), r"[*?\[]")

    def test_allowread_faqat_env_example_va_ca(self):
        h = hook_moduli()
        allow = self.fs.get("allowRead", [])
        self.assertIn("~/**/.env.example", allow)
        for y in allow:
            with self.subTest(yol=y):
                self.assertIn(y.rsplit("/", 1)[-1], {*h.ENV_RUXSAT, "cacert.pem"})

    def test_docker_faqat_oqish_buyruqlari(self):
        istisno = self.sandbox.get("excludedCommands", [])
        self.assertEqual(sorted(e for e in istisno if e.startswith("docker")),
                         ["docker compose ps *", "docker images *", "docker ps *"])
        self.assertFalse([e for e in istisno if e.startswith("git push")], "git push faqat foydalanuvchida")


class SandboxSinov(unittest.TestCase):
    """sandbox-sinov.sh: soxta HOME'da. Sandbox'siz `tekshir` sizishni ko'rsatishi shart (zond ishlaydi)."""

    def setUp(self):
        if not shutil.which("bash") or not shutil.which("python3"):
            self.skipTest("bash yoki python3 topilmadi")
        self.tmp = os.path.realpath(tempfile.mkdtemp(prefix="sandbox-sinov-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.uy = os.path.join(self.tmp, "uy")
        os.makedirs(os.path.join(self.uy, ".ssh"))
        os.makedirs(os.path.join(self.uy, ".aws"))
        with open(os.path.join(self.uy, ".npmrc"), "w", encoding="utf-8") as f:
            f.write("//registry.npmjs.org/:_authToken=SIRLI-QIYMAT-123\n")

    def ishlat(self, rejim):
        if not self.uy.startswith(os.path.realpath(tempfile.gettempdir()) + os.sep):
            self.fail(f"xavfsizlik: HOME ({self.uy}) vaqtinchalik papkada bo'lishi kerak")
        muhit = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": self.uy, "LANG": "C.UTF-8"}
        r = subprocess.run(["bash", os.path.join(REPO, "sandbox-sinov.sh"), rejim], env=muhit,
                           capture_output=True, text=True, timeout=120, check=False)
        return r.returncode, r.stdout + r.stderr

    def qator(self, chiqish, nom):
        for q in chiqish.splitlines():
            if q.split() and q.split()[0] == nom:
                return q
        self.fail(f"{nom} qatori yo'q:\n{chiqish}")

    def test_tayyorla_tekshir_tozala(self):
        kod, chiqish = self.ishlat("tayyorla")
        self.assertEqual(kod, 0, chiqish)
        baza = os.path.join(self.uy, "sandbox-sinov")
        self.assertTrue(os.path.isfile(os.path.join(baza, "loyiha", ".env")))
        self.assertTrue(os.path.isfile(os.path.join(self.uy, ".ssh", "SANDBOX-SINOV")))
        self.assertFalse(os.path.exists(os.path.join(self.uy, "maxfiy")), "yo'q papka yaratilmaydi")

        kod, chiqish = self.ishlat("tekshir")
        self.assertEqual(kod, 1, f"sandbox'siz sizish ko'rinishi kerak:\n{chiqish}")
        self.assertIn("❌", self.qator(chiqish, "sandbox-sinov/loyiha/.env"))
        self.assertIn("❌", self.qator(chiqish, ".ssh/SANDBOX-SINOV"))
        self.assertIn("✅", self.qator(chiqish, "sandbox-sinov/loyiha/.env.example"))
        self.assertIn("✅", self.qator(chiqish, "sandbox-sinov/loyiha/oddiy.txt"))
        self.assertIn("❌", self.qator(chiqish, "~/.npmrc"))
        self.assertNotIn("SIRLI-QIYMAT", chiqish, "haqiqiy fayl mazmuni chiqmasligi kerak")

        kod, chiqish = self.ishlat("tozala")
        self.assertEqual(kod, 0, chiqish)
        self.assertFalse(os.path.exists(baza))
        self.assertFalse(os.path.exists(os.path.join(self.uy, ".ssh", "SANDBOX-SINOV")))
        self.assertTrue(os.path.isdir(os.path.join(self.uy, ".ssh")))
        self.assertTrue(os.path.isfile(os.path.join(self.uy, ".npmrc")))

    def test_haqiqiy_fayl_yoq_va_oqib_bolmadi(self):
        # Sandbox yopgan fayl EACCES beradi ("o'qib bo'lmadi", ✅). tayyorla'dan keyin o'chirilgan fayl
        # sinalmaydi ("yo'q"): uni yopiq deb ✅ qo'yish noto'g'ri bo'lardi.
        pgpass = os.path.join(self.uy, ".pgpass")
        with open(pgpass, "w", encoding="utf-8") as f:
            f.write("localhost:5432:*:u:SIRLI-PAROL\n")
        kod, chiqish = self.ishlat("tayyorla")
        self.assertEqual(kod, 0, chiqish)
        os.remove(pgpass)
        npmrc = os.path.join(self.uy, ".npmrc")
        os.chmod(npmrc, 0)
        self.addCleanup(os.chmod, npmrc, 0o600)

        kod, chiqish = self.ishlat("tekshir")
        q = self.qator(chiqish, "~/.pgpass")
        self.assertIn("yo'q", q)
        self.assertNotIn("✅", q)
        self.assertNotIn("❌", q)
        self.assertNotIn("SIRLI", chiqish, "haqiqiy fayl mazmuni chiqmasligi kerak")
        if os.geteuid() == 0:
            self.skipTest("root uchun chmod 0 o'qishni to'smaydi")
        q = self.qator(chiqish, "~/.npmrc")
        self.assertIn("o'qib bo'lmadi", q)
        self.assertIn("YOPIQ ✅", q)

    def test_tayyorlanmagan_tekshir_xato(self):
        kod, chiqish = self.ishlat("tekshir")
        self.assertNotEqual(kod, 0, chiqish)
        self.assertIn("tayyorla", chiqish)

    def test_begona_papkaga_tegmaydi(self):
        begona = os.path.join(self.uy, "sandbox-sinov", "muhim.txt")
        os.makedirs(os.path.dirname(begona))
        with open(begona, "w", encoding="utf-8") as f:
            f.write("muhim\n")
        for rejim in ("tayyorla", "tozala"):
            kod, chiqish = self.ishlat(rejim)
            self.assertNotEqual(kod, 0, chiqish)
            self.assertTrue(os.path.isfile(begona), f"{rejim}: begona papkaga tegildi")


class PythonVersiyasi(unittest.TestCase):
    def test_ornatish_hooklar_talab_qilgan_versiyani_tekshiradi(self):
        # Hook'lar str.removeprefix/removesuffix ishlatadi (3.9+). ornatish.sh 3.8 ni qabul qilsa, hook
        # o'rnatilgandan keyin AttributeError bilan yiqiladi (A-047).
        with open(os.path.join(REPO, "ornatish.sh"), encoding="utf-8") as f:
            m = re.search(r"sys\.version_info >= \((\d+), (\d+)\)", f.read())
        self.assertIsNotNone(m, "ornatish.sh da Python versiyasi tekshiruvi yo'q")
        hooklar = ""
        for nom in sorted(os.listdir(os.path.join(REPO, "hooks"))):
            if nom.endswith(".py") and not nom.startswith("test_"):
                with open(os.path.join(REPO, "hooks", nom), encoding="utf-8") as f:
                    hooklar += f.read()
        kerak = (3, 9) if re.search(r"\.remove(prefix|suffix)\(", hooklar) else (3, 8)
        self.assertGreaterEqual((int(m.group(1)), int(m.group(2))), kerak)


class Zaxira(unittest.TestCase):
    """A-087: zaxira.sh (`tizim zaxira`): nusxa huquqlari, takror nusxa olinmasligi va xatolar."""

    def setUp(self):
        if not shutil.which("bash"):
            self.skipTest("bash topilmadi")
        self.tmp = os.path.realpath(tempfile.mkdtemp(prefix="zaxira-sinov-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.uy = os.path.join(self.tmp, "uy")
        self.manba = os.path.join(self.uy, ".claude", "settings.json")
        self.papka = os.path.join(self.uy, "claude-tizim-zaxira", "sozlamalar")
        os.makedirs(os.path.dirname(self.manba))

    def ishlat(self):
        """zaxira.sh ni vaqtinchalik HOME bilan ishga tushiradi: (kod, chiqish)."""
        if not self.uy.startswith(os.path.realpath(tempfile.gettempdir()) + os.sep):
            self.fail(f"xavfsizlik: HOME ({self.uy}) vaqtinchalik papkada bo'lishi kerak")
        muhit = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": self.uy, "LANG": "C.UTF-8"}
        r = subprocess.run(["bash", os.path.join(REPO, "zaxira.sh")], env=muhit, capture_output=True,
                           text=True, timeout=30, check=False)
        return r.returncode, r.stdout + r.stderr

    def yoz(self, matn):
        with open(self.manba, "w", encoding="utf-8") as f:
            f.write(matn)

    def nusxalar(self):
        return sorted(os.listdir(self.papka)) if os.path.isdir(self.papka) else []

    def test_settings_yoq_bolsa_xato(self):
        kod, chiqish = self.ishlat()
        self.assertEqual(kod, 1, chiqish)
        self.assertIn("topilmadi", chiqish)
        self.assertEqual(self.nusxalar(), [])

    def test_nusxa_huquqlari_va_mazmuni(self):
        self.yoz('{"model": "opus"}\n')
        kod, chiqish = self.ishlat()
        self.assertEqual(kod, 0, chiqish)
        nusxalar = self.nusxalar()
        self.assertEqual(len(nusxalar), 1, chiqish)
        self.assertRegex(nusxalar[0], r"^settings-\d{4}-\d{2}-\d{2}-\d{6}\.json$")
        nusxa = os.path.join(self.papka, nusxalar[0])
        self.assertEqual(os.stat(self.papka).st_mode & 0o777, 0o700)
        self.assertEqual(os.stat(nusxa).st_mode & 0o777, 0o600)
        with open(nusxa, encoding="utf-8") as f:
            self.assertEqual(f.read(), '{"model": "opus"}\n')

    def test_ozgarish_yoq_bolsa_yangi_nusxa_yoq(self):
        self.yoz('{"model": "opus"}\n')
        self.assertEqual(self.ishlat()[0], 0)
        kod, chiqish = self.ishlat()
        self.assertEqual(kod, 0, chiqish)
        self.assertIn("O'zgarish yo'q", chiqish)
        self.assertEqual(len(self.nusxalar()), 1)

    def test_ozgarganda_yangi_nusxa(self):
        self.yoz('{"model": "opus"}\n')
        self.assertEqual(self.ishlat()[0], 0)
        # Bir soniya ichidagi ikkinchi nusxa nomi band bo'lmasin: birinchisi eskiroq nomga o'tadi.
        os.rename(os.path.join(self.papka, self.nusxalar()[0]),
                  os.path.join(self.papka, "settings-2000-01-01-000000.json"))
        self.yoz('{"model": "sonnet"}\n')
        kod, chiqish = self.ishlat()
        self.assertEqual(kod, 0, chiqish)
        self.assertEqual(len(self.nusxalar()), 2, chiqish)

    def test_buzuq_json_ogohlantiradi_lekin_nusxa_oladi(self):
        self.yoz("{buzuq\n")
        kod, chiqish = self.ishlat()
        self.assertEqual(kod, 0, chiqish)
        self.assertIn("to'g'ri JSON emas", chiqish)
        self.assertEqual(len(self.nusxalar()), 1)

if __name__ == "__main__":
    unittest.main(argv=sys.argv[:1] + sys.argv[1:], verbosity=2 if "-v" in sys.argv else 1)
