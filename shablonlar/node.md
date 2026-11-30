<!-- Shablon: Node.js backend, servis yoki bot. Loyiha CLAUDE.md fayli uni import qiladi. Tizim tavsifi: qollanma/10-ish-tizimi.md -->

# Loyiha turi: Node.js (backend, servis, bot)

Bu umumiy shablon. Loyiha `CLAUDE.md` faylidagi farqlar shu shablondan ustun turadi. Stekdagi har bir kutubxona loyihaga baribir faqat ruxsat bilan qo'shiladi.

## Stek

- Node.js: qo'llab-quvvatlanayotgan LTS, yangi loyihada joriy Active LTS (jadval: https://nodejs.org/en/about/previous-releases). Muddati tugagan versiya ishlatilmaydi. ES modules (`"type": "module"`).
- TypeScript tavsiya etiladi. Oddiy JS ishlatilsa, tiplar JSDoc bilan yoziladi.
- HTTP: Fastify yoki Express, loyiha boshida tanlanadi. Kirish ma'lumotini tekshirish uchun zod.
- Baza: PostgreSQL, migratsiyali Prisma yoki Knex bilan.
- `.env` Node'ning o'zida bor `node --env-file=.env` bilan o'qiladi, dotenv shart emas. Flag faqat shu `node` jarayoniga ta'sir qiladi: `dev` va `start` skriptlarida yoziladi, migratsiya CLI'lari uni ko'rmaydi (Buyruqlar bo'limi).
- Telegram bot bo'lsa: grammY. Xavfsizlik `tg-bot.md` shablonidagidek: `parse_mode: "HTML"` da foydalanuvchi matni escape qilinadi, webhook `secret_token` va Mini App `initData` (`auth_date` bilan) serverda tekshiriladi ([xavfsizlik.md](../umumiy/xavfsizlik.md), X-14, X-19).

## Papka tuzilmasi

```text
.
├── src/
│   ├── index.ts         # kirish nuqtasi
│   ├── config.ts        # env o'qish + zod bilan tekshirish
│   ├── routes/          # HTTP marshrutlar yoki bot handler'lari
│   ├── services/        # biznes mantiq
│   ├── db/              # klient, repository
│   └── lib/
├── migrations/          # yoki prisma/
├── tests/
├── docs/
├── package.json
├── tsconfig.json
├── eslint.config.mjs    # .prettierrc ham shu yerda
└── .env.example
```

## Buyruqlar

- O'rnatish: `npm install`. CI'da `npm ci` ishlatiladi. Lock fayl commit qilinadi.
- Ishlatish: `npm run dev`, `npm run build`, `npm start`
- Tekshiruv: `npx --no prettier --write .`, `npx --no eslint .`, `npx --no tsc --noEmit`
- Testlar: `npm test` (`node --test` yoki vitest)
- Migratsiya: fayl avval yaratiladi va ko'rib chiqiladi, keyin qo'llanadi:
  - Prisma: `npx --no prisma migrate dev --create-only --name <izoh>`, faylni ko'rib chiq, so'ng `npx --no prisma migrate dev`;
  - Knex: `npx --no knex migrate:make <izoh>`, faylni ko'rib chiq, so'ng `npx --no knex migrate:latest`.
  - `npx --no knex migrate:*` `.env` ni o'zi yuklamaydi. `knexfile` boshida `if (existsSync(".env")) process.loadEnvFile()` (Node 20.12+) yoziladi, yoki buyruq `node --env-file=.env node_modules/.bin/knex migrate:latest` ko'rinishida beriladi. Production'da o'zgaruvchilar systemd yoki compose'dan kelsa, `.env` fayli bo'lmasligi mumkin: `loadEnvFile()` fayl bo'lmasa xato beradi. Prisma CLI `.env` ni o'zi o'qiydimi yoki `prisma.config.ts` da yuklash kerakmi, bu versiyaga bog'liq: rasmiy hujjatdan tekshiriladi.
- Paket menejeri lock faylga qarab tanlanadi: `package-lock.json` bo'lsa npm, `pnpm-lock.yaml` bo'lsa pnpm. Ularni aralashtirma.
- Vositalar o'rnatilmagan bo'lsa, o'rnatishni taklif qil. O'zing yuklab olma. `npx --no` vositani yuklamaydi: u `node_modules/.bin/` da bo'lmasa, buyruq xato beradi va o'rnatish (`npm i -D <vosita>`) ruxsat bilan taklif qilinadi. `--no` siz `npx` TTY bo'lmasa paketni so'ramasdan yuklaydi.

## Qoidalar

- Kod `async/await` bilan yoziladi, callback va `.then` zanjiri bilan aralashtirilmaydi.
- Har bir async xato ushlanadi. `unhandledRejection` logga yoziladi va jarayon toza to'xtaydi.
- Konfiguratsiya bir joyda, `src/config.ts`da turadi va ishga tushishda zod bilan tekshiriladi. Kod bo'ylab `process.env`ni to'g'ridan-to'g'ri o'qima.
- Log structured bo'lsin. Debug uchun qo'shilgan `console.log` qatorlarini commit qilma.
- Graceful shutdown: `SIGTERM` kelganda server va baza ulanishlari yopiladi.
- `npm audit`da critical yoki high topilsa, hisobotda bu haqda yoz.

## Xavfsizlik

- Har bir route'da body, query va params zod bilan tekshiriladi.
- SQL so'rovlar Prisma yoki Knex parametrlari yoki `pg`dagi `$1` placeholder bilan yoziladi. Satrni qo'shib SQL yig'ilmaydi.
- `child_process.exec` ga foydalanuvchi ma'lumoti berilmaydi. Kerak bo'lsa, argumentlar ro'yxati bilan `execFile` ishlatiladi.
- `eval`, `new Function`, `vm` va foydalanuvchi ma'lumotidan yig'ilgan `import()` yoki `require` ishlatilmaydi. ES modules'da dinamik `require` o'rnini `import()` bosadi, qoida ikkalasiga ham tegishli.
- Foydalanuvchi bergan fayl yo'li ruxsat etilgan papka (`base`, o'zi ham `fs.realpath` bilan) ichida ekani shunday tekshiriladi: `const real = await fs.realpath(path.resolve(base, nom))`, keyin `const rel = path.relative(base, real)`. `rel` bo'sh bo'lmasa, `..` yoki `..${path.sep}` bilan boshlanmasa va `path.isAbsolute(rel)` bo'lmasa, yo'l ruxsat etiladi. `resolved.startsWith(base)` yetmaydi: `/data/uploads-evil/x` ham o'tadi. `path.resolve` symlink'ni ochmaydi, shuning uchun `realpath` kerak. Yangi fayl yozilsa, uning ota papkasi `realpath` qilinadi.
- Header'lar `helmet` bilan qo'yiladi. CORS faqat ma'lum originlarga ruxsat beradi, rate limit bor (`express-rate-limit`: standart xotira hisoblagichi har jarayonda alohida, bir nechta jarayonda Redis store). Login, OTP va parol tiklashda brute force himoyasi: hisob va IP bo'yicha alohida hisoblagich, qulf va bir xil javob ([xavfsizlik.md](../umumiy/xavfsizlik.md), X-08).
- Foydalanuvchi yuborgan JSON tekshiruvdan o'tmay turib deep merge qilinmaydi (prototype pollution'dan himoya).
- Production'dagi xato javoblarida stack trace chiqmaydi.
- Yangi paket taklif qilganda haftalik yuklanishlar soni, oxirgi yangilanish sanasi va litsenziyasini ayt.

## Test va tayyor mezoni

- Unit testlar `node --test` yoki vitest bilan yoziladi. HTTP testlar `fastify.inject` yoki supertest bilan, alohida test bazasida o'tkaziladi.
- Tayyor degani: prettier, eslint va `tsc --noEmit` toza, testlar o'tadi, `npm run build` xatosiz ishlaydi.
- Hisobotda qo'lda tekshirish qadamlari yozilgan.

## Deploy

- `.env` serverda `.env.example` asosida yaratiladi. `npm start` uni `--env-file` bilan, migratsiya CLI esa Buyruqlar bo'limidagi usul bilan o'qiydi.
- Serverda: `npm ci`, `npm run build`, migratsiya (`npx --no prisma migrate deploy` yoki `npx --no knex migrate:latest`), keyin `npm start`.
- `NODE_ENV=production` faqat ishga tushirish uchun qo'yiladi, masalan systemd'dagi `Environment=` bilan. U `npm ci` dan oldin qo'yilsa, dev bog'liqliklar o'rnatilmaydi va build yiqiladi.
- Jarayon systemd service yoki Docker bilan boshqariladi. To'xtatish `SIGTERM` bilan bo'ladi va graceful shutdown ishlaydi.
- HTTP servis reverse proxy (masalan, nginx) orqasida, HTTPS bilan ishlaydi.
