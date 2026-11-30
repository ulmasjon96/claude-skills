#!/usr/bin/env python3
"""Skill skriptlari testi (faqat Python stdlib): skills/skill-yangi/tekshir.py (tizimning sifat
darvozasi) va skills/ish-vaqti/hisobla.py (git log'dan ish soatlari).

tekshir.py funksiyalari to'g'ridan-to'g'ri chaqiriladi: buzilsa, `tizim tekshir` jimgina "buzilgan 0"
demasligi kerak. hisobla.py vaqtinchalik git repo'da, author vaqti aniq berilgan commit'lar bilan
ishga tushiriladi.

Ishga tushirish (repo ildizidan):
  python3 test_skriptlar.py        # `tizim tekshir` ham shuni chaqiradi
  python3 test_skriptlar.py -v     # har bir holat

Exit kodi: 0 bo'lsa, hammasi o'tdi. 1 bo'lsa, kamida bitta holat yiqildi.
"""

import importlib.util
import os
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

REPO = os.path.dirname(os.path.abspath(__file__))
HISOBLA = os.path.join(REPO, "skills", "ish-vaqti", "hisobla.py")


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


def yukla(yol, nom):
    spec = importlib.util.spec_from_file_location(nom, yol)
    modul = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modul)
    return modul


T = yukla(os.path.join(REPO, "skills", "skill-yangi", "tekshir.py"), "tekshir")


class TekshirPy(unittest.TestCase):
    def havola_repo(self):
        """Vaqtinchalik git repo: kuzatiladigan a.md -> b.md havolasi bilan."""
        papka = tempfile.TemporaryDirectory(prefix="havola-sinov-")
        self.addCleanup(papka.cleanup)
        repo = os.path.realpath(papka.name)
        subprocess.run(["git", "init", "-q", repo], check=True, timeout=20)
        for nom, matn in (("a.md", "# A\n\n[b](b.md)\n"), ("b.md", "# B\n")):
            with open(os.path.join(repo, nom), "w", encoding="utf-8") as f:
                f.write(matn)
        subprocess.run(["git", "-C", repo, "add", "a.md", "b.md"], check=True, timeout=20)
        return repo

    def test_havolalar_kuzatilmagan_oqilmaydigan_fayl_otkaziladi(self):
        # Sandbox placeholder'i (masalan .claude/loop.md: /dev/null char device, git kuzatmaydi)
        # `tizim tekshir` ni PermissionError bilan yiqitmasligi kerak.
        if os.geteuid() == 0:
            self.skipTest("root uchun chmod 0 o'qishni to'smaydi")
        repo = self.havola_repo()
        yol = os.path.join(repo, "loop.md")
        open(yol, "w", encoding="utf-8").close()
        os.chmod(yol, 0)
        with mock.patch.object(T, "REPO", repo):
            soni, xato, otkazildi = T.havolalar_tekshir()
        self.assertEqual(xato, [])
        self.assertEqual(soni, 2)
        self.assertEqual(otkazildi, ["loop.md"])

    def test_havolalar_kuzatiladigan_oqilmaydigan_fayl_xato(self):
        # Git kuzatadigan fayl o'tkazib yuborilmaydi: o'qib bo'lmasa, yiqilish o'rniga xato satri.
        if os.geteuid() == 0:
            self.skipTest("root uchun chmod 0 o'qishni to'smaydi")
        repo = self.havola_repo()
        os.chmod(os.path.join(repo, "b.md"), 0)
        with mock.patch.object(T, "REPO", repo):
            _, xato, otkazildi = T.havolalar_tekshir()
        self.assertEqual(otkazildi, [])
        self.assertEqual(len(xato), 1, xato)
        self.assertIn("b.md: o'qib bo'lmadi", xato[0])

    def test_slug_github_uslubida(self):
        holatlar = {
            "6.1. `pre-himoya.py` (`PreToolUse`)": "61-pre-himoyapy-pretooluse",
            "Qidiruv chuqurligi": "qidiruv-chuqurligi",
            "4. O'zgarishlar": "4-ozgarishlar",
            "[Havola](x.md) va `kod`": "havola-va-kod",
            "15.3. `rm -rf`ni bloklash": "153-rm--rfni-bloklash",
        }
        for matn, kutilgan in holatlar.items():
            with self.subTest(matn=matn):
                self.assertEqual(T.slug(matn), kutilgan)

    def test_anchorlar_takror_va_kod_bloki(self):
        qatorlar = ["# A", "## A", "```", "# Kod ichida", "```", "### A #", "## B"]
        self.assertEqual(T.anchorlar(qatorlar), {"a", "a-1", "a-2", "b"})

    def test_ichma_ich_va_tilda_kod_bloklari(self):
        # To'rt backtick ichidagi uch backtick blokni yopmaydi, `~~~` ham kod bloki (A-223).
        qatorlar = ["# A", "````markdown", "```bash", "## Kod 1", "```", "## Kod 2", "````",
                    "~~~", "## Kod 3", "~~~", "## B", "```", "## Kod 4", "```` ", "## C"]
        self.assertEqual(T.anchorlar(qatorlar), {"a", "b", "c"})
        self.assertEqual(T.bolim_raqamlari(["````", "## 9. Ichki", "```", "## 8. Ichki", "````", "## 4. Tashqi"]),
                         {"4"})
        self.assertEqual([n for n, _ in T.kod_tashqarisi(["a", "~~~", "[x](y.md)", "~~~", "b"])], [1, 5])

    def test_bolim_raqamlari(self):
        qatorlar = ["## 4. Sarlavha", "### 1.2. Ichki", "```", "## 9. Kod ichida", "```", "## Raqamsiz", "#### 7 Nuqtasiz"]
        self.assertEqual(T.bolim_raqamlari(qatorlar), {"4", "1.2", "7"})

    def test_frontmatter(self):
        maydon, oxiri = T.frontmatter(["---", "name: x", 'description: "y z"', "---", "tana"])
        self.assertEqual((maydon, oxiri), ({"name": "x", "description": "y z"}, 3))
        self.assertEqual(T.frontmatter(["---", "name: x", "tana"]), (None, 0))
        self.assertEqual(T.frontmatter(["name: x"]), (None, 0))

    def test_bolim_havola_naqshi(self):
        holatlar = {
            "`ish-tartibi.md`, 4-bo'lim": ("ish-tartibi.md", ["4"]),
            "`postgres.md` ning 4-bo'limi": ("postgres.md", ["4"]),
            "`redis.md` (5–6-bo'limlar)": ("redis.md", ["5", "6"]),
            "`~/.claude/umumiy/git.md`, 7-bo'lim": ("~/.claude/umumiy/git.md", ["7"]),
        }
        for matn, (fayl, raqamlar) in holatlar.items():
            with self.subTest(matn=matn):
                m = T.BOLIM_HAVOLA.search(matn)
                self.assertIsNotNone(m)
                self.assertEqual(m.group(1), fayl)
                self.assertEqual(T.re.findall(r"\d+(?:\.\d+)?", m.group(2)), raqamlar)

    def test_buzilgan_yol_va_bolim_topiladi(self):
        # "buzilgan: 0" jimgina chiqmasligi kerak: yo'q bo'lim va yo'q fayl xato beradi.
        def oqi(yol):
            with open(yol, encoding="utf-8") as f:
                return f.read().splitlines()

        yol = os.path.join(REPO, "umumiy", "sinov-yoq.md")
        self.assertEqual(T.yol_va_bolim_tekshir(yol, ["`ish-tartibi.md`, 1-bo'lim", "`~/.claude/umumiy/git.md`"], oqi), [])
        xato = T.yol_va_bolim_tekshir(yol, ["`ish-tartibi.md`, 99-bo'lim", "`~/.claude/umumiy/yoq-fayl.md`"], oqi)
        self.assertEqual(len(xato), 2, xato)
        self.assertIn("99-bo'lim yo'q", xato[0])
        self.assertIn("yo'l yo'q", xato[1])

    def skill_yoz(self, papka, frontmatter, tana="```text\n/sinov-skill\n```\n"):
        os.makedirs(papka)
        with open(os.path.join(papka, "SKILL.md"), "w", encoding="utf-8") as f:
            f.write("---\n" + frontmatter + "---\n\n# Sinov\n\n" + tana)

    def test_skill_tekshir(self):
        togri = ("name: sinov-skill\ndescription: Sinov. Qachon: test.\nargument-hint: \"[x]\"\n"
                 "disable-model-invocation: true\nallowed-tools: Read\n")
        with tempfile.TemporaryDirectory() as tmp:
            papka = os.path.join(tmp, "sinov-skill")
            self.skill_yoz(papka, togri)
            self.assertEqual(T.skill_tekshir(papka), ([], []))
        buzuq = "name: boshqa-nom\ndescription: Sinov.\nargument-hint: x\ndisable-model-invocation: false\n"
        with tempfile.TemporaryDirectory() as tmp:
            papka = os.path.join(tmp, "sinov-skill")
            self.skill_yoz(papka, buzuq, "Matn, [yo'q](yoq.md).\n")
            xato, _ = T.skill_tekshir(papka)
            matn = "\n".join(xato)
            for kutilgan in ("`allowed-tools` yo'q", "papka nomiga", "\"Qachon:\" yo'q", "`disable-model-invocation: true`",
                             "kod bloki bilan misol yo'q", "havola qilingan fayl yo'q: yoq.md"):
                with self.subTest(kutilgan=kutilgan):
                    self.assertIn(kutilgan, matn)


class HisoblaPy(unittest.TestCase):
    """hisobla.py: vaqtinchalik repo, vaqt mintaqasi +05:00."""

    COMMITLAR = (
        ("a@example.com", "2026-11-02T10:00:00+05:00", "feat(tolov): a"),
        ("b@example.com", "2026-11-02T10:10:00+05:00", "docs: b"),
        ("a@example.com", "2026-11-02T10:20:00+05:00", "fix(tolov): c"),
        ("a@example.com", "2026-11-02T12:00:00+05:00", "feat(bot): d"),
        ("b@example.com", "2026-11-03T09:00:00+05:00", "feat(bot): e"),
    )

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.repo = cls.tmp.name
        subprocess.run(["git", "init", "-q", cls.repo], check=True)
        for email, sana, xabar in cls.COMMITLAR:
            muhit = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL=email, GIT_AUTHOR_DATE=sana,
                         GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL=email, GIT_COMMITTER_DATE=sana)
            subprocess.run(["git", "-C", cls.repo, "commit", "-q", "--allow-empty", "--no-verify", "-m", xabar],
                           env=muhit, check=True)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def ishlat(self, *args):
        r = subprocess.run([sys.executable, HISOBLA, "--repo", self.repo, "--tz", "+05:00", *args],
                           capture_output=True, text=True, check=False)
        return r.returncode, r.stdout + r.stderr

    def test_sessiyalar_va_qoshimcha_vaqt(self):
        # 10:00–10:20 (20 + 30 daqiqa) va 12:00 (30 daqiqa): 80 daqiqa.
        kod, chiqish = self.ishlat("--muallif", "a@example.com")
        self.assertEqual(kod, 0, chiqish)
        self.assertIn("Jami: 2 sessiya, 3 commit, 1.3 soat", chiqish)

    def test_scope_boyicha_taqsimlash(self):
        kod, chiqish = self.ishlat("--muallif", "a@example.com", "--guruh")
        self.assertEqual(kod, 0, chiqish)
        self.assertIn("| tolov | 0.8 |", chiqish)  # 30 + 20 daqiqa
        self.assertIn("| bot | 0.5 |", chiqish)

    def test_bir_nechta_email_bitta_hisobda(self):
        # Alohida ishga tushirib qo'shilsa, 10:10 dagi commit 10:00–10:20 sessiyasini ikki marta sanaydi (A-069).
        kod, chiqish = self.ishlat("--muallif", "a@example.com", "--muallif", "B@Example.com")
        self.assertEqual(kod, 0, chiqish)
        self.assertIn("Jami: 3 sessiya, 5 commit, 1.8 soat", chiqish)

    def test_davr_filtri(self):
        kod, chiqish = self.ishlat("--muallif", "a@example.com", "--muallif", "b@example.com",
                                   "--dan", "2026-11-03", "--gacha", "2026-11-03")
        self.assertEqual(kod, 0, chiqish)
        self.assertIn("Jami: 1 sessiya, 1 commit, 0.5 soat", chiqish)

    def test_commit_topilmasa_exit_1(self):
        kod, chiqish = self.ishlat("--muallif", "yoq@example.com")
        self.assertEqual(kod, 1, chiqish)

    def test_email_sozlanmagan_bolsa_tushunarli_xabar(self):
        # `git config --get` topilmasa 1 qaytaradi: bu git xatosi emas (A-211).
        with tempfile.TemporaryDirectory() as uy:
            muhit = dict(os.environ, HOME=uy, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
            r = subprocess.run([sys.executable, HISOBLA, "--repo", self.repo], capture_output=True,
                               text=True, env=muhit, check=False)
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("muallif aniqlanmadi", r.stderr)
        self.assertNotIn("git xatosi", r.stderr)

    def test_stash_commitlari_hisoblanmaydi(self):
        # `git log --all` refs/stash ni ham oladi: stash 2-3 commit va soxta sessiya qo'shadi (A-212).
        with tempfile.TemporaryDirectory() as repo:
            def muhit(sana):
                return dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="a@example.com",
                            GIT_AUTHOR_DATE=sana, GIT_COMMITTER_NAME="t",
                            GIT_COMMITTER_EMAIL="a@example.com", GIT_COMMITTER_DATE=sana)
            subprocess.run(["git", "init", "-q", repo], check=True)
            fayl = os.path.join(repo, "a.txt")
            with open(fayl, "w", encoding="utf-8") as f:
                f.write("1\n")
            subprocess.run(["git", "-C", repo, "add", "a.txt"], check=True)
            subprocess.run(["git", "-C", repo, "commit", "-q", "--no-verify", "-m", "feat: a"],
                           env=muhit("2026-11-02T10:00:00+05:00"), check=True)
            with open(fayl, "w", encoding="utf-8") as f:
                f.write("2\n")
            subprocess.run(["git", "-C", repo, "stash", "-q"], env=muhit("2026-11-02T15:00:00+05:00"),
                           check=True)
            r = subprocess.run([sys.executable, HISOBLA, "--repo", repo, "--tz", "+05:00", "--muallif",
                                "a@example.com"], capture_output=True, text=True, check=False)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("Jami: 1 sessiya, 1 commit, 0.5 soat", r.stdout)


if __name__ == "__main__":
    unittest.main(argv=sys.argv[:1] + sys.argv[1:], verbosity=2 if "-v" in sys.argv else 1)
