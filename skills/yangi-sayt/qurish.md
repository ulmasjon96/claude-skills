# Sayt qurish tartibi

Stek va qoidalar loyiha shablonida (`sayt.md`, `web-app.md`, `web-app-django.md`, `django-sayt.md` yoki `django-api.md`). Sifat mezoni `~/.claude/umumiy/frontend.md` da, i18n qoidalari `~/.claude/umumiy/i18n.md` da.

## 1. Landing (`sayt` turi)

- **Stek:** HTML, CSS va vanilla JS, shablondagi `public/` tuzilmasi bilan. React ishlatilmaydi. Tailwind faqat ruxsat bilan, Tailwind CLI orqali, bundler'siz.
- **Tillar:** har bir til alohida statik sahifa, SEO uchun:
  - fayllar: `public/index.html` (uz), `public/ru/index.html`, `public/en/index.html`;
  - har bir sahifada `<html lang>` va `<link rel="alternate" hreflang="...">`.
- **Forma:** shablondagi qoidalar bilan, PHP endpoint (`public/api/send.php`) orqali, xat yoki Telegram'ga yuboriladi.
- **Tekshiruv:** prettier, eslint, `php -l` va `~/.claude/umumiy/frontend.md` ning 7-bo'limi.

## 2. Web ilova: frontend

Faqat React variantlarida: `fastapi` va `django`. `django-sayt` va `django-api` da bu bo'lim bajarilmaydi.

**Vite.** `/yangi-loyiha` `frontend/` papkasida faqat `eslint.config.mjs` ni qoldiradi. Vite ilovasi vaqtinchalik papkada yaratilib, keyin ko'chiriladi:

```bash
npm create vite@latest vite-tmp -- --template react-ts
cp -rn vite-tmp/. frontend/ && rm -r vite-tmp
```

- Buyruq interaktiv savol bersa, foydalanuvchidan uni prompt'da `!` bilan o'zi bajarishini so'ra.
- `frontend/package.json` dagi `name` maydonini `vite-tmp` dan loyiha nomiga o'zgartir.
- Ikkita ESLint config qolsa, Vite'ning `eslint.config.js` fayli qoldiriladi, chunki unda React hooks qoidalari bor. `eslint.config.mjs` o'chiriladi va bu hisobotda aytiladi.

**Kutubxonalar** (rejada tasdiqlangandan keyin):

| Vazifa  | Kutubxona                                     | Izoh                                                                                     |
| ------- | --------------------------------------------- | ---------------------------------------------------------------------------------------- |
| Uslub   | `tailwindcss` va uning Vite plagini           | Rasmiy hujjatdagi joriy o'rnatish usuli bilan                                            |
| i18n    | `i18next`, `react-i18next`                    | `src/locales/{uz,ru,en}.json`, `src/i18n.ts`. Standart til `uz`, tanlov saqlanadi, `<html lang>` yangilanadi |
| Marshrut | `react-router`                               | Faqat bir nechta sahifa bo'lsa                                                           |
| Ma'lumot | `@tanstack/react-query` yoki o'z hook'i      | Loading, error va empty holatlari bir joyda                                              |

**Fayllar:**

| Fayl yoki papka                  | Nima turadi                                                                                       |
| -------------------------------- | ------------------------------------------------------------------------------------------------- |
| `src/api/client.ts`              | `fetch` o'rami: bazaviy URL `import.meta.env.VITE_API_URL` dan, xatolar bir xil shaklga keltiriladi, auth header |
| `src/api/<resurs>.ts`            | Har bir resurs uchun funksiyalar va tiplar. Tiplar backend sxemalariga mos                         |
| `src/components/ErrorBoundary.tsx` | Ildiz va sahifa darajasidagi error boundary                                                     |
| `public/robots.txt`, `public/sitemap.xml`, favicon | SEO fayllari (`~/.claude/umumiy/frontend.md`, 4-bo'lim)                         |

**SPA'da SEO:**
- `index.html` da standart `title`, `description` va OG teglari bo'ladi.
- Har bir sahifa o'z `document.title` ini qo'yadi.
- SEO muhim bo'lsa, prerender variantini rejada taklif qil.

## 3. Backend: FastAPI (`web-app.md`)

Har bir resurs quyidagi tartibda quriladi:

1. `models/` dagi model;
2. Alembic migratsiyasi: qo'lda ko'rib chiqiladi, keyin lokal bazada `upgrade`, `downgrade -1`, `upgrade`;
3. `schemas/` dagi kirish va chiqish sxemalari;
4. `services/` dagi mantiq. Obyekt egasi bo'yicha filtr bilan olinadi: `id` va joriy foydalanuvchi (yoki tenant) birga, foydalanuvchi ID'si token'dan. Topilmasa 404 (`~/.claude/umumiy/xavfsizlik.md`, X-06);
5. `api/v1/` dagi router, `response_model`, auth `Depends` va pagination bilan;
6. testlar (`httpx.AsyncClient`, alohida test bazasi), boshqa foydalanuvchining obyektini o'qish, o'zgartirish va o'chirish uchun 404 testi bilan.

## 4. Backend: Django + DRF (`web-app-django.md`, `django-api.md`)

Har bir resurs quyidagi tartibda quriladi:

1. `apps/<app>/` ichida model;
2. `uv run python manage.py makemigrations <app>`, fayl qo'lda ko'rib chiqiladi, keyin `migrate` bajariladi;
3. serializer;
4. `services.py` dagi mantiq;
5. ViewSet yoki APIView, `permission_classes` va pagination bilan. `get_queryset()` egasi bo'yicha filtrlaydi (`X.objects.filter(owner=self.request.user)`), `X.objects.all()` va faqat `IsAuthenticated` yetmaydi (X-06). Boshqa foydalanuvchining obyekti 404 qaytaradi;
6. `urls.py` (`/api/v1/`);
7. testlar (pytest-django, `APIClient`), boshqa foydalanuvchining obyekti uchun 404 testi bilan;
8. faqat `django-api` da: endpoint kontrakti `docs/PROJECT_MAP.md` ga yoziladi, OpenAPI sxema (drf-spectacular bo'lsa) `spectacular --validate` bilan tekshiriladi.

### 4.1. Django templates (`django-sayt.md`)

Frontend alohida emas: sahifalar Django templates'da, statik fayllar `static/css` va `static/js` da (ES modules). Tailwind va htmx faqat ruxsat bilan.

Har bir resurs quyidagi tartibda quriladi:

1. `apps/<app>/` ichida model;
2. `uv run python manage.py makemigrations <app>`, fayl qo'lda ko'rib chiqiladi, keyin `migrate` bajariladi;
3. `forms.py` dagi `Form` yoki `ModelForm`: server tomonidagi tekshiruv shu yerda;
4. `services.py` dagi mantiq;
5. view: kirish nazorati (`LoginRequiredMixin` yoki `login_required`), egasi bo'yicha filtr (`get_object_or_404(X, pk=pk, owner=request.user)`, topilmasa 404, X-06), pagination, POST'dan keyin redirect va `messages`;
6. template `apps/<app>/templates/<app>/` da:
   - `base.html` dan meros, POST formada `{% csrf_token %}`;
   - matnlar `{% translate %}` orqali;
   - bo'sh ro'yxat va forma xatolari holati, 360px'dan boshlab;
   - `{% block title %}` va `meta description`;
7. `urls.py` (`i18n_patterns` ichida) va kerak bo'lsa sitemap;
8. testlar (pytest-django, Django `Client`), boshqa foydalanuvchining obyektini ko'rish, tahrirlash va o'chirish sahifalari uchun 404 testi bilan.

## 5. Bitta funksiya tartibi

1. Backend endpoint va testi. Testlar o'tishi kerak.
2. Frontend'da `src/api/` dagi funksiya va tiplar. `~/.claude/umumiy/fayllararo.md` ning 2-bo'limi bo'yicha endpoint'ga mosligi tekshiriladi.
3. Sahifa yoki komponent:
   - avval 360px uchun, keyin `md:` va `lg:`;
   - loading, error va empty holatlari;
   - barcha matnlar uz/ru/en kalitlari orqali.
4. Vitest, keyin `npm run build` va `tsc --noEmit`.
5. Commit ruxsat bilan: `feat(<qamrov>): <funksiya>`.

**Django variantlarida:**

- **`django-sayt`:** 2–4-qadamlar o'rniga 4.1-bo'limdagi form, view va template quriladi. Tekshiruv: pytest, keyin sahifa 360px va 1440px'da qo'lda ko'riladi.
- **`django-api`:** 2–4-qadamlar yo'q. Ularning o'rniga endpoint kontrakti `docs/PROJECT_MAP.md` ga yoziladi va sxema tekshiriladi (4-bo'lim, 8-qadam).
