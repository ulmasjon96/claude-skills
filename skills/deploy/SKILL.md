---
name: deploy
description: Hetzner yoki FirstByte VPS uchun deploy fayllarini tayyorlaydi. Fayllar - multi-stage Dockerfile, docker-compose.prod.yml, nginx config, .dockerignore va docs/DEPLOY.md. Bundan tashqari port to'qnashuvini tekshiradi va subdomen, DNS hamda certbot eslatmalarini beradi. Statik frontend uchun GitHub Pages varianti bor - Actions workflow, Vite base yo'li, SPA uchun 404.html va custom domen eslatmasi. Serverda o'zi hech narsa bajarmaydi, faqat fayllar va buyruqlarni tayyorlaydi. Qachon: loyihani serverga yoki GitHub Pages'ga birinchi marta chiqarish yoki deploy sozlamasini yangilash kerak bo'lganda.
argument-hint: "[hetzner | firstbyte | github-pages] [domen yoki subdomen]"
disable-model-invocation: true
allowed-tools: Read(~/.claude/umumiy/**) Bash(git status *) Bash(git diff *) Bash(git log *) Bash(git branch *) Bash(git switch *) Bash(git add *) Bash(git commit *) Bash(git rev-parse *) Bash(git ls-files *) WebFetch(domain:github.com)
---

# /deploy — server uchun fayllar va buyruqlar

Argumentlar: $ARGUMENTS

**Asosiy qoida: serverda hech narsa bajarilmaydi.** `ssh`, `scp`, `rsync` va serverga boshqa ulanishlar ishlatilmaydi. Skill faqat repo ichidagi fayllarni va siz serverda bajaradigan buyruqlar ro'yxatini tayyorlaydi.

Qoidalar:
- `~/.claude/umumiy/ish-tartibi.md`: branch, commit, hisobot;
- `~/.claude/umumiy/backup.md` va `/backup`: shifrlangan backup va tiklash sinovi;
- [server.md](server.md): server turlari, portlar, DNS va SSL;
- [github-pages.md](github-pages.md): GitHub Pages varianti.

## 1. Loyihani o'rganish

- O'qi: `CLAUDE.md` va shablonning "Deploy" bo'limi, `README`, `docs/PROJECT_MAP.md`, manifest fayllar, mavjud `Dockerfile`, `docker-compose*.yml` va `deploy/` papkasi.
- Servislarni aniqla:
  - backend (FastAPI yoki Django);
  - bot (polling yoki webhook);
  - frontend (Vite build);
  - PostgreSQL, Redis va fon vazifalari.
- Health endpoint bormi, tekshir. Yo'q bo'lsa, uni qo'shishni taklif qil (ruxsat bilan).
- Deploy fayllari allaqachon bo'lsa, ular ustidan yozilmaydi. Farqlarni ko'rsat va nima qilishni so'ra.

## 2. Server ma'lumoti

AskUserQuestion yoki bitta xabar bilan so'ra:
- server turi: Hetzner (alohida server), FirstByte (bir nechta loyiha uchun umumiy server) yoki GitHub Pages (faqat statik frontend);
- domen yoki subdomen;
- serverdagi loyiha papkasi, standart: `/opt/<loyiha>`.

**GitHub Pages bo'lsa,** 3–5-qadamlar o'rniga [github-pages.md](github-pages.md) bo'yicha ishla: Docker, nginx, port tekshiruvi va server papkasi kerak emas. Commit xabari: `chore(deploy): GitHub Pages workflow'i`. Hisobotda server buyruqlari va portlar o'rniga uning 8-bo'limidagi qadamlar va DNS yozuvlari beriladi.

**Umumiy server bo'lsa,** foydalanuvchi [server.md](server.md) ning 2-bo'limidagi buyruqlar natijasini joylaydi. Shu natija bo'yicha:
- band portlar va nginx `server_name` lari bilan to'qnashuv tekshiriladi;
- loyiha uchun bo'sh portlar tanlanadi.

## 3. Branch va fayllar

- Branch: `ish-tartibi.md`, 1-bo'lim. Nomi: `chore/deploy`.
- `andozalar/` dagi fayllardan loyihaga moslab yarat. Kerakmas servisni olib tashla, nomlar va portlarni qo'y:

| Loyihadagi fayl                    | Andoza                                                            |
| ---------------------------------- | ----------------------------------------------------------------- |
| `backend/Dockerfile` yoki `Dockerfile` | `andozalar/Dockerfile.python` (FastAPI, Django yoki bot)      |
| `frontend/Dockerfile`, `frontend/nginx-spa.conf` | `andozalar/Dockerfile.frontend`, `andozalar/nginx-spa.conf` |
| `docker-compose.prod.yml`          | `andozalar/docker-compose.prod.yml`                               |
| `deploy/nginx/<domen>.conf`        | `andozalar/nginx-host.conf`                                       |
| har build kontekstida: `backend/.dockerignore`, `bot/.dockerignore`, `frontend/.dockerignore` (kontekst `.` bo'lsa, ildizda) | `andozalar/dockerignore`. Ildizdagisi `./backend` kabi kontekstga ta'sir qilmaydi |

- **Portlar:** faqat `127.0.0.1:<port>` ga bog'lanadi. Baza porti tashqariga ochilmaydi.
- **Konteynerlar:** root bo'lmagan foydalanuvchi bilan ishlaydi.
- **`.env.example`:** yangi o'zgaruvchilar qo'shiladi, masalan `BACKEND_PORT`, `FRONTEND_PORT` va `IMAGE_TAG=` (`# deploy yozadi: joriy relizning commit hash'i`). Compose `IMAGE_TAG` siz ishlamaydi, uni yangilash va rollback `.env` ga yozadi (`deploy-formati.md`).

## 4. Lokal tekshiruv

Har bir buyruq ruxsat bilan bajariladi:
- `docker compose -f docker-compose.prod.yml config --quiet`: sintaksis va o'zgaruvchilar. `--quiet` siz buyruq `.env` qiymatlari qo'yilgan config'ni chiqaradi va maxfiy qiymatlar kontekstga tushadi;
- `docker compose -f docker-compose.prod.yml build`: image'lar build bo'ladimi.

Konteynerlarni lokalda ishga tushirish shart emas. Agar ishga tushirilsa, faqat ruxsat bilan va `.env` foydalanuvchida bo'lsa.

## 5. `docs/DEPLOY.md`

[deploy-formati.md](deploy-formati.md) bo'yicha yoziladi. Unda bo'ladi:
- birinchi deploy;
- yangilash;
- rollback;
- loglar;
- backup: `/backup` yozgan bo'lim; u bo'lmasa "Sozlanmagan" va `/backup` taklifi;
- DNS va SSL.

Server IP manzili va parollar yozilmaydi, ular o'rnida `<server IP>` turadi.

## 6. Commit

Faqat deploy fayllari stage qilinadi, ruxsat bilan. Xabar: `chore(deploy): Docker, compose va nginx fayllari`.

## Misol

```text
/deploy firstbyte api.dokon.uz
/deploy github-pages portfolio.example.uz
```

## Hisobot

`ish-tartibi.md`, 4-bo'lim. Qo'shimcha:
- serverda bajariladigan buyruqlar, raqamlangan ro'yxatda va `docs/DEPLOY.md` dagi tartibda;
- DNS uchun A yozuv eslatmasi;
- tanlangan portlar;
- serverdagi `.env` ga kerak bo'lgan o'zgaruvchilar nomlari.
