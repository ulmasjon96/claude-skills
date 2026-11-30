# Multi-tenant (SaaS): ma'lumot izolyatsiyasi

Skill'lar shu qoidalarga tayanadi: `/tenant-tekshir`, `/xavfsizlik` (X-26), `/tahlil`, `/yangi-bot`, `/yangi-sayt`, `/mavjud-bot`, `/mavjud-sayt`. Loyiha profilida `Multi-tenant: ha` bo'lsa ([ish-tartibi.md](ish-tartibi.md), 5-bo'lim), bu qoidalar qaysi skill ishlayotganidan qat'i nazar **majburiy**.

Asosiy g'oya: A mijozning foydalanuvchisi B mijozning ma'lumotini hech qanday yo'l bilan ko'ra olmasligi va o'zgartira olmasligi kerak. Himoya ikki qatlamli: ilova kodidagi majburiy filtr va bazadagi RLS.

## 1. Atamalar va belgilar

- **Tenant:** ma'lumoti boshqalardan ajratilgan mijoz: tashkilot, do'kon, workspace, multibot'da bot egasi. "Har foydalanuvchi faqat o'z ma'lumotini ko'radi" holati ham shu qoidalarga bo'ysunadi: unda tenant = foydalanuvchi.
- **Egasi zanjiri:** har jadval tenant'ga qanday bog'langan: o'zidagi `tenant_id` ustuni orqali yoki ota jadval orqali. Zanjir `docs/PROJECT_MAP.md` ning "Profil" bo'limiga yoziladi.
- **Belgilar** (profil yozilmagan tayyor loyihada): `tenant_id`, `organization_id`, `workspace_id`, `company_id`, `shop_id` yoki ko'p jadvalda `owner_id` ustuni; bitta deploy bir nechta mijozga xizmat qiladi; tarif va obunalar; foydalanuvchi bot tokeni yoki kalitini qo'shadi. Belgi topilsa, foydalanuvchidan so'raladi va profil qatori ruxsat bilan yoziladi. Taxmin qilinmaydi.

## 2. Tenant konteksti

- Tenant faqat **tekshirilgan** kirish ma'lumotidan olinadi:
  - web: token yoki sessiya;
  - Mini App: tekshirilgan `initData` ([xavfsizlik.md](xavfsizlik.md), X-19);
  - bot: `from_user.id` orqali bazadagi a'zolik, multibot'da esa update kelgan bot va uning egasi ([multibot.md](multibot.md), 4-bo'lim).
- So'rov tanasi, query parametr, header, `callback_data` yoki xabar matnidagi `tenant_id` ga ishonilmaydi. Foydalanuvchi bir nechta tenant'ga a'zo bo'lsa, tanlangan tenant a'zolik jadvali bilan har so'rovda tekshiriladi.
- Kontekst bitta joyda o'rnatiladi: FastAPI dependency, Django middleware yoki aiogram middleware. Handler va service uni argument sifatida oladi. Global o'zgaruvchi ishlatilmaydi, `contextvars` faqat so'rov doirasida.
- **Fon vazifasi, cron, navbat ishchisi:** tenant ID vazifa parametri sifatida beriladi va vazifa boshida kontekst qayta o'rnatiladi. "Barcha tenantlar" bo'yicha ish har tenant uchun alohida kontekstda bajariladi.
- **Kiruvchi webhook** (to'lov, provayder): tenant webhook'dagi ID orqali bazadagi bog'lanishdan topiladi, so'rovdagi tenant maydonidan emas.

## 3. Egasini tekshirish: har kirish nuqtasida, backend'da

**Kirish nuqtalari** (hammasi tekshiriladi):
- HTTP endpoint: REST, GraphQL resolver, admin view, eksport, fayl berish;
- bot: message, callback_query, inline_query va web_app_data handler'lari, FSM'ning har qadami;
- WebSocket: xonaga obuna va har bir xabar;
- fon vazifalari va kiruvchi webhook'lar.

**Qanday:**
- So'rov tenant bo'yicha **repository yoki manager darajasida majburiy** filtrlanadi: SQLAlchemy'da har so'rovga `where(Model.tenant_id == ctx.tenant_id)` qo'shadigan repository, Django'da `get_queryset` yoki tenant manager. Filtrni har handler'da qo'lda yozish unutilishga olib keladi.
- Obyekt ID bo'yicha **`id` va `tenant_id` bilan birga** olinadi. `session.get(Model, id)` yoki `objects.get(pk=id)` dan keyin tekshirish o'rniga darhol to'g'ri so'rov ishlatiladi.
- Begona obyektga **404** qaytadi: obyekt mavjudligi oshkor bo'lmaydi. Botda "topilmadi" xabari chiqadi va `callback.answer()` chaqiriladi.
- **Yozishda** yangi yozuvga `tenant_id` kontekstdan qo'yiladi, so'rovdan emas. Bog'langan obyekt (`product_id`, `category_id`) ham shu tenant'ga tegishliligi tekshiriladi.
- Ro'yxat, qidiruv, statistika, eksport va avtoto'ldirish faqat shu tenant ma'lumotini qaytaradi.
- Frontend'da tugmani yashirish himoya emas.
- Rollar tenant ichida ishlaydi: tenant admini faqat o'z tenant'ini boshqaradi.

## 4. ID'lar

- Tashqariga chiqadigan ID (URL, API javobi, `callback_data`, fayl nomi, deep link) taxmin qilib bo'lmaydigan bo'ladi: UUID v4, loyihada bor bo'lsa v7. Ketma-ket `int` faqat ichki PK bo'lib qolishi mumkin.
- UUID ruxsat tekshiruvini almashtirmaydi: 3-bo'lim baribir majburiy.
- `callback_data` 64 baytgacha ([i18n.md](i18n.md), 3-bo'lim). UUID 36 belgi. Joy yetmasa, qisqa ID ishlatiladi va egasi serverda baribir tekshiriladi.
- Taklif kodi, parol tiklash va invite havolasi: `secrets.token_urlsafe(32)`, muddatli va bir martalik.

## 5. PostgreSQL RLS: ikkinchi qatlam

RLS ilova filtrining o'rnini bosmaydi. U filtr unutilgan joyda ma'lumot oqishini to'xtatadi.

```sql
ALTER TABLE orders ENABLE ROW LEVEL SECURITY;
ALTER TABLE orders FORCE ROW LEVEL SECURITY;   -- jadval egasi ham bo'ysunadi
CREATE POLICY tenant_izolyatsiya ON orders
  USING (tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::uuid)
  WITH CHECK (tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::uuid);
```

- **Kontekst yo'q bo'lsa 0 qator:** `current_setting(..., true)` sozlama hech qachon o'rnatilmagan bo'lsa NULL qaytaradi. Pool'dagi ulanishda esa `set_config('app.tenant_id', x, true)` bir marta chaqirilgach, tranzaksiya tugagach qiymat NULL emas, bo'sh satr `''` bo'ladi va `''::uuid` xato beradi. `NULLIF(..., '')` ikkala holatni NULL ga keltiradi, siyosat hech bir qatorni o'tkazmaydi.
- **Rollar:**
  - ilova roli jadval egasi emas, `SUPERUSER` va `BYPASSRLS` huquqisiz bo'ladi, chunki superuser va `BYPASSRLS` RLS'ni chetlab o'tadi;
  - Docker'dagi rasmiy `postgres` image'ida `POSTGRES_USER` superuser. Ilova unga ulansa, RLS ishlamaydi;
  - migratsiyalar alohida, jadval egasi rol bilan bajariladi.
- **Kontekst har tranzaksiyada:** `SELECT set_config('app.tenant_id', :tid, true)`.
  - Parametrli bo'ladi: `SET` parametr qabul qilmaydi, SQL esa yig'ilmaydi;
  - `true` sozlamani faqat shu tranzaksiyaga beradi, shuning uchun pool'dagi ulanish eski tenant'ni keyingi so'rovga olib o'tmaydi;
  - SQLAlchemy'da tranzaksiya boshida o'rnatiladi;
  - Django'da middleware `with transaction.atomic():` blokini ochadi va `set_config` hamda `get_response(request)` ni shu blok ichida chaqiradi. `ATOMIC_REQUESTS` faqat view'ni o'raydi: middleware'dagi `set_config(..., true)` o'zining avtocommit tranzaksiyasida tugaydi va view so'rovlari kontekstsiz qoladi. `StreamingHttpResponse` tanasi blokdan keyin o'qiladi, shuning uchun unda baza so'rovi bo'lmaydi;
  - PgBouncer transaction rejimida ham shu usul ishlaydi.
- **Tenant'siz ishlar** (superadmin hisoboti, "barcha tenantlar" cron'i): har tenant uchun alohida kontekst yoki alohida rol. Ilova roliga `BYPASSRLS` berilmaydi.
- **Bola jadvallar** (`order_items`): ularga ham `tenant_id` qo'yiladi (denormalizatsiya) va o'z siyosati beriladi. Ota jadvalga `EXISTS` bilan qaraydigan siyosat sekinroq ishlaydi.
- **Migratsiya:** RLS va siyosat migratsiyaga qo'lda yoziladi: Alembic'da `op.execute`, Django'da teskari SQL'i bilan `RunSQL`. Autogenerate ularni yaratmaydi. `downgrade` siyosatni olib tashlaydi ([postgres.md](postgres.md), 4-bo'lim).
- **Indeks:** har tenant jadvalida `tenant_id` birinchi turgan indeks bo'ladi.
- **Testlar** ilova roli bilan ishlaydi. Superuser bilan RLS testi har doim o'tib ketadi va hech narsani isbotlamaydi.
- **Rasmiy hujjat:**
  - https://www.postgresql.org/docs/current/ddl-rowsecurity.html;
  - https://www.postgresql.org/docs/current/sql-createpolicy.html;
  - `set_config`: https://www.postgresql.org/docs/current/functions-admin.html.

## 6. Kesh, fayllar, kanallar va loglar

- **Redis kaliti:** `<loyiha>:t:<tenant_id>:<qism>:<id>` ([redis.md](redis.md), 3-bo'lim). Tenant'siz kesh faqat haqiqatan umumiy ma'lumot uchun, masalan valyuta kursi. Aks holda bir tenant'ning keshi boshqasiga qaytadi.
- **Fayllar:** disk yo'li `media/<tenant_id>/...`, S3 kaliti `<tenant_id>/...`. Faylni berishda egasi tekshiriladi (`/fayl-yuklash`).
- **WebSocket va pub/sub:** kanal nomida tenant bor, obunada a'zolik tekshiriladi.
- **Rate limit va kvota** tenant bo'yicha ham qo'yiladi: bitta tenant boshqalarni sekinlashtirmasligi kerak.
- **Loglarda** `tenant_id` yoziladi (ID, nom emas). Tenant'ga log ko'rsatilsa, faqat o'ziniki.
- **Analitika, eksport va rassilka** faqat bitta tenant doirasida ishlaydi. "Hamma foydalanuvchiga" degani shu tenant'ning foydalanuvchilari.
- **Tenant kalitlari** (merchant, bot token, API): [xavfsizlik.md](xavfsizlik.md), X-25 bo'yicha shifrlangan, har tenant uchun alohida.

## 7. Superadmin va qo'llab-quvvatlash

- Platforma admini barcha tenantlarni ko'radi. U alohida rol va alohida kirish nuqtasidan ishlaydi. Uning boshqa tenant ma'lumotiga har bir kirishi audit jadvaliga yoziladi: kim, qachon, qaysi tenant, nima qildi.
- "Tenant sifatida kirish" (impersonation) faqat muddatli va audit bilan bo'ladi.
- Tenant o'chirilganda uning ma'lumoti, fayllari, keshi va kalitlarini o'chirish rejasi bo'ladi, backup saqlash muddati bilan birga.

## 8. Testlar: A/B matritsa

- **Fixture:** kamida ikki tenant (A va B), har birida foydalanuvchi va yozuvlar. B yozuvlarining ID'lari testga ma'lum.
- **Ijobiy nazorat:** har "B ko'rinmaydi" tekshiruvi juft "A'ning o'zinikisi ko'rinadi" bilan (200, ro'yxatda bor, `count == 1`). RLS testi uchun fixture'lar commit qilingan bo'ladi: commit qilinmagan yozuvni boshqa ulanish RLS'siz ham ko'rmaydi.
- **Har kirish nuqtasi uchun:**
  1. A foydalanuvchi B'ning obyektini ID bo'yicha o'qiydi, o'zgartiradi va o'chiradi → 404 yoki 403, bazada o'zgarish yo'q;
  2. A'ning ro'yxat, qidiruv, eksport va statistika natijasida B'ning yozuvi yo'q;
  3. A yozuv yaratadi va tanada `tenant_id` sifatida B'ni yuboradi → yozuv A'ga tegishli bo'ladi yoki 400/403;
  4. A, B'ning bog'langan obyektiga ishora qiladi (masalan, B'ning `product_id` si) → rad;
  5. bot: A foydalanuvchi B obyektining `callback_data` sini yuboradi → "topilmadi", hech narsa o'zgarmaydi;
  6. RLS: ilova roli va A konteksti bilan B'ning qatorlari 0 ta. Kontekstsiz ham 0 ta, xatosiz: yangi ulanishda va shu ulanishda oldingi tranzaksiya `set_config(..., true)` bilan tugagandan keyin ham.
- **Qamrov testi:** ilovadagi barcha marshrutlar ro'yxati matritsa bilan solishtiriladi. Matritsada yo'q yangi marshrut testni yiqitadi. Ochiq marshrutlar sababi bilan alohida ro'yxatda turadi. Shunda yangi endpoint tekshiruvsiz qolib ketmaydi.
- **Nom:** `test_<kirish_nuqtasi>_tenant_b_rad_etiladi`.
- Andozalar: `~/.claude/skills/tenant-tekshir/ab-testlar.md`.

## 9. Tekshiruvlar (MT)

| ID | Tekshiruv | Daraja |
| --- | --- | --- |
| MT-01 | Tenant so'rov tanasi, parametr, header, `callback_data` yoki matndan olinadi | 🔴 |
| MT-02 | Kirish nuqtasi tenant filtrisiz o'qiydi: ID bo'yicha olish, ro'yxat, qidiruv, eksport | 🔴 |
| MT-03 | Yozishda `tenant_id` so'rovdan olinadi yoki bog'langan obyektning tenant'i tekshirilmaydi | 🔴 |
| MT-04 | Fon vazifa, cron, webhook yoki WebSocket tenant kontekstisiz ishlaydi | 🔴 |
| MT-05 | Tenant jadvalida RLS yoki `FORCE` yo'q (PostgreSQL) | 🟡 ilova filtri to'liq bo'lsa, 🔴 filtr ham yo'q bo'lsa |
| MT-06 | Ilova roli jadval egasi, superuser yoki `BYPASSRLS`; kontekst `set_config(..., false)` yoki `SET` bilan; SQL yig'ilgan | 🔴 |
| MT-07 | Tashqariga ketma-ket `int` ID chiqadi | 🟡 |
| MT-08 | Kesh kaliti, fayl yo'li yoki kanal nomida tenant yo'q | 🔴 |
| MT-09 | Begona obyektga 403 qaytadi (mavjudligi oshkor bo'ladi) yoki xato matnida boshqa tenant ma'lumoti bor | 🟢 |
| MT-10 | A/B testlari yoki qamrov testi yo'q | 🟡 |
| MT-11 | Superadmin kirishi auditsiz | 🟡 |
