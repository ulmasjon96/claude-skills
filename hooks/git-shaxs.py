#!/usr/bin/env python3
"""Git shaxsi: joriy repo'dagi `git config user.email` ni TIZIM_GIT_EMAIL bilan solishtiradi.

Kutilgan email: TIZIM_GIT_EMAIL muhit o'zgaruvchisi, u bo'lmasa repo'dagi tizim.sh dagi
`TIZIM_GIT_EMAIL="..."` qatori (hooks/ papkasining yonida).

Ishlatilishi:
  1. SessionStart hook (stdin JSON, `cwd`): email mos kelmasa, `systemMessage` (foydalanuvchiga)
     va `additionalContext` (Claude'ga) bilan ogohlantiradi. Hech narsani bloklamaydi, doim exit 0.
  2. `python3 git-shaxs.py --tekshir [papka]`: bitta qator, ✅, ⚠️ yoki ℹ️ (`tizim tekshir`).
  3. `python3 git-shaxs.py --holat [papka]`: git user.name va user.email (`tizim holat`).

Faqat o'qiydi: git sozlamasini o'zi o'zgartirmaydi, tuzatish buyrug'ini ko'rsatadi.
"""

import json
import os
import re
import subprocess
import sys

TIZIM_SH = os.path.join(os.path.dirname(os.path.dirname(os.path.realpath(__file__))), "tizim.sh")
EMAIL_QATOR = re.compile(r"""^\s*(?:export\s+)?TIZIM_GIT_EMAIL=["']?([^"'\s#]*)""")


def kutilgan_email():
    email = os.environ.get("TIZIM_GIT_EMAIL", "").strip()
    if email:
        return email
    try:
        with open(TIZIM_SH, encoding="utf-8") as f:
            for qator in f:
                m = EMAIL_QATOR.match(qator)
                if m:
                    return m.group(1).strip()
    except OSError:
        pass
    return ""


def git(papka, *args):
    """git buyrug'ining stdout'i; xato bo'lsa None."""
    try:
        r = subprocess.run(["git", "-C", papka, *args], capture_output=True, text=True, timeout=5)
    except (OSError, subprocess.SubprocessError):
        return None
    return r.stdout.strip() if r.returncode == 0 else None


def solishtir(papka):
    """(holat, matn): holat `mos`, `farq`, `repo_emas` yoki `sozlanmagan`."""
    kutilgan = kutilgan_email()
    if not kutilgan:
        return "sozlanmagan", "ℹ️ TIZIM_GIT_EMAIL sozlanmagan (tizim.sh): git email tekshirilmadi"
    if git(papka, "rev-parse", "--is-inside-work-tree") != "true":
        return "repo_emas", f"ℹ️ git repo emas ({papka}): git email tekshirilmadi"
    joriy = git(papka, "config", "--get", "user.email") or ""
    if joriy.lower() == kutilgan.lower():
        return "mos", f"✅ git user.email: {joriy}"
    buyruqlar = [f'git config user.email "{kutilgan}"']
    # Lokal qiymat global'ni yopadi: u bo'lsa, global buyruq ogohlantirishni yo'qotmaydi (A-079).
    if not git(papka, "config", "--local", "--get", "user.email"):
        globali = git(papka, "config", "--global", "--get", "user.email") or ""
        if globali.lower() != kutilgan.lower():
            buyruqlar.append(f'git config --global user.email "{kutilgan}"')
    joriy = joriy or "yo'q"
    matn = (f"⚠️ git user.email ({joriy}) TIZIM_GIT_EMAIL ({kutilgan}) ga mos emas, "
            f"repo: {papka}. Tuzatish (o'zingiz bajaring): " + " yoki ".join(f"`{b}`" for b in buyruqlar))
    return "farq", matn


def holat(papka):
    nom = git(papka, "config", "--get", "user.name") or "(yo'q)"
    email = git(papka, "config", "--get", "user.email") or "(yo'q)"
    kutilgan = kutilgan_email()
    belgi = ""
    if kutilgan:
        belgi = "  ✅" if email.lower() == kutilgan.lower() else f"  ⚠️ kutilgan: {kutilgan}"
    print(f"git user.name:  {nom}")
    print(f"git user.email: {email}{belgi}")


def sessiya():
    try:
        data = json.load(sys.stdin)
    except (ValueError, OSError):
        data = {}
    papka = data.get("cwd") or os.getcwd()
    tur, matn = solishtir(papka)
    if tur == "farq":
        print(json.dumps({
            "systemMessage": matn,
            "hookSpecificOutput": {
                "hookEventName": "SessionStart",
                "additionalContext": matn + " Commit qilishdan oldin foydalanuvchiga shuni ayt. "
                                            "Git sozlamasini o'zing o'zgartirma.",
            },
        }, ensure_ascii=False))


def main(argv):
    papka = argv[1] if len(argv) > 1 else os.getcwd()
    if argv[:1] == ["--tekshir"]:
        print(solishtir(papka)[1])
    elif argv[:1] == ["--holat"]:
        holat(papka)
    elif argv[:1] in (["-h"], ["--help"]):
        print(__doc__)
    else:
        sessiya()
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except Exception as xato:  # sessiya boshlanishini buzmasin
        print(f"git-shaxs hook xatosi: {xato}", file=sys.stderr)
        sys.exit(0)
