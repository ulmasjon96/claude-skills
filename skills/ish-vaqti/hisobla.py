#!/usr/bin/env python3
"""git log vaqtlaridan ish sessiyalari va soatlarni hisoblaydi.

Ishlatish:
  python3 hisobla.py [--repo PAPKA] [--muallif EMAIL ...] [--dan YYYY-MM-DD] [--gacha YYYY-MM-DD]
                     [--tanaffus DAQIQA] [--qoshimcha DAQIQA] [--tz +05:00] [--guruh]

Usul:
  - Muallifning barcha branch'lardagi commit'lari author vaqti bo'yicha tartiblanadi. --muallif bir
    necha marta berilsa, hamma email'lar bitta hisobda: bir vaqtdagi sessiyalar ikki marta sanalmaydi.
  - Ikki commit orasidagi farq --tanaffus dan katta bo'lsa, yangi sessiya boshlanadi.
  - Sessiya davomiyligi: oxirgi commit - birinchi commit + --qoshimcha. Qo'shimcha vaqt birinchi
    commit'dan oldingi ishni (o'qish, sozlash) hisobga oladi.
  - --guruh: vaqt commit scope'i bo'yicha taqsimlanadi, masalan feat(tolov) -> tolov. Birinchi commit
    --qoshimcha oladi, qolganlari o'zidan oldingi commit'gacha bo'lgan vaqtni oladi.

Natija taxminiy: commit'siz ish, rebase va amend vaqtni buzadi. Hech narsa yozmaydi.
Chiqish kodi: 0 natija bor, 1 commit topilmadi, 2 noto'g'ri ishlatish yoki git xatosi.
"""

import argparse
import re
import subprocess
import sys
from collections import OrderedDict, defaultdict
from datetime import date, datetime, timedelta, timezone

SCOPE = re.compile(r"^[a-z]+(?:\(([^)]+)\))?!?:", re.IGNORECASE)


def tz_parse(qiymat):
    m = re.match(r"^([+-])(\d{2}):?(\d{2})$", qiymat)
    if not m:
        raise argparse.ArgumentTypeError("format: +05:00")
    belgi = 1 if m.group(1) == "+" else -1
    return timezone(belgi * timedelta(hours=int(m.group(2)), minutes=int(m.group(3))))


def sana(qiymat):
    try:
        return date.fromisoformat(qiymat)
    except ValueError:
        raise argparse.ArgumentTypeError("format: YYYY-MM-DD")


def git(repo, *args, topilmasa_bosh=False):
    """git stdout'i. topilmasa_bosh: `git config --get` kalit yo'q bo'lsa 1 qaytaradi, bu xato emas."""
    r = subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True)
    if topilmasa_bosh and r.returncode == 1:
        return ""
    if r.returncode != 0:
        print(f"git xatosi: {r.stderr.strip()}", file=sys.stderr)
        sys.exit(2)
    return r.stdout


def soat(td):
    return f"{td.total_seconds() / 3600:.1f}"


def main():
    p = argparse.ArgumentParser(description="git log'dan ish soatlari (taxminiy)")
    p.add_argument("--repo", default=".")
    p.add_argument("--muallif", action="append",
                   help="author email, bir necha marta berish mumkin; standart: git config user.email")
    p.add_argument("--dan", type=sana)
    p.add_argument("--gacha", type=sana)
    p.add_argument("--tanaffus", type=int, default=45, help="daqiqa, standart 45")
    p.add_argument("--qoshimcha", type=int, default=30, help="daqiqa, standart 30")
    p.add_argument("--tz", type=tz_parse, default=tz_parse("+05:00"))
    p.add_argument("--guruh", action="store_true", help="commit scope bo'yicha taqsimlash")
    a = p.parse_args()
    if a.tanaffus <= 0 or a.qoshimcha < 0:
        p.error("--tanaffus musbat, --qoshimcha manfiy bo'lmasligi kerak")

    mualliflar = {m.strip().lower() for m in a.muallif
                  or [git(a.repo, "config", "--get", "user.email", topilmasa_bosh=True)]}
    mualliflar.discard("")
    if not mualliflar:
        p.error("muallif aniqlanmadi: --muallif bering")

    commitlar = []
    # --all emas: u refs/stash va refs/notes ni ham oladi, stash 2-3 commit va soxta sessiya qo'shadi.
    for q in git(a.repo, "log", "--branches", "--tags", "--remotes",
                 "--format=%H%x1f%aI%x1f%ae%x1f%s").splitlines():
        h, vaqt, email, xabar = q.split("\x1f", 3)
        if email.lower() not in mualliflar:
            continue
        t = datetime.fromisoformat(vaqt).astimezone(a.tz)
        if (a.dan and t.date() < a.dan) or (a.gacha and t.date() > a.gacha):
            continue
        commitlar.append((t, h[:7], xabar))
    if not commitlar:
        print("Commit topilmadi: muallif, davr yoki repo'ni tekshiring.")
        return 1
    commitlar.sort()

    tanaffus, qoshimcha = timedelta(minutes=a.tanaffus), timedelta(minutes=a.qoshimcha)
    sessiyalar, guruhlar = [], defaultdict(timedelta)
    oldingi = None
    for t, _h, xabar in commitlar:
        if oldingi is None or t - oldingi > tanaffus:
            sessiyalar.append([t, t, 0])
            ulush = qoshimcha
        else:
            ulush = t - oldingi
        s = sessiyalar[-1]
        s[1], s[2] = t, s[2] + 1
        m = SCOPE.match(xabar)
        guruhlar[(m.group(1) if m and m.group(1) else "(scope yo'q)")] += ulush
        oldingi = t

    kunlar = OrderedDict()
    for bosh, oxir, soni in sessiyalar:
        kunlar.setdefault(bosh.date(), []).append((bosh, oxir, soni))

    print(f"Muallif: {', '.join(sorted(mualliflar))}; davr: {commitlar[0][0]:%Y-%m-%d} .. {commitlar[-1][0]:%Y-%m-%d}; "
          f"tanaffus: {a.tanaffus} daq; qo'shimcha: {a.qoshimcha} daq; vaqt: UTC{a.tz.tzname(None)[3:] or '+00:00'}\n")
    print("| Sana | Sessiyalar | Vaqt oralig'i | Commit | Soat |")
    print("| --- | --- | --- | --- | --- |")
    jami = timedelta()
    for kun, ss in kunlar.items():
        davom = sum((o - b + qoshimcha for b, o, _ in ss), timedelta())
        jami += davom
        oraliq = ", ".join(f"{(b - qoshimcha):%H:%M}–{o:%H:%M}" for b, o, _ in ss)
        print(f"| {kun} | {len(ss)} | {oraliq} | {sum(n for *_, n in ss)} | {soat(davom)} |")
    print(f"\nJami: {len(sessiyalar)} sessiya, {len(commitlar)} commit, {soat(jami)} soat")

    if a.guruh:
        print("\n| Scope | Soat |")
        print("| --- | --- |")
        for nom, td in sorted(guruhlar.items(), key=lambda x: -x[1]):
            print(f"| {nom} | {soat(td)} |")
    return 0


if __name__ == "__main__":
    sys.exit(main())
