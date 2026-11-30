# Fayllararo tekshiruvlar

Har bir tekshiruv ikki tomonni solishtiradi. Topilma ikkala tomonning dalili bilan yoziladi: `fayl:qator`. Qidiruv `git grep -nIE` bilan bajariladi, `node_modules`, `vendor`, `.venv`, `dist`, `build` va lock fayllar o'tkazib yuboriladi. `.env` o'qilmaydi.

## Ulanishlar xaritasi

`/tahlil` 1–5 va 7–11-bo'limlardagi har bir juftni (ulanishni) xaritaga yozadi. 6-bo'lim faqat topilma beradi. Boshqa skill'lar faqat topilmalarni oladi.

| Holat | Ma'nosi |
| --- | --- |
| ✅ mos | ikkala tomon topildi va mos keladi |
| ❌ mos emas | bir tomon yo'q yoki farq bor. Bo'limdagi "Natija" qoidasi bo'yicha topilma bo'ladi |
| ❔ tekshirib bo'lmadi | sababi yoziladi: qiymat dinamik yasalgan (satrlarni birlashtirib), vosita o'rnatilmagan yoki ruxsat berilmagan |

- Har qatorda ikkala tomon `fayl:qator` bilan yoziladi. Bir tomon yo'q bo'lsa, `—`.
- 4, 5, 9 va 11-bo'limlarda element juda ko'p bo'ladi: ✅ lar faqat soni bilan, ❌ va ❔ har biri alohida qatorda.
- Xarita jadvalining formati: `~/.claude/skills/tahlil/inventar-formati.md`.

## 1. Muhit o'zgaruvchilari va `.env.example`

Koddagi o'zgaruvchilarni yig':

| Til            | Shakllar                                                                                                                                |
| -------------- | --------------------------------------------------------------------------------------------------------------------------------------- |
| Python         | `os.getenv("X")`, `os.environ["X"]`, `os.environ.get("X")`; pydantic-settings `BaseSettings` maydonlari: nomi katta harf bilan, `env_prefix` qo'shib; Django `env("X")` |
| JS/TS          | `process.env.X`, `process.env["X"]`, `import.meta.env.VITE_X`; `src/config.ts` dagi env sxemasi kalitlari                                |
| PHP            | `getenv('X')`, `$_ENV['X']`                                                                                                             |
| Go             | `os.Getenv("X")`, `os.LookupEnv("X")`                                                                                                   |
| docker-compose | `${X}`, `${X:-...}`                                                                                                                     |

- `PATH`, `HOME`, `USER`, `PWD`, `CI`, `TZ` va `HOSTNAME` kabi tizim o'zgaruvchilari hisobga olinmaydi.
- **Natija:**
  - kod env ishlatadi, lekin `.env.example` yo'q: 🔴;
  - koddagi o'zgaruvchi `.env.example` da yo'q: 🟡, nomi va ishlatilgan `fayl:qator` bilan;
  - `.env.example` dagi o'zgaruvchi kodda ishlatilmaydi: 🟢.

## 2. Frontend API chaqiruvlari va backend endpoint'lari

- **Frontend tomoni:** `fetch(`, `axios.get(`, `axios.post(` va boshqa metodlar, `src/api/` dagi klient funksiyalari. Bazaviy URL (`VITE_API_URL`) yo'ldan ajratiladi.
- **Backend tomoni:**
  - FastAPI: `@router.get("...")` kabi dekoratorlar, `APIRouter(prefix=...)` va `include_router(..., prefix=...)` qo'shilgan to'liq yo'l;
  - Django: `urls.py` dagi `path("...")`, DRF `router.register(...)`;
  - Express va Fastify: `app.get(`, `router.post(` va boshqalar.
- **Solishtirish:** metod va yo'l. Yo'l parametrlari bir xil hisoblanadi: `{id}`, `:id` va `${id}`. Yo'l oxiridagi `/` ham solishtiriladi: Django `APPEND_SLASH` va FastAPI `redirect_slashes` redirect qiladi, shunda POST tanasi yoki auth sarlavhasi yo'qolishi mumkin.
- **So'rov va javob maydonlari** (har bir mos juft uchun):
  - so'rov tanasi: frontend yuborgan obyekt kalitlari ↔ backend sxemasi (Pydantic modeli, DRF serializer, Express validatori);
  - query parametrlari: `params: { page }` yoki `?page=` ↔ FastAPI `Query`, DRF `request.query_params` va `filterset_fields`;
  - javob: frontend kodda o'qiydigan maydonlar (`res.data.items`, `data.user.name`) ↔ `response_model`, serializer yoki qaytarilgan obyekt. DRF pagination javobni `{count, next, previous, results}` ga o'raydi;
  - turlar 7-bo'lim bo'yicha solishtiriladi.
- **Natija:**
  - frontend chaqiradi, backend'da bunday endpoint yo'q yoki metodi boshqa: 🔴;
  - backend talab qiladigan majburiy maydon so'rovda yo'q: 🔴, so'rov 400 yoki 422 bilan qaytadi;
  - frontend kodda o'qiydigan javob maydoni backend javobida yo'q (masalan `items` ↔ `results`): 🔴;
  - frontend tipidagi maydon backend sxemasida yo'q yoki turi boshqa: 🟡;
  - yo'l oxiridagi `/` farq qiladi: 🟡;
  - backend endpoint'ini frontend chaqirmaydi: 🟢, izoh bilan (bot yoki tashqi mijoz chaqirishi mumkin, 11-bo'lim).

## 3. Modellar va migratsiyalar

- **SQLAlchemy va Alembic:** `__tablename__`, `mapped_column` va `Column` maydonlari `alembic/versions/*.py` yoki `migrations/versions/*.py` dagi `op.create_table` va `op.add_column` bilan solishtiriladi. `revision` va `down_revision` zanjiri tekshiriladi.
- **`alembic check`:** u bazaga ulanadi (ulanish satri `.env` dan olinadi) va bazada `alembic_version` jadvali bo'lmasa, uni yaratadi. Shuning uchun `.venv/bin/alembic check` faqat foydalanuvchining shu safargi ruxsati bilan ishga tushiriladi. Ruxsat tartibi skill'da yoziladi. Ruxsat so'ralmagan yoki berilmagan bo'lsa, faqat statik solishtirish bajariladi.
- **Django:** o'rnatilgan bo'lsa, `.venv/bin/python manage.py makemigrations --check --dry-run`. Bu buyruq bazaga yozmaydi.
- **Prisma:** `schema.prisma` va `prisma/migrations/`.
- Migratsiya fayllari audit qamrovidan chiqarilgan bo'lsa ham, shu tekshiruvda o'qiladi.
- **Natija:**
  - modeldagi jadval yoki ustun migratsiyada yo'q: 🔴;
  - `alembic check` yoki `makemigrations --check` yangi o'zgarish topdi: 🔴, chiqishdagi jadval va ustunlar bilan;
  - migratsiyada bor, modelda yo'q: 🟡;
  - bir nechta head: 🟡. Head: hech qaysi faylning `down_revision` ida (tuple ichida ham) uchramaydigan revision. Bir xil `down_revision` li ikki fayl yolg'iz o'zi yetarli emas: ularni `down_revision = (a, b)` li merge migratsiyasi birlashtirgan bo'lsa, head bitta.

## 4. Tarjima kalitlari (uz/ru/en)

- Tizim [i18n.md](i18n.md) bo'yicha aniqlanadi.
- Kodda ishlatilgan kalitlar (`t("...")`, `_("...")`, `gettext("...")`, `texts.KALIT`) har bir til faylidagi kalitlar bilan solishtiriladi.
- **Natija:**
  - ishlatilgan kalit biror tilda yo'q: 🟡;
  - placeholder'lar (`{name}`, `%s`) tillarda mos emas: 🟡;
  - kalit hech qayerda ishlatilmaydi: 🟢;
  - qiymat bo'sh: 🟡 (foydalanuvchiga bo'sh joy chiqadi, `/tillar` bilan bir xil);
  - qiymat boshqa tildagi qiymat bilan bir xil: 🟢.

## 5. E'lon qilingan va ishlatilgan bog'liqliklar

- **Python:** `pyproject.toml` va `requirements*.txt` `import` va `from` bilan solishtiriladi. Paket nomi va import nomi farq qilishi mumkin: `pydantic-settings` → `pydantic_settings`, `beautifulsoup4` → `bs4`, `Pillow` → `PIL`, `PyYAML` → `yaml`, `python-dotenv` → `dotenv`, `psycopg[binary]` → `psycopg`.
- **JS:** `package.json` dagi `dependencies` va `devDependencies` `import` va `require` bilan solishtiriladi. Config'larda ishlatiladigan paketlar (eslint va vite plaginlari, `@types/*`, `tailwindcss`) ishlatilgan hisoblanadi.
- **Natija:**
  - import qilingan, lekin e'lon qilinmagan: 🔴;
  - `devDependencies` dagi paket production kodida import qilingan: 🟡;
  - e'lon qilingan, ishlatilmagan: 🟢.

## 6. Qoldiqlar

- `FIXME`, `XXX` va `HACK`: 🟡.
- `TODO`: 🟢. Yonida `auth`, `security`, `permission` yoki `xavfsiz` so'zi bo'lsa: 🔴.
- Python'da `print(` (testlar va CLI skriptlardan tashqari): 🟡.
- JS'da `console.log(` va `console.debug(` (test va config fayllardan tashqari): 🟡.
- `debugger;`, `breakpoint()` va `pdb.set_trace()`: 🔴.

Har bir topilma `fayl:qator` va qatordagi izoh matni bilan yoziladi.

## 7. Backend sxemalari va TypeScript turlari

- **Backend tomoni:**
  - Pydantic: `BaseModel` maydonlari, `Field(alias=...)`, `model_config` dagi `alias_generator` (masalan `to_camel`) va `populate_by_name`; FastAPI `response_model` va endpoint'ning qaytish turi;
  - DRF: `Serializer` maydonlari, `Meta.fields` (`"__all__"` bo'lsa modelning barcha maydonlari), `read_only`, `write_only`, `required=False`, `allow_null`, `source`, `SerializerMethodField`.
- **Frontend tomoni:** `src/api/` va `src/types/` dagi `interface` va `type`, zod sxemalari. OpenAPI'dan generatsiya qilingan turlar (`openapi-typescript`, `orval`) ham shunday solishtiriladi. Farq bo'lsa, sababga "generatsiya eskirgan" deb yoziladi.
- **Juftlash:** 2-bo'limdagi endpoint juftlari orqali: endpoint sxemasi ↔ shu chaqiruvdagi frontend turi. Nomi o'xshashligiga qarab taxmin qilinmaydi.
- **Tur mosligi:**

| Backend | TypeScript |
| --- | --- |
| `str`, `EmailStr`, `UUID`, `datetime`, `date`; DRF `CharField`, `DateTimeField` | `string` |
| `int`, `float`; DRF `IntegerField`, `FloatField` | `number` |
| `Decimal`, DRF `DecimalField` | `string`: Pydantic JSON va DRF uni satr qilib beradi. `number` bo'lsa ❌ |
| `bool` | `boolean` |
| `list[X]` | `X[]` |
| `dict[str, X]` | `Record<string, X>` |
| `Enum`, `Literal["a", "b"]`, DRF `ChoiceField` | `"a" \| "b"` yoki `enum` |
| `X \| None`, `Optional[X]`, `allow_null=True` | `X \| null` |
| so'rovdagi standart qiymatli maydon | ixtiyoriy: `nom?: X` |

- **Natija:**
  - so'rov turida backend'ning majburiy maydoni yo'q: 🔴;
  - frontend turidagi maydon backend sxemasida yo'q yoki nomi boshqa (alias'siz `camelCase` ↔ `snake_case`): 🟡. Kodda o'qilsa, 2-bo'lim bo'yicha 🔴;
  - tur mos emas yoki backend `null` qaytarishi mumkin, frontend turida `null` yo'q: 🟡;
  - backend maydoni frontend turida yo'q: ✅, izoh bilan (frontend uni ishlatmaydi).

## 8. Bot handler'lari, router'lar va `callback_data`

- **Router zanjiri (aiogram 3):** har bir `Router()` va uning handler'lari (`@router.message`, `@router.callback_query` va boshqalar) `Dispatcher` gacha yetib borishi kerak: `dp.include_router`, `dp.include_routers` yoki boshqa router'ning `include_router` i orqali. Tartib ham tekshiriladi: filtrsiz handler (`@router.message()` yoki faqat `F.text`) oldinroq ulangan router'da tursa, keyingi router'lardagi handler'lar ishlamaydi.
- **python-telegram-bot:** `application.add_handler(CommandHandler(...))` va `CallbackQueryHandler(..., pattern=...)` ↔ handler funksiyasi.
- **`callback_data`:**
  - yaratilgan joy: `InlineKeyboardButton(callback_data=...)`, `builder.button(..., callback_data=...)`, `XCb(...).pack()` yoki `callback_data=XCb(...)`;
  - ushlangan joy: `F.data == "..."`, `F.data.startswith("...")`, `XCb.filter(...)`, `CallbackQueryHandler(pattern=...)`;
  - har bir qiymat yoki prefiks ikki tomonda solishtiriladi. Format `docs/PROJECT_MAP.md` dagi "O'zgarmas kontrakt" bilan ham solishtiriladi.
- **Komandalar va FSM:** `set_my_commands` dagi `BotCommand` ↔ `Command("...")` handler'i; `state.set_state(S.x)` ↔ `S.x` filtri bor handler.
- **Natija:**
  - router `Dispatcher` ga ulanmagan, uning handler'lari ishlamaydi: 🔴;
  - tugma yaratiladi, lekin uni ushlaydigan handler yo'q: 🔴, tugma bosilganda hech narsa bo'lmaydi;
  - `callback_data` 64 baytdan oshishi mumkin (eng uzun namunaviy qiymat bilan hisoblanadi): 🔴, Telegram bunday tugmani qabul qilmaydi;
  - filtrsiz handler keyingi handler'larni to'sib qo'yadi: 🟡;
  - holat o'rnatiladi, lekin shu holatdagi xabarni ushlaydigan handler yo'q: 🟡;
  - menyudagi komandaning handler'i yo'q: 🟡;
  - handler bor, lekin bunday `callback_data` hech qayerda yaratilmaydi: 🟢, izoh bilan. Eski xabarlardagi tugmalar uchun qoldirilgan bo'lishi mumkin, uni o'chirish faqat ruxsat bilan.

## 9. Import va chaqiruvlar: mavjudligi va argumentlari

- **Avval vositalar** (ishga tushirilgan bo'lsa): `tsc --noEmit`, mypy yoki pyright, `go build` va `go vet`, ruff (`F401`, `F811`, `F821`). Ularning xatolari ❌ bo'ladi, `fayl:qator` vosita chiqishidan olinadi.
- **Vosita bo'lmasa, qo'lda.** Faqat loyihaning o'z modullari tekshiriladi, uchinchi tomon paketlari 5-bo'limda:
  - Python: `from app.x import y` va `import app.x` ↔ `app/x.py` yoki `app/x/__init__.py` da `def y`, `class y`, `y =` yoki qayta eksport;
  - JS/TS: `import { y } from "./x"` ↔ `export function y`, `export const y`, `export { y }`; `import y from` ↔ `export default`;
  - argumentlar: loyiha funksiyasi chaqiruvidagi kalit so'zli argumentlar parametr nomlari bilan, pozitsion argumentlar soni esa majburiy parametrlar soni bilan solishtiriladi.
- `getattr`, `importlib`, `__import__`, o'zgaruvchili `import()`, `*args` va `**kwargs` orqali uzatish: ❔.
- **Natija:**
  - import qilingan nom yoki modul mavjud emas: 🔴;
  - majburiy argument yetishmaydi yoki bunday nomli parametr yo'q: 🔴;
  - vosita topgan tur xatosi: 🟡. Ishga tushganda yiqilishi aniq bo'lsa, 🔴.

## 10. Rejali vazifalar, docker-compose va Go agent

- **Celery:**
  - vazifa: `@shared_task`, `@app.task(name=...)`;
  - chaqiruv: `.delay(`, `.apply_async(`, `send_task("...")`, `beat_schedule` dagi `"task": "..."`;
  - worker'ga yuklanishi: vazifa moduli `autodiscover_tasks()`, `include=[...]` yoki `imports` orqali;
  - argumentlar: `.delay(a, b)` ↔ vazifa funksiyasi parametrlari, 9-bo'lim qoidasi bilan.
- **Boshqa rejalashtiruvchilar:** APScheduler `add_job(func, ...)`, asyncio'dagi davriy vazifalar, `crontab` fayllari, systemd `.service` va `.timer` dagi `ExecStart`, `manage.py <buyruq>` ↔ `management/commands/<buyruq>.py`.
- **docker-compose:**
  - `build.context` va `dockerfile` dagi fayllar mavjud;
  - `depends_on` dagi nomlar servislar ro'yxatida bor;
  - koddagi va `.env.example` dagi xost nomlari (`@db:5432`, `redis://redis:6379`) servis nomlariga mos;
  - `ports` va `expose` dagi konteyner porti ilova tinglaydigan portga teng (`uvicorn --port`, `EXPOSE`, `PORT`);
  - `command` dagi modul yo'li mavjud (`celery -A app.worker`, `uvicorn app.main:app`);
  - `env_file` dagi fayl o'qilmaydi: faqat `.env.example` borligi tekshiriladi, `${X}` o'zgaruvchilari 1-bo'lim bo'yicha.
- **Go agent va API:**
  - agentdagi `http.NewRequest`, `client.Post(` va yo'l konstantalari ↔ backend endpoint'lari, 2-bo'lim qoidasi bilan;
  - so'rov va javob strukturalaridagi `json:"..."` teglari ↔ backend sxemasi, 7-bo'lim bo'yicha. Go'dagi pointer va `omitempty` `null` yoki ixtiyoriy maydonga mos keladi;
  - agent yuboradigan auth sarlavhasi va imzo ↔ backend tekshiradigan sarlavha nomi;
  - monorepo'da `docs/PROJECT_MAP.md` dagi "Qismlararo kontrakt" bilan ham solishtiriladi.
- **Natija:**
  - chaqirilgan yoki jadvaldagi vazifa yo'q yoki worker'ga yuklanmaydi: 🔴;
  - compose'dagi fayl, servis, modul yoki port mos emas: 🔴;
  - agent chaqiradigan endpoint yo'q, metodi yoki auth sarlavhasi boshqa: 🔴;
  - vazifa chaqiruvidagi argumentlar parametrlarga mos emas: 🔴;
  - agent strukturasidagi maydon backend sxemasida yo'q yoki turi boshqa: 🟡;
  - vazifa hech qayerdan chaqirilmaydi va jadvalda yo'q: 🟢 (11-bo'lim).

## 11. Ishlatilmay qolgan (o'lik) kod

- **Endpoint'lar:** 2, 8 va 10-bo'limlar natijasiga ko'ra hech bir mijoz (frontend, bot, Go agent, boshqa servis) chaqirmaydigan endpoint. Tashqaridan chaqiriladigan endpoint'lar (to'lov va Telegram webhook'lari, health check, admin) ✅ "tashqi" deb belgilanadi.
- **Funksiya va klasslar:** modul darajasidagi `def`, `class`, `export function`, `export const` yoki `func` nomi `git grep -nw <nom>` da faqat ta'rifida uchraydi. Faqat testlarda ishlatilsa ham o'lik hisoblanadi, bu izohda aytiladi.
- **Komponentlar:** React yoki Vue komponenti hech qayerda import qilinmaydi va marshrutlar ro'yxatida yo'q.
- **Istisnolar:** dekorator yoki satr orqali ro'yxatdan o'tadigan kirish nuqtalari (route, handler, vazifa, signal, `admin.register`, `urls.py` dagi view, pytest fixture, management buyrug'i, `__all__`, `main`), sehrli metodlar va migratsiyalar.
- **Vositalar:** loyihada o'rnatilgan bo'lsa `.venv/bin/vulture`, `node_modules/.bin/knip` yoki `node_modules/.bin/ts-prune`. Ular yuklab olinmaydi.
- `getattr`, satr orqali import yoki o'zgaruvchili `import()`: ❔.
- **Natija:** har biri 🟢, `Ishonch: o'rta` bilan. Ishlatilmaydigan endpoint auth'siz bo'lsa 🟡, chunki u ortiqcha hujum yuzasi.
