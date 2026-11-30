---
name: kesh
description: Redis bilan keshlash (TTL, jitter, invalidatsiya, stampede qulfi), rate limit va server tomonidagi sessiyalarni qo'shadi. Faqat /tezlik o'lchovi sekin joyni dalil bilan ko'rsatgandan keyin ishlaydi. O'lchov bo'lmasa to'xtaydi va /tezlik ni taklif qiladi. Tuzatgach qayta o'lchaydi va OLDIN/KEYIN jadvalini beradi, yaxshilanmagan o'zgarish bekor qilinadi. Qachon: o'lchov keshni ko'rsatganda, login yoki OTP'ga rate limit kerak bo'lganda yoki sessiyalarni Redis'ga ko'chirishda.
argument-hint: "[kesh | rate-limit | sessiya] [nima: endpoint, sahifa yoki funksiya]"
disable-model-invocation: true
allowed-tools: Read(~/.claude/umumiy/**) Read(~/.claude/skills/tezlik/**) Bash(git status *) Bash(git diff *) Bash(git log *) Bash(git branch *) Bash(git switch *) Bash(git add *) Bash(git commit *) Bash(git rev-parse *) Bash(git grep *) Bash(git restore *) WebFetch(domain:redis.io) WebFetch(domain:redis.readthedocs.io) WebFetch(domain:docs.djangoproject.com) WebFetch(domain:fastapi.tiangolo.com) WebFetch(domain:github.com)
---

# /kesh — Redis: kesh, rate limit, sessiyalar

Argumentlar: $ARGUMENTS

Qoidalar `~/.claude/umumiy/` da:
- `ish-tartibi.md`: branch, commit, vositalar, hisobot;
- `redis.md`: ulanish, kalitlar, TTL, atomik naqshlar, Redis ishlamasa;
- `xavfsizlik.md`, X-08: rate limit;
- `testlar.md`: testlar.

Naqshlar: [naqshlar.md](naqshlar.md). O'lchov usullari: `~/.claude/skills/tezlik/olchov.md`, sekinlik sabablari: `~/.claude/skills/tezlik/naqshlar.md`.

## 1. Boshlash sharti: o'lchov

- **`kesh` rejimi:** OLDIN o'lchovi kerak. Bu `/tezlik` natijasi (`tezlik/olchov.md`, 7-bo'lim jadvali) yoki shu sessiyada xuddi shu usulda qilingan o'lchov.
  - O'lchov bo'lmasa, **to'xta** va `/tezlik <qism>` ni taklif qil.
  - O'lchov N+1 yoki indeks muammosini ko'rsatsa, avval uni tuzatish taklif qilinadi (`tezlik/naqshlar.md`, 1–2-bo'limlar). Kesh — oxirgi chora.
- **`rate-limit` va `sessiya` rejimlari** o'lchovsiz boshlanadi: ular xavfsizlik va ishonchlilik uchun.

## 2. Loyiha

- O'qiladi: `CLAUDE.md`, shablon, `docs/PROJECT_MAP.md`, compose fayllari.
- Aniqlanadi:
  - Redis bormi;
  - client qanday ulanadi;
  - Django kesh sozlamasi;
  - mavjud rate limit vositasi;
  - sessiya usuli.
- Redis yo'q bo'lsa, `redis.md` 1-bo'lim bo'yicha ruxsat so'raladi. Muqobillari ham aytiladi.
- Kerakli rasmiy sahifalar WebFetch bilan o'qiladi ([naqshlar.md](naqshlar.md) boshidagi ro'yxat).

## 3. Reja

Plan mode'da reja tuziladi. Har kesh uchun quyidagilar yoziladi:
- kalit;
- TTL;
- invalidatsiya joylari;
- eskirish chegarasi.

Rate limit uchun: endpoint'lar, chegaralar, kalit (user yoki IP). Sessiya uchun: backend va cookie sozlamalari. Bundan tashqari testlar ro'yxati beriladi.

Tasdiqdan keyin branch: `feat/kesh-<qism>` yoki `feat/rate-limit`.

## 4. Qurish

1. Redis ulanishi va yordamchi modul (`redis.md`, 2-bo'lim). Mavjud bo'lsa, o'shanisi ishlatiladi.
2. Rejimga qarab:
   - **kesh:** cache-aside, invalidatsiya, kerak bo'lsa stampede qulfi ([naqshlar.md](naqshlar.md), 2–4-bo'limlar);
   - **rate-limit:** 5-bo'lim;
   - **sessiya:** 6-bo'lim.
3. Redis ishlamaganda xulq: kesh fail-open, limitlar fail-closed (`redis.md`, 6-bo'lim).
4. Testlar ([naqshlar.md](naqshlar.md), 7-bo'lim). Har qadamdan keyin lint va testlar ishga tushiriladi.

## 5. KEYIN o'lchovi

- OLDIN bilan bir xil usul va bir xil ma'lumot bilan o'lchanadi.
- Yaxshilanish bo'lmasa, o'zgarish ruxsat bilan bekor qilinadi va sababi aytiladi. Tartib `/tezlik` dagidek (`~/.claude/skills/tezlik/SKILL.md`, KEYIN o'lchovi):
  - faqat shu o'zgarishdagi fayllar nomi bilan: `git restore --worktree <fayllar>`. `git restore .` yoki papka (`git restore app/`) ishlatilmaydi: `allowed-tools` ularni so'rovsiz bajaradi va aloqasiz o'zgarishlar ham yo'qoladi;
  - shu o'zgarishda yaratilgan yangi fayllar (kesh moduli, test) `git restore` bilan o'chmaydi: ro'yxati va `rm <fayl>` buyrug'i foydalanuvchiga beriladi.
- OLDIN va KEYIN jadvali:

| Qism | Ko'rsatkich | OLDIN | KEYIN |
| --- | --- | --- | --- |
| `GET /api/v1/katalog` | javob vaqti (p50) | 420 ms | 35 ms |

## 6. Yakunlash

- **`.env.example`:** `REDIS_URL` va limit sozlamalari nomlari.
- **`docs/ARXITEKTURA.md`:** kesh jadvali (kalit, TTL, invalidatsiya).
- **`docs/CHANGELOG.md`:** yangi yozuv.
- Commit ruxsat bilan: `perf(kesh): <qism>` yoki `feat(rate-limit): <endpoint'lar>`.

## Misol

```text
/kesh kesh GET /api/v1/katalog
/kesh rate-limit login va OTP
/kesh sessiya django cached_db
```

## Hisobot

`ish-tartibi.md`, 4-bo'lim. Qo'shimcha:
- OLDIN/KEYIN jadvali;
- kesh jadvali;
- Redis ishlamay qolsa nima bo'lishi;
- production uchun Redis sozlamalari (`redis.md`, 8-bo'lim).
