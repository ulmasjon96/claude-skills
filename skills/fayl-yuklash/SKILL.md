---
name: fayl-yuklash
description: Fayl yuklashni xavfsiz qo'shadi - hajm (nginx va ilovada), tur (magic baytlar bo'yicha allowlist, SVG taqiqlanadi), xavfsiz uuid nom, rasmni EXIF va GPS'siz qayta kodlash va kichraytirish, diskda yoki S3-mos bucket'da saqlash, shaxsiy fayllarni nginx X-Accel-Redirect yoki presigned URL orqali berish, eski va yetim fayllarni /cron bilan tozalash. Qachon: forma, profil, mahsulot yoki botdan fayl va rasm qabul qilish kerak bo'lganda.
argument-hint: "[disk | s3] [rasm | hujjat] [izoh]"
disable-model-invocation: true
allowed-tools: Read(~/.claude/umumiy/**) Read(~/.claude/skills/deploy/**) Read(~/.claude/skills/cron/**) Bash(git status *) Bash(git diff *) Bash(git log *) Bash(git branch *) Bash(git switch *) Bash(git add *) Bash(git commit *) Bash(git rev-parse *) Bash(git grep *) WebFetch(domain:nginx.org) WebFetch(domain:pillow.readthedocs.io) WebFetch(domain:docs.djangoproject.com) WebFetch(domain:fastapi.tiangolo.com) WebFetch(domain:docs.aws.amazon.com) WebFetch(domain:github.com) WebFetch(domain:core.telegram.org)
---

# /fayl-yuklash — xavfsiz fayl va rasm yuklash

Argumentlar: $ARGUMENTS

Qoidalar `~/.claude/umumiy/` da:
- `ish-tartibi.md`: branch, commit, hisobot;
- `xavfsizlik.md` (X-06, X-15): huquq va yuklash talablari;
- `integratsiya.md`: S3 kalitlari va chiquvchi so'rovlar;
- `testlar.md`: testlar;
- `prod.md`: serverdagi o'zgarishlar.

Tekshiruvlar: [tekshiruv.md](tekshiruv.md). Saqlash, nginx va tozalash: [saqlash.md](saqlash.md).

## 1. Loyiha va talab

- O'qiladi: `CLAUDE.md`, shablon, `docs/PROJECT_MAP.md`, `docs/TZ.md`, `docs/DEPLOY.md`, compose va nginx fayllari.
- Aniqlanadi:
  - qaysi fayllar qabul qilinadi (turlari va maksimal hajmi);
  - kim yuklaydi va kim ko'radi;
  - fayl ommaviymi yoki shaxsiy;
  - kutilayotgan hajm;
  - mavjud saqlash usuli.
- Saqlash joyi argumentda bo'lmasa, AskUserQuestion bilan so'raladi: disk yoki S3. Kichik loyihaga disk tavsiya qilinadi. MinIO holati [saqlash.md](saqlash.md), 2-bo'limda.

## 2. Rasmiy hujjat

- WebFetch bilan o'qiladi:
  - nginx (`client_max_body_size`, `internal`);
  - Pillow (`MAX_IMAGE_PIXELS`, `exif_transpose`, saqlash parametrlari);
  - framework'ning fayl qabul qilish usuli;
  - S3 tanlansa, boto3 presigned URL va provayder hujjati;
  - bot bo'lsa, Telegram fayl chegaralari.
- O'qilmagan sahifa uchun: `integratsiya.md`, 1-bo'lim.

## 3. Reja

Plan mode'da reja tuziladi. Rejada bo'ladi:
- allowlist turlar va hajmlar jadvali;
- fayl modeli (egasi, yo'l, tur, hajm, SHA-256) va migratsiya;
- endpoint'lar;
- nginx o'zgarishi;
- tozalash vazifasi;
- yangi kutubxonalar (Pillow, boto3) va ularning muqobillari;
- testlar ro'yxati.

Tasdiqdan keyin branch: `feat/fayl-yuklash`.

## 4. Qurish

1. Fayl modeli va migratsiya.
2. Hajm cheklovi va bo'laklab o'qish ([tekshiruv.md](tekshiruv.md), 1-bo'lim).
3. Turni aniqlash va allowlist (2-bo'lim).
4. Rasmni qayta ishlash, CPU'ni bloklamasdan (3-bo'lim).
5. Nom va yo'l (4-bo'lim), saqlash qatlami: disk yoki S3 ([saqlash.md](saqlash.md), 1–2-bo'limlar).
6. Berish: ommaviy URL, `X-Accel-Redirect` yoki presigned URL, huquq tekshiruvi bilan ([saqlash.md](saqlash.md), 3-bo'lim; [tekshiruv.md](tekshiruv.md), 5-bo'lim).
7. Tozalash: `/cron` orqali, avval `--dry-run` ([saqlash.md](saqlash.md), 4-bo'lim).
8. Frontend (bo'lsa):
   - yuklash progressi;
   - hajm va tur xatolari foydalanuvchi tilida;
   - xatolarni server tomoni ham qaytaradi, faqat brauzerdagi tekshiruvga ishonilmaydi.
9. Testlar: [tekshiruv.md](tekshiruv.md), 6-bo'lim va [saqlash.md](saqlash.md), 5-bo'lim. Har qadamdan keyin lint va testlar ishga tushiriladi.

## 5. Yakunlash

- **`.env.example`:** S3 nomlari, hajm limiti.
- **nginx va compose:** o'zgarishlar `/deploy` uchun tayyorlanadi. Serverda ularni foydalanuvchi o'zi qo'llaydi.
- **`docs/PROJECT_MAP.md`:** endpoint'lar va media yo'llari.
- **`docs/DEPLOY.md`:** media volume va uning backup'i.
- **`docs/CHANGELOG.md`:** yangi yozuv.
- Commit ruxsat bilan: `feat(fayl): xavfsiz fayl yuklash`. Keyin `/xavfsizlik` taklif qilinadi.

## Misol

```text
/fayl-yuklash disk rasm mahsulot rasmlari
/fayl-yuklash s3 hujjat foydalanuvchi pasport nusxasi (shaxsiy)
```

## Hisobot

`ish-tartibi.md`, 4-bo'lim. Qo'shimcha:
- allowlist va limitlar;
- serverda qo'llanadigan nginx va volume o'zgarishlari;
- tozalash jadvali va `--dry-run` natijasi;
- yangi bog'liqliklar.
