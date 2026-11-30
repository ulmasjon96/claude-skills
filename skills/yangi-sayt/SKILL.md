---
name: yangi-sayt
description: Yangi sayt yoki web ilovani noldan quradi. Landing uchun HTML/CSS/JS ishlatiladi. Web ilova uchun frontend React+TS+Vite+Tailwind, backend FastAPI yoki Django. Django'ning uchta varianti bor - React bilan (DRF), server-rendered templates yoki faqat DRF API. Avval backend'ni so'rab mos shablonni tanlaydi, talablarni bitta xabarda oladi, keyin mobile-first, loading/error holatlari, uz/ru/en i18n va SEO bilan quradi. Qachon: /yangi-loyiha sayt yoki web-app bilan skelet yaratilgandan keyin.
argument-hint: "[landing | fastapi | django | django-sayt | django-api] [qisqa tavsif, ixtiyoriy]"
disable-model-invocation: true
allowed-tools: Read(~/.claude/umumiy/**) Read(~/.claude/shablonlar/**) Bash(git status *) Bash(git diff *) Bash(git log *) Bash(git branch *) Bash(git switch *) Bash(git add *) Bash(git commit *) Bash(git rev-parse *)
---

# /yangi-sayt — yangi sayt yoki web ilova

Argumentlar: $ARGUMENTS

Qoidalar `~/.claude/umumiy/` da:
- `ish-tartibi.md`: branch, commit, vositalar, hisobot;
- `frontend.md` va `i18n.md`: mobile-first, holatlar, SEO, a11y, uz/ru/en;
- `project-map.md`: loyiha xaritasi;
- `xavfsizlik.md`: **Talab** qismlari, qurishda majburiy.

Stek va xavfsizlik loyiha shablonida turadi.

## 1. Tur va backend

Argumentda bo'lmasa, AskUserQuestion bilan **avval backend'ni** so'ra: Landing | FastAPI + React | Django. Django tanlansa, **ikkinchi savol** ber: Django + React (DRF) | Django templates | Faqat DRF API.

| Javob                   | Argument      | Shablon             | Skelet buyrug'i               |
| ----------------------- | ------------- | ------------------- | ----------------------------- |
| Landing yoki oddiy sayt | `landing`     | `sayt.md`           | `/yangi-loyiha sayt <nom>`    |
| FastAPI + React         | `fastapi`     | `web-app.md`        | `/yangi-loyiha web-app <nom>` |
| Django + React (DRF)    | `django`      | `web-app-django.md` | `/yangi-loyiha web-app <nom>` |
| Django templates        | `django-sayt` | `django-sayt.md`    | `/yangi-loyiha web-app <nom>` |
| Faqat DRF API           | `django-api`  | `django-api.md`     | `/yangi-loyiha web-app <nom>` |

## 2. Skelet tekshiruvi

- **Skelet bor** degani: `CLAUDE.md` da (monorepo'da qism papkasidagi `CLAUDE.md` da) mos shablon importi va `docs/HOLAT.md` bor. Django variantlari uchun dastlab `web-app.md` importi ham to'g'ri hisoblanadi.
- **Skelet yo'q bo'lsa,** to'xta va shu qadamlarni ko'rsat:

  ```text
  1. /yangi-loyiha <tur> <nom>   (jadvaldagi buyruq)
  2. Claude Code'ni qayta oching va shablon importini tasdiqlang
  3. /yangi-sayt ni qayta yozing
  ```

- **Django varianti tanlangan va import hali `web-app.md` bo'lsa,** [django.md](django.md) bo'yicha loyihani shu variantga o'tkaz: ruxsat bilan, `chore/django-<variant>` branch'ida, alohida commit'da. Keyin Claude Code'ni qayta ochishni so'ra va to'xta.
- **Kod allaqachon bo'lsa,** `/mavjud-sayt` ni taklif qil va to'xta.

## 3. Talablar: bitta xabarda

- [talablar.md](talablar.md) dagi andozani ko'rsat va uni **bitta xabarda** to'ldirib berishni so'ra.
- Noaniq bandlarni bitta AskUserQuestion bilan aniqlashtir (ko'pi bilan 4 ta savol). Taxmin qilma.

## 4. Reja

- Plan mode'da reja tuz. Rejada bo'ladi:
  - sahifalar va funksiyalar, qurilish tartibida;
  - endpoint'lar va ma'lumot modellari;
  - matn kalitlari va SEO rejasi;
  - kutubxonalar: nomi, nega kerakligi va muqobili. Ular faqat tasdiqdan keyin o'rnatiladi;
  - multi-tenant bo'lsa (talablar, 13-band): tenant modeli, egasi zanjiri, RLS va A/B testlari (`multi-tenant.md`);
  - test rejasi.

## 5. Asos

- Branch: `ish-tartibi.md`, 1-bo'lim. Nomi: `feat/sayt-asos`.
- [qurish.md](qurish.md):
  - landing: 1-bo'lim;
  - React frontend (`fastapi`, `django`): 2-bo'lim (Vite, Tailwind, i18n, API klient, error boundary);
  - backend: 3-bo'lim (`fastapi`), 4-bo'lim (`django`, `django-api`) yoki 4.1-bo'lim (`django-sayt`).
- Keyin build, lint va testlar, so'ng commit (ruxsat bilan).

## 6. Funksiyalar: birma-bir

Har bir funksiya [qurish.md](qurish.md) ning 5-bo'limidagi tartibda quriladi (`django-sayt` va `django-api` uchun o'sha bo'limdagi variant):

1. backend endpoint va uning testi. Multi-tenant'da egasi tekshiruvi va A/B testi ham (`multi-tenant.md`, 3 va 8-bo'limlar);
2. frontend'da API klient va tiplar;
3. sahifa yoki komponent: loading/error/empty holatlari, i18n, 360px'dan boshlab;
4. vitest, so'ng build;
5. commit ruxsat bilan.

## 7. Yakunlash

- **Tekshiruv:** React bo'lsa `npm run build`, `tsc --noEmit`, eslint, vitest; backend'da pytest va Django'da `manage.py check`; sahifalar bo'lsa `~/.claude/umumiy/frontend.md` ning 7-bo'limi.
- **`docs/PROJECT_MAP.md`:** endpoint'lar va javob maydonlari "O'zgarmas kontrakt" bo'limiga yoziladi.
- **`docs/`:** `HOLAT.md` va `ARXITEKTURA.md` joyida yangilanadi, `QARORLAR.md` va `CHANGELOG.md` ga yangi yozuv qo'shiladi.
- **Server:** kerak bo'lsa, `/deploy` ni taklif qil.

## Misol

```text
/yangi-sayt django-sayt mehmonxona bron sayti
/yangi-sayt landing stomatologiya klinikasi uchun
```

## Hisobot

`ish-tartibi.md`, 4-bo'lim. Qo'shimcha:
- qurilgan sahifalar va funksiyalar;
- 360px va 1440px'da qo'lda sinash qadamlari (`django-api` da `curl` bilan);
- `.env` ga qo'shilishi kerak bo'lgan o'zgaruvchilar nomlari.
