---
name: skill-yangi
description: claude-tizim repo'siga yangi skill qo'shadi - nom va mavjud skill'lar bilan o'xshashlikni tekshiradi, umumiy/ dan foydalanadi, SKILL.md va yordamchi fayllarni andoza bo'yicha yozadi, README 3.1 tekshiruv ro'yxatini tekshir.py bilan o'tkazadi, CLAUDE.md guruhli ro'yxati va 10-ish-tizimi.md jadvalini yangilaydi, claude plugin validate'ni ishga tushiradi va ornatish.sh buyrug'ini foydalanuvchiga beradi. Faqat claude-tizim repo'sida ishlaydi. Qachon: tizimga yangi /buyruq kerak bo'lganda.
argument-hint: "<nom> [qisqa tavsif]"
disable-model-invocation: true
allowed-tools: Read(~/.claude/umumiy/**) Bash(git status *) Bash(git diff *) Bash(git log *) Bash(git branch *) Bash(git switch *) Bash(git add *) Bash(git commit *) Bash(git rev-parse *) Bash(git grep *) Bash(git ls-files *) Bash(python3 ${CLAUDE_SKILL_DIR}/tekshir.py *) Bash(claude plugin validate *) Bash(wc -l *) Bash(readlink -f *)
---

# /skill-yangi — claude-tizim'ga yangi skill

Argumentlar: $ARGUMENTS

Qoidalar:
- `~/.claude/umumiy/ish-tartibi.md`: branch, commit, hisobot;
- repo'dagi `README.md`, 3.1-bo'lim: yangi skill tartibi va tekshiruv ro'yxati;
- `~/.claude/umumiy/integratsiya.md`, 1-bo'lim: tashqi xizmat bo'lsa.

Andoza va atamalar: [andoza.md](andoza.md). Tekshiruv skripti: [tekshir.py](tekshir.py).

## 1. Repo'ni tekshirish

```bash
git rev-parse --show-toplevel
dirname "$(readlink -f ~/.claude/hooks)"
```

- Ikkalasi bir xil bo'lmasa, to'xta: skill faqat claude-tizim repo'sida ishlaydi. Repo yo'lini ayt va o'sha papkada Claude'ni ochishni taklif qil.
- Branch: `ish-tartibi.md`, 1-bo'lim. Nom `feat/skill-<nom>`.

## 2. Nom va o'xshashlik

- Nom kichik lotin harflari va tire bilan bo'ladi. `synced` band. `skills/<nom>/` mavjud bo'lsa, to'xta.
- Mavjud skill'lar bilan solishtir: `git grep -h '^description:' -- 'skills/*/SKILL.md'`. Vazifasi o'xshash skill bo'lsa, uni nomi bilan ko'rsat va AskUserQuestion bilan so'ra:
  - "Mavjud skill'ni kengaytir";
  - "Baribir alohida skill".
- `umumiy/` fayllarini ko'rib chiq: qaysi qoidalar qayta ishlatiladi. Ikki va undan ortiq skill'ga kerak bo'ladigan yangi qoida bo'lsa, yangi umumiy fayl taklif qil.

## 3. Savollar

Argumentda yo'q narsalarni **bitta xabarda** so'ra:

1. Skill nima qiladi va nima qilmaydi.
2. Qachon chaqiriladi (`Qachon:` qatori uchun).
3. Argumentlar va variantlar.
4. Yon ta'siri: faqat o'qiydimi, kod yozadimi, commit qiladimi.
5. Tashqi xizmat yoki kutubxona kerakmi. Kerak bo'lsa, rasmiy manbalari.
6. `CLAUDE.md` dagi qaysi guruhga kiradi.

## 4. Reja

Rejani ko'rsat va tasdiq kut:
- fayllar ro'yxati;
- `allowed-tools` (andoza.md, 1-bo'lim);
- qaysi `umumiy/` fayllar ishlatiladi;
- `CLAUDE.md` va `10-ish-tizimi.md` dagi o'zgarishlar.

Tashqi xizmat bo'lsa, rasmiy sahifalar WebFetch bilan o'qiladi. O'qilmagan sahifa uchun skill matnida "ishlash paytida foydalanuvchidan so'raladi" deb yoziladi.

## 5. Yozish va tekshirish

1. `skills/<nom>/SKILL.md` va yordamchi fayllar [andoza.md](andoza.md) bo'yicha yoziladi.
2. Tekshiruv: `python3 ${CLAUDE_SKILL_DIR}/tekshir.py skills/<nom>`. Xato bo'lsa, tuzat. Ogohlantirishlarni (vaqtga bog'liq qator, havolasiz fayl) o'qib chiq: haqiqiy muammo bo'lsa tuzat, bo'lmasa sababini hisobotda ayt.
3. README 3.1 dagi qo'lda tekshiriladigan bandlar ham ko'rib chiqiladi: atamalar bir xilligi va vaqtga bog'liq ma'lumot yo'qligi.

## 6. Hujjatlar

- **`CLAUDE.md`:** skill guruhli ro'yxatning mos qatoriga qo'shiladi. Keyin `wc -l CLAUDE.md` ishga tushiriladi: natija 80 qatordan oshmasligi kerak.
- **`qollanma/10-ish-tizimi.md`, 4-bo'lim:**
  - jadvalga qator qo'shiladi: skill, qachon, misol, nima qilmaydi;
  - qisqa `4.N` bo'limi yoziladi;
  - yangi oqim bo'lsa, 0-bo'limdagi diagrammaga qator qo'shiladi.
- Yangi umumiy fayl qo'shilgan bo'lsa: README 1.1 dagi `umumiy/*.md` qatori va 10-ish-tizimi.md 4-bo'limdagi ro'yxat yangilanadi.
- Havolalar: `python3 ${CLAUDE_SKILL_DIR}/tekshir.py --havolalar`.

## 7. Ulash

1. Foydalanuvchiga ikki buyruqni ko'rsat, ularni o'z terminalida bajaradi: `bash ornatish.sh --dry-run` (yangi symlink ro'yxatda bo'lishi kerak), keyin `bash ornatish.sh`. Claude ularni ishga tushirmaydi: `pre-himoya` bloklaydi, chunki `ornatish.sh` `~/.claude/settings.json` ni o'zgartiradi.
2. `claude plugin validate "$(git rev-parse --show-toplevel)/skills"` (1-bo'limda tekshirilgan repo). Validator symlink'larni ochmaydi, shuning uchun haqiqiy papka beriladi.
3. Foydalanuvchiga ayt: sessiyada `/reload-skills` yozsin.

## 8. Commit

Commit'lar ruxsat bilan qilinadi (`ish-tartibi.md`, 2-bo'lim):
- `feat(<nom>): <qisqa tavsif>`: skill fayllari;
- `docs: <nom> skill'i ro'yxat va qo'llanmada`: `CLAUDE.md`, `qollanma/`, README.

## Misol

```text
/skill-yangi sertifikat SSL muddati tugashini tekshirish
/skill-yangi eslatma
```

## Hisobot

`ish-tartibi.md`, 4-bo'lim. Qo'shimcha:
- `tekshir.py` natijasi;
- o'qilmagan rasmiy manbalar;
- `/reload-skills` eslatmasi. Push va `main` ga merge'ni foydalanuvchi qiladi.
