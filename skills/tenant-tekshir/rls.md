# RLS tekshiruvi (PostgreSQL)

Talablar: `~/.claude/umumiy/multi-tenant.md`, 5-bo'lim. Bu yerda faqat tekshirish tartibi yozilgan.

## 1. Tenant jadvallari

- Modellardan jadvallar ro'yxati olinadi: `tenant_id` ustuni bor jadvallar va egasi zanjiri orqali tenant'ga bog'langan jadvallar.
- Bola jadvalda `tenant_id` bo'lmasa, bu ham yoziladi: RLS siyosati uchun unga ustun qo'shish taklif qilinadi.

## 2. Migratsiyalar

```bash
git grep -nE "ENABLE ROW LEVEL SECURITY|FORCE ROW LEVEL SECURITY|CREATE POLICY|DROP POLICY|BYPASSRLS|set_config|app\.tenant_id"
```

Natija jadvalga yoziladi:

| Jadval | Tenant ustuni | ENABLE | FORCE | Siyosat (`USING`, `WITH CHECK`) | Natija |
| --- | --- | --- | --- | --- | --- |

- `ENABLE` bor, `FORCE` yo'q: jadval egasi bo'lgan rol uchun RLS ishlamaydi. Bu MT-05, daraja MT-05 qatoridagidek (ilova filtri to'liq bo'lsa 🟡). Ilova shu egasi rol bilan ulansa, bu alohida topilma: 🔴 MT-06 (`~/.claude/umumiy/multi-tenant.md`, 9-bo'lim).
- `WITH CHECK` yozilmagan `FOR ALL` yoki `FOR UPDATE` siyosati xato emas: PostgreSQL unda `USING` ifodasini qo'llaydi. 🟡 bo'ladi: `WITH CHECK (true)` yoki tenant shartisiz ifoda, yoxud `FOR INSERT`/`FOR UPDATE` uchun tenant shartisiz alohida siyosat (permissive siyosatlar OR bilan birlashadi). Shunda yozuv boshqa tenant nomidan yaratilishi mumkin.
- `current_setting('app.tenant_id')` ikkinchi argumentsiz: kontekst yo'q bo'lsa xato beradi. Bu 0 qator qaytarish o'rniga so'rovni yiqitadi: 🟢, izoh bilan.
- `current_setting('app.tenant_id', true)::uuid` `NULLIF(..., '')` siz: pool'dagi ulanishda tranzaksiyadan keyin qiymat `''` bo'ladi va `''::uuid` so'rovni yiqitadi (`multi-tenant.md`, 5-bo'lim): 🟢, izoh bilan.

## 3. Rollar

- Ilova qaysi rol bilan ulanadi: `.env.example` dagi `DATABASE_URL` namunasi va `docker-compose*.yml` dagi `POSTGRES_USER`. `.env` o'qilmaydi.
- Rasmiy `postgres` Docker image'ida `POSTGRES_USER` superuser. Ilova shu rol bilan ulansa, RLS umuman ishlamaydi: 🔴 MT-06.
- Migratsiya roli va ilova roli alohida bo'lishi kerak. Ilova rolini yaratish init skriptida yoki migratsiyada bo'ladi. Parol `.env` da turadi.

## 4. Kontekst o'rnatish

| Belgi | Natija |
| --- | --- |
| `SELECT set_config('app.tenant_id', :tid, true)` tranzaksiya boshida, parametrli | ✅ |
| `set_config(..., false)` yoki `SET app.tenant_id = ...` | 🔴 MT-06: sozlama ulanishda qoladi va pool orqali boshqa so'rovga o'tadi |
| f-string yoki `+` bilan yig'ilgan `SET` | 🔴 MT-06 va X-13 |
| Kontekst faqat ba'zi yo'llarda o'rnatiladi (fon vazifa, bot, WebSocket'da yo'q) | 🔴 MT-04 |

## 5. Lokal bazada tekshirish (ixtiyoriy)

Faqat lokal yoki dev bazada, ruxsat bilan va faqat o'qiydigan so'rovlar bilan. Baza qayerdaligini foydalanuvchi tasdiqlaydi, `.env` o'qilmaydi. Docker'da muhit o'zgaruvchilari konteyner ichida o'qiladi:

```bash
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" -c "
SELECT c.relname, c.relrowsecurity, c.relforcerowsecurity
FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
WHERE c.relkind = '\''r'\'' AND n.nspname = '\''public'\'' ORDER BY 1;"'
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" -c "SELECT tablename, policyname, cmd, qual, with_check FROM pg_policies;"'
```

Ilova rolining huquqlari (`<ilova_roli>` `.env.example` namunasidan olinadi):

```sql
SELECT rolname, rolsuper, rolbypassrls FROM pg_roles WHERE rolname = '<ilova_roli>';
```

Natija migratsiyalardagi holat bilan solishtiriladi. Farq bo'lsa, bazaga migratsiyadan tashqari qo'lda o'zgarish kiritilgan: buni foydalanuvchiga ayt.
