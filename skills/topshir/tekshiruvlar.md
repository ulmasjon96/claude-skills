# `/topshir` tekshiruvlari

> 1.8–1.13-tekshiruvlar g'oyasi: ship-gate skill'ining `references/checks.md` fayli (`claude-skills` repo'si, MIT, © Rajaraman Arumugam). Ro'yxat shu tizim steklariga moslab qayta yozilgan. Supabase, Next.js va AI tekshiruvlari olingan emas.

**Umumiy qoidalar:**
- Hamma tekshiruv `git rev-parse --show-toplevel` dan, ya'ni loyiha ildizidan bajariladi.
- `node_modules`, `vendor`, `.venv`, `dist` va `build` tekshirilmaydi. `.env` o'qilmaydi.
- Darajalar ship-gate bo'yicha: critical → 🔴, high → 🟡, advisory → 🟢.
- Qo'lda tasdiqlanadigan bandlar `🖐` belgisi bilan alohida ro'yxatga yoziladi.

## 1.1. Git holati

- Ishga tushir: `python3 ~/.claude/hooks/git-toza.py` (sandbox placeholder'larisiz `git status --short`), `git branch --show-current`, `git log --oneline -1`.
- Kuzatiladigan fayldagi o'zgarish (stage qilingan yoki qilinmagan): 🔴.
- Kuzatilmaydigan fayl:
  - kod yoki migratsiya bo'lsa, 🔴, chunki u mijozga yetib bormaydi;
  - boshqa fayl bo'lsa, 🟡: uni commit qilish yoki `.gitignore` ga qo'shish kerak.

## 1.2. Lint va testlar

- Buyruqlar va cheklovlar: `~/.claude/umumiy/ish-tartibi.md`, 3-bo'lim (tekshirish rejimi).
- Testlar (pytest, `npm test`, vitest, phpunit, `go test`) faqat `~/.claude/skills/tahlil/asboblar.md`, 4-bo'lim tartibida ishga tushiriladi, pytest bo'lmagan stekda baza sozlamasi `~/.claude/umumiy/testlar.md`, 6-bo'lim bo'yicha o'qiladi. Topshirish vaqtida `.env` production'ga qarashi mumkin: ma'lumot o'chishi yoki haqiqiy SMS va to'lov ketishi mumkin.
  - baza sozlamasi va mock'lar (faqat nomlari) ko'rsatiladi, test bazasi ajratilgani tekshiriladi;
  - AskUserQuestion bilan ruxsat va "baza lokal test bazasi" tasdig'i;
  - buyruq `-p no:cacheprovider` bilan.
- Natijalar:
  - ruxsat berilmadi (`🚫`) yoki test bazasi ajratilmagan (`⚠️`): 🟡, testlar ishga tushmadi;
  - testlar yiqilsa: 🔴;
  - lint yoki format xatosi: 🟡;
  - vosita o'rnatilmagan yoki testlar umuman yo'q: 🟡 va `⏭️ tekshirilmadi`, sababi bilan.
- Testlardan keyin `python3 ~/.claude/hooks/git-toza.py`: ishchi daraxt o'zgargan bo'lsa (kesh fayllardan tashqari), 🟡.

## 1.3. README

- `README*` da uchta bo'lim bo'lishi kerak. Sarlavhalar o'zbek, rus va ingliz tilida qidiriladi:
  - o'rnatish: `O'rnatish`, `Установка`, `Install`, `Setup`;
  - ishga tushirish: `Ishga tushirish`, `Запуск`, `Run`, `Usage`, `Getting started`;
  - deploy: `Deploy`, `Деплой`, `Развёртывание`, `Deployment`.
- 🟡: README yo'q, bo'lim yetishmaydi yoki bo'limda faqat "hali sozlanmagan" yozilgan.

## 1.4. `.env.example`

- `~/.claude/umumiy/fayllararo.md`, 1-bo'lim: kod env ishlatadi, lekin `.env.example` yo'q → 🔴; koddagi o'zgaruvchi `.env.example` da yo'q → 🟡.

## 1.5. Maxfiy ma'lumotlar

- `~/.claude/umumiy/xavfsizlik.md`, X-01 va X-02.
- Skript kuzatiladigan `.env` faylini ham ko'rsatadi: u "`.env` git'da" bandi bilan bitta topilma hisoblanadi.
- Tasdiqlangan topilma: 🔴. Kalitni almashtirishni va qiymatni `.env` ga ko'chirishni taklif qil. Qiymatni hech qayerga ko'chirma.
- **Git tarixi.** Joriy fayllardan o'chirilgan kalit ham tarixda qoladi va mijozga repo bilan birga o'tadi. Butun tarix (barcha branch va teglar) tekshiriladi:
  1. `command -v gitleaks`. Bor bo'lsa: `gitleaks git --redact -v --no-banner --log-opts="--all" .`. Eski versiyada (`git` buyrug'i yo'q) `gitleaks detect` shu bayroqlar bilan ishlatiladi. Exit 1 topilma yoki xatoni bildiradi, chiqishga qarab ajratiladi. `--redact` siz ishga tushirilmaydi.
  2. gitleaks bo'lmasa: `python3 ~/.claude/hooks/maxfiy-tekshir.py --tarix`. Chiqish kodlari: 0 toza, 1 nomzod bor (`<hash> fayl:qator tur: ***`), 2 tekshirib bo'lmadi.
  3. Tasdiqlangan topilma yoki tarixdagi `.env`: 🔴 **va topshirish to'xtaydi** (SKILL.md, 2-qadam). Tekshirib bo'lmasa: `⏭️` va 🟡.
  4. Tarix o'zgartirilmaydi. Tozalash yo'li foydalanuvchiga beriladi: `~/.claude/skills/git-yordam/env-tarix.md` (avval kalitni almashtirish, keyin `git filter-repo` va force push, ularni foydalanuvchi bajaradi) yoki `/git-yordam env`.

## 1.6. Lock fayl va migratsiyalar

- **Lock fayl.** Manifestlarga mos lock fayllar:
  - `package.json` → `package-lock.json`, `pnpm-lock.yaml` yoki `yarn.lock`;
  - `pyproject.toml` → `uv.lock` yoki `poetry.lock`;
  - `composer.json` → `composer.lock`;
  - `go.mod` → `go.sum`;
  - `requirements.txt`: alohida lock kerak emas, agar har qator `==` bilan qotirilgan bo'lsa (`uv export` yoki `pip freeze` natijasi). Diapazonli qator bo'lsa: 🟡.

  Lock fayl yo'q yoki `git ls-files` da ko'rinmaydi: 🟡. `web-app` da `backend/` va `frontend/` alohida tekshiriladi.
- **Migratsiyalar:** loyiha bazadan foydalansa, `~/.claude/umumiy/fayllararo.md`, 3-bo'lim.
  - migratsiya fayllari yo'q: 🟡;
  - kuzatilmaydigan migratsiya 1.1 da 🔴 bo'ladi.

## 1.7. TODO va qoldiqlar

- `~/.claude/umumiy/fayllararo.md`, 6-bo'lim. Hammasi `fayl:qator` va izoh matni bilan ro'yxat qilinadi.

## 1.8. Xavfsizlik

- `~/.claude/umumiy/xavfsizlik.md`, X-03 dan boshlab barcha X bandlari. Darajalar o'sha faylda. X-17 1.10 da, X-20 va X-21 1.11 da tekshiriladi va bu yerda takror sanalmaydi.
- 🖐 Qo'lda tasdiqlanadi:
  - production'da HTTPS yoqilgan va HTTP undan HTTPS ga yo'naltiriladi;
  - logout server tomonida sessiyani bekor qiladi.

## 1.9. Baza

- Connection pool sozlangan: SQLAlchemy'da `pool_size` va `max_overflow`, Django'da `CONN_MAX_AGE`, Node'da pool. 🟢.
- Shaxsiy ma'lumot (telefon, pasport, manzil, biometrik ma'lumot) ochiq ustunda: 🟡, ma'lumot ochiq saqlanishi kerakmi, foydalanuvchidan so'raladi.
- 🖐 Qo'lda tasdiqlanadi:
  - ilova bazaga root yoki `postgres` foydalanuvchisi bilan ulanmaydi;
  - dev va production bazalari alohida;
  - backup `~/.claude/umumiy/backup.md` ning 9-bo'limi (B-01–B-08) bo'yicha: shifrlangan, server tashqarisida, saqlash muddati bor, oxirgi **lokal** tiklash sinovi 30 kundan eski emas. Manba: `docs/DEPLOY.md` dagi "Backup" bo'limi va `deploy/backup/`. Bo'lim yo'q bo'lsa: deploy buyurtmada bo'lsa, B-01–B-03 bo'yicha 🔴; deploy buyurtmada bo'lmasa (server mijozniki, backup uning zimmasida) 🟡. Ikkalasida ham `/backup` taklif qilinadi.

## 1.10. Kod sifati

- Bo'sh `catch {}`, `except: pass` yoki `except Exception: pass`: 🟡.
- Stack trace yoki `DEBUG` ma'lumoti mijozga chiqadi (X-17): 🟡.
- Ro'yxat qaytaradigan endpoint'da pagination yoki `limit` yo'q: 🟡.
- Unhandled promise rejection: `.then(` zanjirida `.catch` yo'q, `await` `try` siz: 🟡.
- Frontend bandlari (error boundary, loading va error holati: FE-06, FE-07; TypeScript `strict`: FE-09) 1.12 da sanaladi, bu yerda takrorlanmaydi.
- `package.json` da `*` yoki `latest` versiya: 🟡.

## 1.11. Bog'liqliklar

- `~/.claude/umumiy/xavfsizlik.md`, X-20 (zaifliklar) va X-21 (manbalar va `postinstall`).
- `~/.claude/umumiy/fayllararo.md`, 5-bo'lim: import qilingan, lekin e'lon qilinmagan paket → 🔴.

## 1.12. Frontend

Faqat `sayt`, `web-app` yoki frontend'i bor loyihada: `~/.claude/umumiy/frontend.md`, 7-bo'lim (FE-01–FE-11). FE-10 va FE-11 qo'lda tasdiqlanadi.

## 1.13. Deploy va kuzatuv

- Health endpoint bor (`/health`, `/healthz`, `/api/health`): yo'q bo'lsa 🟡. Bot uchun polling yoki webhook ishlayotganini ko'rsatadigan log yetarli.
- Logging structured: `logging` moduli yoki logger kutubxonasi. Server kodida `print` va `console.log` 1.7 da sanaladi.
- Xatolar monitoringi (Sentry va shunga o'xshash) ulangan: yo'q bo'lsa 🟢.
- 🖐 Qo'lda tasdiqlanadi:
  - production'da barcha env o'zgaruvchilari to'ldirilgan;
  - SSL sertifikat o'rnatilgan va amal qiladi;
  - firewall'da faqat 22, 80 va 443 ochiq;
  - process manager (Docker `restart` yoki systemd) ishlaydi;
  - rollback rejasi bor (`docs/DEPLOY.md`);
  - DNS sozlangan;
  - cron va fon vazifalari ishlayapti;
  - uptime monitoring sozlangan.
