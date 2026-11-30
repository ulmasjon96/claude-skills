# `docs/PROJECT_MAP.md`: loyiha xaritasi

Xarita keyingi vazifada kodni qaytadan qidirmasdan nima qayerda ekanini va **nimani buzmaslik kerakligini** ko'rsatadi. `docs/ARXITEKTURA.md` loyiha "nega va qanday" tuzilganini tushuntiradi. Xarita esa "qayerda" va "nima o'zgarmasligi kerak" degan savollarga javob beradi. Ikkalasida bir xil matn takrorlanmaydi: kerak bo'lsa, havola qo'yiladi.

## Qoidalar

- **Manba:** ma'lumot faqat koddan olinadi, yo'l yoki `fayl:qator` bilan yoziladi. Topilmagan narsa "aniqlanmadi" deb yoziladi, to'qib chiqarilmaydi.
- **Maxfiy ma'lumot:** yozilmaydi. Muhit o'zgaruvchilaridan faqat nomlari yoziladi.
- **Bo'limlar:** loyihaga tegishli bo'lmagan bo'lim olib tashlanadi, masalan frontend'siz botda "Frontend".
- **Yangilash:** har bir vazifa oxirida o'zgargan bo'limlar joyida yangilanadi, "Oxirgi yangilanish" qatoridagi sana va commit ham.
- **Eskirganini aniqlash:** xaritani oxirgi o'zgartirgan commit (`git log -1 --format=%h -- docs/PROJECT_MAP.md`) dan keyingi `git diff --stat <u>..HEAD -- . ':!docs/'` dagi fayllarga tegishli bo'limlar qayta tekshiriladi. "Oxirgi yangilanish" dagi commit bunga yaramaydi: u xaritani yozishdan oldingi HEAD, xarita commit qilingach farq doim bor.
- **Kontrakt:** "O'zgarmas kontrakt" bo'limidagi narsa faqat foydalanuvchi ruxsati bilan o'zgaradi. Ruxsat bo'lsa, o'zgarish shu bo'limga ham yoziladi.

## Andoza

```markdown
# Loyiha xaritasi: <nom>

**Oxirgi yangilanish:** YYYY-MM-DD, commit `<qisqa hash>`

## Profil

- <`ish-tartibi.md`, 5-bo'limdagi profil qatorlari yoki "maxsus profil yo'q">
- Multi-tenant bo'lsa: tenant modeli `<Model>` (`<fayl:qator>`), ajratish ustuni `<ustun>`, RLS <ha | yo'q | qisman>
- Egasi zanjiri: `<jadval>` → `<ota jadval>` → `<tenant jadvali>`

## Stek

- <til va versiyasi, framework, baza, asosiy kutubxonalar: manifest fayldan>

## Buyruqlar

- Ishga tushirish: `<buyruq>`
- Testlar: `<buyruq>`
- Lint va format: `<buyruq>`
- Build: `<buyruq>`
- Migratsiya: `<buyruq>`

## Papkalar

- `<papka>/`: <bir qator, nima turadi>

## Ma'lumotlar bazasi

- Modellar: `<fayl>`: <jadvallar>
- Migratsiyalar: `<papka>`, head: `<revision>`

## API

| Metod | Yo'l | Handler | Auth | Sxema |
| --- | --- | --- | --- | --- |
| GET | `/api/v1/...` | `fayl.py:42` | ha | `<Schema>` |

## Bot

| Komanda yoki matn | Handler |
| --- | --- |
| `/start` | `bot/handlers/start.py:12` |

| `callback_data` (prefiks yoki `CallbackData` klassi) | Format | Handler |
| --- | --- | --- |
| `OrderCb` (`prefix="ord"`) | `ord:<id>:<amal>` | `bot/handlers/order.py:30` |

- FSM holatlari: `<StatesGroup>` (`<fayl>`)

## Frontend

- Sahifalar: `<marshrut>`: `<komponent fayli>`
- API chaqiruvlari: `src/api/<fayl>`

## i18n

- Tizim: <aniqlangan tizim>; tillar: uz, ru, en; fayllar: `<yo'l>`

## Muhit o'zgaruvchilari

- `.env.example` dagi nomlar: `<A>`, `<B>`

## Deploy

- <qayerda va qanday, yoki "sozlanmagan">. Batafsil: `docs/DEPLOY.md`

## O'zgarmas kontrakt

Quyidagilar faqat foydalanuvchi ruxsati bilan o'zgaradi:

- bot komandalari: <ro'yxat>
- `callback_data` formatlari: <ro'yxat>. Eski xabarlardagi tugmalar ham ishlashda davom etishi kerak
- FSM holat nomlari: <ro'yxat>
- API endpoint'lari va javob maydonlari: <ro'yxat>. Faqat yangi maydon qo'shiladi, mavjudlari o'chirilmaydi va turi o'zgarmaydi
- baza ustunlari: o'chirish va nomini o'zgartirish faqat ruxsat bilan, migratsiya orqali
```

## Monorepo

Profilda `Tuzilma: monorepo` bo'lsa ([monorepo.md](monorepo.md)), xarita qismlarga bo'linadi. Shunda vazifa bitta qismga tegsa, faqat o'sha qismning xaritasi o'qiladi.

- `docs/PROJECT_MAP.md` indeks bo'ladi: profil, qismlar, qismlararo kontrakt va umumiy narsalar.
- Har qism uchun `docs/map/<qism>.md` yuqoridagi andoza bo'yicha, faqat shu qismga tegishli bo'limlar bilan. Uning "Oxirgi yangilanish" qatori o'z sanasi va commit'i bilan.
- Eskirganini aniqlash qism bo'yicha, yuqoridagi qoida bilan: qism xaritasini oxirgi o'zgartirgan commit'dan keyingi fayllar, `git diff --stat "$(git log -1 --format=%h -- docs/map/<qism>.md)"..HEAD -- <qism papkasi>`. "Oxirgi yangilanish" dagi commit bunga yaramaydi.

```markdown
# Loyiha xaritasi: <nom> (monorepo)

**Oxirgi yangilanish:** YYYY-MM-DD, commit `<qisqa hash>`

## Profil

- Tuzilma: monorepo; boshqa profil qatorlari

## Qismlar

| Qism | Papka | Shablon | Lint | Test | Build | Bog'liq | Xarita |
| --- | --- | --- | --- | --- | --- | --- | --- |

## Qismlararo kontrakt

- API: <qaysi qism beradi, kim ishlatadi; endpoint'lar ro'yxati egasi qism xaritasida>
- Baza sxemasining egasi: <qism>, migratsiyalar: `<papka>`
- Boshqa protokollar: <agent buyruqlari, navbat xabarlari, webhook'lar>

## Umumiy

- `shared/`: <nima turadi, kim ishlatadi>
- Muhit o'zgaruvchilari: root `.env.example`, qismlar bo'yicha bo'limlar
- Deploy: <tartib, `docs/DEPLOY.md`>
```

