# GitHub Pages: statik frontend

Bu fayl `/deploy github-pages` uchun. Skill faqat repo ichidagi fayllarni tayyorlaydi. GitHub sozlamalari va DNS'ni foydalanuvchi o'zi qiladi (8-bo'lim).

## 1. Qachon mos

- **Mos:** Vite bilan build qilinadigan frontend (React SPA, portfolio, landing) va PHP'siz `sayt` (statik HTML).
- **Mos emas:** backend (FastAPI, Django), bot, PHP forma, baza va server tomonidagi har qanday maxfiy kalit. Ular uchun `hetzner` yoki `firstbyte` ishlatiladi.
- **`web-app` da** Pages'ga faqat frontend chiqadi, backend serverda qoladi:
  - `VITE_API_URL` backend'ning HTTPS manzili bo'ladi;
  - backend CORS ro'yxatiga Pages origin'i qo'shiladi: `https://<user>.github.io` (yo'lsiz) yoki custom domen.

**Cheklovlar** (foydalanuvchiga aytiladi):

- GitHub Free'da Pages faqat public repo'da ishlaydi. Private repo uchun GitHub Pro yoki Team kerak.
- Pages sayti repo private bo'lsa ham internetda ochiq. Kirishni cheklash faqat GitHub Enterprise Cloud'da bor.
- `VITE_` qiymatlari build paytida JS'ga yoziladi va hammaga ko'rinadi. Ularga maxfiy qiymat berilmaydi. Workflow ularni `secrets.` dan emas, repo Variables (`vars.`) dan oladi.

## 2. So'raladigan ma'lumot

Argumentda bo'lmaganlarini AskUserQuestion bilan so'ra:

| Sayt turi | Manzil | Vite `base` |
| --- | --- | --- |
| Project sayt | `https://<user>.github.io/<repo>/` | `/<repo>/` |
| User yoki organization sayti (repo nomi `<user>.github.io`) | `https://<user>.github.io/` | `/` |
| Custom domen | `https://<domen>/` | `/` |

- **Frontend papkasi:** `frontend/` (`web-app`) yoki ildiz, ya'ni `package.json` turgan joy.
- **PHP'siz `sayt`:** build yo'q. Workflow'dan `setup-node`, `npm ci`, build va `404.html` qadamlari olib tashlanadi, `working-directory` qatorlari ham olib tashlanadi, artifact `path: public` bo'ladi.

## 3. Vite `base` va marshrutlar

- `base` workflow'da beriladi: `npm run build -- --base=<base>`. `vite.config.ts` ga tegilmaydi, shuning uchun `npm run dev` lokalda `/` da ishlayveradi.
- `package.json` dagi `build` skriptining oxirgi buyrug'i `vite build` bo'lishi kerak (Vite react-ts andozasida `tsc -b && vite build`), `--base` shunga qo'shiladi. Boshqacha bo'lsa, workflow'da `npx vite build --base=<base>` yoziladi.
- **Router:** `<BrowserRouter basename={import.meta.env.BASE_URL}>`. `basename` bo'lmasa, project saytda hech bir marshrut ochilmaydi.
- **`public/` dagi fayllar** kodda `` `${import.meta.env.BASE_URL}logo.svg` `` orqali chaqiriladi, `/logo.svg` emas. `index.html` dagi yo'llarni Vite o'zi to'g'rilaydi.
- **API:** `fetch('/api/...')` kabi nisbiy yo'llar Pages'da ishlamaydi. Manzil `VITE_API_URL` dan olinadi.

## 4. SPA uchun `404.html`

- Pages mavjud bo'lmagan yo'lga sayt ildizidagi `404.html` ni qaytaradi. SPA'da ichki sahifani (`/<repo>/kurslar`) yangilaganda yoki havola orqali ochganda shu fayl beriladi.
- Workflow build'dan keyin `cp dist/index.html dist/404.html` qiladi: ilova yuklanadi va router kerakli sahifani ochadi.
- **Cheklov:** bunday sahifalar HTTP 404 status bilan keladi, qidiruv tizimlari ularni indekslamasligi mumkin. SEO muhim bo'lsa, rejada prerender yoki har sahifa uchun statik HTML taklif qilinadi.
- Router'siz, bitta sahifali saytda bu qadam shart emas.

## 5. Custom domen (CNAME) eslatmasi

- **`CNAME` fayli kerak emas.** Actions workflow bilan deploy qilinganda u yaratilmaydi, bor bo'lsa ham e'tiborga olinmaydi. Domen GitHub'da kiritiladi: Settings → Pages → Custom domain. Buni DNS yozuvidan **oldin** qilish kerak.
- **DNS** (domen panelida, foydalanuvchi o'zi):

  | Domen | Yozuv |
  | --- | --- |
  | Subdomen (`www`, `portfolio`) | `CNAME` → `<user>.github.io` (repo nomisiz) |
  | Apex (`example.uz`) | `A` → `185.199.108.153`, `185.199.109.153`, `185.199.110.153`, `185.199.111.153`. Ixtiyoriy `AAAA` → `2606:50c0:8000::153`, `2606:50c0:8001::153`, `2606:50c0:8002::153`, `2606:50c0:8003::153` |

- Wildcard yozuv (`*.example.uz`) ishlatilmaydi.
- **Domenni verify qilish:** profil (yoki organization) sozlamalari → Pages → domen qo'shish, TXT yozuv bilan. Shunda repo o'chirilsa yoki Pages o'chirilsa ham, boshqa GitHub foydalanuvchisi domenni egallab ololmaydi.
- **Tekshiruv:** `dig +short <domen>`. Keyin Settings → Pages → **Enforce HTTPS**. Bu tugma chiqishi uchun 24 soatgacha kutish mumkin.
- Custom domenda `base` `/` bo'ladi: workflow'dagi `--base` ni ham yangilash kerak.

## 6. Fayllar

| Loyihadagi fayl | Andoza |
| --- | --- |
| `.github/workflows/pages.yml` | `andozalar/pages.yml` |

- **O'rinbosarlar:** `<PAPKA>` (`frontend` yoki `.`), `<BASE>` (2-bo'lim), action versiyalari `<CHECKOUT_V>`, `<SETUP_NODE_V>`, `<CONFIGURE_PAGES_V>`, `<UPLOAD_ARTIFACT_V>`, `<DEPLOY_PAGES_V>`.
- **Versiyalar xotiradan yozilmaydi** (`~/.claude/skills/ci/qoidalar.md`, 3-bo'lim): har action'ning README'si (`https://github.com/actions/<nom>`) WebFetch bilan o'qiladi va undagi major teg (`@vN`) qo'yiladi. O'qib bo'lmasa, o'rinbosar qoldiriladi va hisobotda aytiladi. `VITE_*` qatorlari loyihada ishlatilganlariga moslanadi, har biri `${{ vars.<NOM> }}` bilan.
- **`package-lock.json` bo'lmasa,** `npm ci` ishlamaydi. Lokal `npm install` va lock faylni commit qilish taklif qilinadi.
- **Loyihada boshqa Pages workflow'i bo'lsa,** ustidan yozilmaydi: farqlar ko'rsatiladi va nima qilish so'raladi.
- Branch: `chore/deploy`. Docker, compose, nginx fayllari va port tekshiruvi kerak emas.

## 7. Lokal tekshiruv

Ruxsat bilan:

```bash
npm run build -- --base=/<repo>/
cp dist/index.html dist/404.html
npx vite preview --base=/<repo>/     # http://localhost:4173/<repo>/
```

- Sahifalar `/<repo>/` ostida ochiladi, DevTools'da assets uchun 404 yo'q.
- `dist/404.html` bor. `dist/` commit qilinmaydi (`.gitignore` da).

## 8. Foydalanuvchi GitHub'da qiladi

1. Repo public, yoki tarif Pro/Team (1-bo'lim).
2. Settings → Pages → Build and deployment → Source: **GitHub Actions**.
3. `VITE_*` qiymatlari: Settings → Secrets and variables → Actions → **Variables**.
4. Custom domen bo'lsa: 5-bo'lim.
5. Branch `main` ga merge qilingach, workflow o'zi ishga tushadi. Natija Actions tabida va Settings → Pages dagi manzilda ko'rinadi.

## 9. `docs/DEPLOY.md`: Pages varianti

Pages'da [deploy-formati.md](deploy-formati.md) o'rniga shu andoza ishlatiladi:

````markdown
# Deploy

## Hosting

- GitHub Pages, workflow: `.github/workflows/pages.yml`
- Manzil: `<https://...>`
- Vite `base`: `<base>`
- Build o'zgaruvchilari (repo Variables): <nomlar ro'yxati yoki "yo'q">

## Birinchi deploy

1. Settings → Pages → Source: GitHub Actions.
2. Settings → Secrets and variables → Actions → Variables: <nomlar>.
3. `main` ga push. Actions tabida "Pages" workflow'i yashil bo'lishi kerak.
4. Custom domen: Settings → Pages → Custom domain → `<domen>`, DNS: <yozuvlar>, keyin "Enforce HTTPS".
5. Tekshiruv: sayt ochiladi, ichki sahifani yangilaganda ham ochiladi, DevTools'da 404 yo'q.

## Yangilash

`main` ga push. Workflow o'zi build va deploy qiladi.

## Rollback

- `git revert <commit>` va push; yoki
- Actions → oldingi muvaffaqiyatli "Pages" run → Re-run all jobs (o'sha commit'dan qayta build).

## Muammolar

| Belgisi | Sababi va yechimi |
| --- | --- |
| Sahifa oq, assets 404 | `base` noto'g'ri: project saytda `/<repo>/`, domenda `/` |
| Ichki sahifani yangilaganda 404 | `dist/404.html` yo'q yoki router'da `basename` yo'q |
| Workflow: Pages yoqilmagan | Settings → Pages → Source: GitHub Actions |
| Domen ochilmaydi yoki SSL xatosi | DNS hali tarqalmagan, domen Settings'da kiritilmagan yoki "Enforce HTTPS" hali tayyor emas |
| API so'rovlarida CORS xatosi | Backend CORS ro'yxatida Pages origin'i yo'q |
````
