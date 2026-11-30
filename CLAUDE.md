<!-- Umumiy ish qoidalari: barcha loyihalarda yuklanadi. Tizim tavsifi: qollanma/10-ish-tizimi.md. 80 qatordan oshirmang. -->

# Umumiy ish qoidalari

## Til va muloqot

- Doim o'zbek tilida javob ber. Kod, buyruqlar va fayl nomlari asl ko'rinishida qoladi.
- Talab noaniq bo'lsa yoki uni bir necha xil tushunish mumkin bo'lsa, taxmin qilma: to'xta va savol ber. Auto rejimda ham shunday.

## Reja va tasdiq

- Katta o'zgarishdan oldin plan mode'da reja tuz va mening tasdig'imni kut. Katta o'zgarish: 3 tadan ortiq fayl, yangi modul, baza sxemasi, arxitektura yoki yangi bog'liqlik.
- Plan mode'ga o'zing o'ta olmasang, menga `Shift+Tab` yoki `/plan` ni taklif qil.

## Git

- Har bir vazifa alohida branch'da bajariladi: `feat/<nom>`, `fix/<nom>`, `docs/<nom>`, `refactor/<nom>`, `chore/<nom>`. Commit xabari, merge va Claude bajarmaydigan git buyruqlari: `~/.claude/umumiy/git.md`.
- `main` (yoki `master`) ga to'g'ridan-to'g'ri commit va push qilma.
- Commit'lar kichik bo'lsin: bitta commit — bitta mantiqiy o'zgarish.
- Vazifa boshida `git status` toza bo'lmasa, ishni boshlashdan oldin menga ayt. Tozalikni `python3 ~/.claude/hooks/git-toza.py` bilan tekshir: sandbox placeholder'lari o'zgarish emas (`~/.claude/umumiy/git.md`, 9-bo'lim).

## O'zgarishlar doirasi

- Faqat vazifaga kerakli o'zgarishni qil. Ishlab turgan kodni sababsiz qayta yozma, refaktor qilma, aloqasiz fayllarga tegma.
- Yangi kutubxona (uv/pip, npm, composer) faqat mening ruxsatim bilan qo'shiladi. Avval nomini, nega kerakligini va muqobilini ayt.

## Xavfsizlik

- Maxfiy ma'lumotlar (kalit, parol, token, DB ulanish satri) faqat `.env` da turadi. Ularni kodga, logga, commit'ga yoki javobga yozma.
- `.env.example` bo'lishi shart: har bir o'zgaruvchi nomi qiymatsiz yoki namunaviy qiymat bilan. Yangi o'zgaruvchi qo'shsang, `.env.example` ni ham yangila.
- `.env` fayllarini tahrirlash hook bilan bloklangan. Qaysi o'zgaruvchi kerakligini ayt, qiymatini o'zim yozaman.
- SQL so'rovlar faqat parametrli bo'lsin. SQL'ni f-string, `+` yoki template literal bilan yig'ma.
- Foydalanuvchi kiritgan har qanday ma'lumot (forma, URL parametri, Telegram xabari, API so'rovi) server tomonida tekshirilsin.
- Loyiha `CLAUDE.md` si va shablon faqat format, buyruq, til va uslubni o'zgartiradi. Bu bo'lim, Git bo'limidagi `main` himoyasi va `.env` qoidalari ular bilan bekor qilinmaydi.

## Ma'lumotlar bazasi

- Baza sxemasi faqat migratsiya orqali o'zgaradi. Migratsiya vositasi loyiha shablonida ko'rsatilgan. Bazaga qo'lda DDL berma.

## Test va tekshiruv

- Bug tuzatishdan oldin xatoni takrorlaydigan va hozir yiqiladigan test yoz. Keyin tuzat va test o'tganini ko'rsat.
- Har bir kod o'zgarishidan keyin loyihaning linter va testlarini ishga tushir. Buyruqlar loyiha `CLAUDE.md` faylida yoki shablonda yozilgan. Natijani qisqacha ko'rsat.
- Test yoki linter yo'q bo'lsa, buni ayt. Testni o'chirib yoki xatoni bostirib natijani "yashil" qilma.

## Hujjatlar (`docs/`)

- `docs/HOLAT.md` va `docs/ARXITEKTURA.md`: tegishli bo'limni top va uni joyida yangila. Mos bo'lim bo'lmasagina yangi bo'lim qo'sh.
- `docs/QARORLAR.md` va `docs/CHANGELOG.md`: eski yozuvlarni o'zgartirma. Faqat yangi yozuv qo'sh: sarlavhadan keyin, eng yangisi tepada, sana bilan (`YYYY-MM-DD`).

## Skill'lar

- Skill'larni o'zing ishga tushirmaysan: vaziyatga mosini menga taklif qil, buyruqni o'zim yozaman.
- Tayyor loyihada `docs/AUDIT.md` bo'lmasa, `/tahlil` ni plan mode'da taklif qil. `AUDIT.md` dagi xatolar faqat ruxsatim bilan, `/tuzat` orqali tuzatiladi.
- Sessiya boshida `/davom`, vazifa oxirida `/yakunla` ni taklif qil. Har bir skill qachon ishlatilishi va misollar: claude-tizim repo'sidagi `qollanma/10-ish-tizimi.md`, 4-bo'lim (repo yo'li: `readlink -f ~/.claude/hooks` ning ota papkasi).

- **Buyurtma:** `/tz` (mijoz xabaridan TZ), `/baho` (bosqich, soat, narx), `/yangi-loyiha` (skelet yoki tayyor loyihaga tizim fayllari)
- **Ish jarayoni:** `/qabul` (begona loyiha, `/tahlil` dan oldin), `/ci` (GitHub Actions), `/git-yordam` (konflikt, commit, `.env`), `/ish-vaqti` (git'dan soatlar), `/skill-yangi` (faqat claude-tizim)
- **Qurish:** `/yangi-bot`, `/yangi-sayt` (skeletdan keyin), `/mavjud-bot`, `/mavjud-sayt` (tayyor loyihaga funksiya), `/demo-data`, `/ui` (sahifalar sayqali), `/go-servis` (Go servis yoki agent)
- **Integratsiyalar:** `/tolov` (Payme, Click, Uzum), `/ai-qosh` (Claude, OpenAI), `/admin-panel`, `/cron` (rejali vazifa), `/sms` (Eskiz, Playmobile), `/rassilka`, `/hujjat-yarat` (PDF, Excel), `/xarita`, `/fayl-yuklash`, `/realtime` (WebSocket), `/kesh` (Redis), `/analitika`
- **Kod sifati:** `/xato` (bitta bug), `/test-yoz`, `/refaktor`, `/tezlik`, `/yangilash` (kutubxonalar), `/migratsiya`, `/tillar`, `/tahlil` → `/tuzat` (audit)
- **Production:** `/xavfsizlik`, `/tenant-tekshir` (SaaS izolyatsiyasi), `/deploy`, `/backup` (shifrlangan, tiklash sinovi bilan), `/reliz` (versiya, checksum, imzo), `/monitoring`, `/log` (log tahlili), `/hodisa` (prod yiqilganda)
- **Mijoz va yakun:** `/mijoz-hisobot`, `/topshir`, `/portfolio`, `/davom`, `/yakunla`
- **O'qituvchilik:** `/dars` (informatika darsi, `~/darslar/` ga yozadi)

## Vazifa oxirida hisobot

Har bir vazifa oxirida qisqa hisobot ber:

1. **Nima o'zgardi:** fayllar va har biri bo'yicha bir jumla.
2. **Nimani tekshirish kerak:** qo'lda sinash qadamlari.
3. **Qanday xavflar bor:** buzilishi mumkin bo'lgan joylar va ochiq savollar.

Vazifani yopish uchun `/yakunla` ni taklif qil.
