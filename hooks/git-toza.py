#!/usr/bin/env python3
"""Sandbox placeholder'larisiz git holati: `git status --short -uall` kabi chiqadi.

Sandbox (Linux, bubblewrap) Bash buyrug'i ishlayotganda himoyalangan, lekin hali yo'q yo'llarga
(`.bashrc`, `.mcp.json`, `.claude/skills`, `Edit(...)` deny'dagi aniq nomlar) placeholder qo'yadi va buyruq
tugagach olib tashlaydi (umumiy/git.md, 9-bo'lim). Buyruq ichidan ular `/dev/null` char device bo'lib
ko'rinadi va `git status` da `??` bilan chiqadi. Skript faqat shularni olib tashlaydi:
  - yozuv `??` (kuzatilmaydigan) va
  - `lstat` bo'yicha char device, rdev'i `/dev/null` niki bilan bir xil.
Oddiy fayl, symlink va kuzatiladigan fayllar doim ko'rinadi. Sandbox'dan tashqarida natija
`git status --short -uall` bilan bir xil. O'ldirilgan sessiyadan qolgan placeholder 0 baytli oddiy fayl:
u ko'rinadi (`claude doctor`, keyin `rm`).

Ishlatish:
  python3 git-toza.py [papka]   papka berilmasa, joriy papka

Chiqish: stdout'da o'zgarishlar (`XY yo'l`), stderr'da xulosa.
Exit kodi: 0 toza, 1 o'zgarish bor, 2 git repo emas yoki git xatosi. Faqat o'qiydi.
"""

import os
import stat
import subprocess
import sys


def git(papka, *args):
    r = subprocess.run(["git", "-C", papka, *args], capture_output=True, timeout=60, check=False)
    if r.returncode != 0:
        raise RuntimeError(os.fsdecode(r.stderr).strip() or f"git {args[0]}: exit {r.returncode}")
    return r.stdout


def placeholdermi(yol, null_rdev):
    try:
        st = os.lstat(yol)
    except OSError:
        return False
    return stat.S_ISCHR(st.st_mode) and st.st_rdev == null_rdev


def holat(papka):
    """(o'zgarishlar, o'tkazilgan placeholder'lar soni). Porcelain yo'llari repo ildiziga nisbatan."""
    ildiz = git(papka, "rev-parse", "--show-toplevel").rstrip(b"\n")
    try:
        null_rdev = os.stat(os.devnull).st_rdev
    except OSError:
        null_rdev = None  # /dev/null yo'q: hech narsa yashirilmaydi
    qismlar = git(papka, "status", "--porcelain=v1", "-z", "-uall").split(b"\0")
    qatorlar, otkazildi, i = [], 0, 0
    while i < len(qismlar):
        yozuv = qismlar[i]
        i += 1
        if not yozuv:
            continue
        xy, yol = yozuv[:2], yozuv[3:]
        if xy[:1] in (b"R", b"C"):  # nomi o'zgargan: keyingi qism eski yo'l
            yol = qismlar[i] + b" -> " + yol
            i += 1
        elif xy == b"??" and null_rdev is not None and placeholdermi(os.path.join(ildiz, yol), null_rdev):
            otkazildi += 1
            continue
        qatorlar.append(f"{os.fsdecode(xy)} {os.fsdecode(yol)}")
    return qatorlar, otkazildi


def main(argv):
    if argv and argv[0] in ("-h", "--help", "--yordam"):
        print(__doc__.strip())
        return 0
    if len(argv) > 1:
        print("Ishlatish: python3 git-toza.py [papka]", file=sys.stderr)
        return 2
    try:
        qatorlar, otkazildi = holat(argv[0] if argv else ".")
    except (OSError, RuntimeError, subprocess.SubprocessError) as e:
        print(f"git-toza: {e}", file=sys.stderr)
        return 2
    for q in qatorlar:
        print(q)
    xulosa = f"{len(qatorlar)} ta o'zgarish" if qatorlar else "toza"
    if otkazildi:
        xulosa += f" (sandbox placeholder: {otkazildi} ta o'tkazildi)"
    print(f"git-toza: {xulosa}", file=sys.stderr)
    return 1 if qatorlar else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
