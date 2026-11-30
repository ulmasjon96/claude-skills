# Monorepo: bitta repo, bir nechta qism

Skill'lar shu qoidalarga tayanadi: `/yangi-loyiha`, `/mavjud-sayt`, `/mavjud-bot`, `/yakunla`, `/ci`, `/davom`. Loyiha profilida `Tuzilma: monorepo` bo'lsa ([ish-tartibi.md](ish-tartibi.md), 5-bo'lim), bu qoidalar majburiy.

Masalan, `backend/` (FastAPI), `bot/` (aiogram), `webapp/` (React) va `agent/` (Go) bitta repo'da turadi. Har qism o'z buyruqlari va shabloni bilan ishlaydi. Lint, test va build faqat o'zgargan qism va unga bog'liq qismlar uchun ishga tushiriladi.

## 1. Belgilar va profil

- Profil qatori root `CLAUDE.md` faylining "Loyihaga xos" bo'limida: `- Tuzilma: monorepo`.
- Qismlar ro'yxati `docs/PROJECT_MAP.md` ning "Qismlar" jadvalida ([project-map.md](project-map.md), "Monorepo" bo'limi).
- **Belgilar** (profil yozilmagan loyihada): bir nechta manifest turli papkalarda (`backend/pyproject.toml`, `bot/pyproject.toml`, `webapp/package.json`, `agent/go.mod`), papkalarda o'z `CLAUDE.md` fayllari, `pnpm-workspace.yaml`, uv workspace yoki `go.work`. Belgi topilsa, foydalanuvchidan so'raladi.

## 2. Tuzilma

- **Qism papkasi** o'z manifesti, lint config'i, testlari va `CLAUDE.md` fayli bilan turadi. Qism `CLAUDE.md` fayli mos shablonni import qiladi va shablondan farqlarni yozadi. Claude Code ichki papkadagi `CLAUDE.md` ni shu papkadagi fayl o'qilganda yuklaydi, shuning uchun har qismda o'z shabloni ishlaydi.
- **Root'da:** profil va qismlar ro'yxati yozilgan `CLAUDE.md`, `docs/`, `.env.example` (compose ishlatadigan barcha o'zgaruvchilar, qismlar bo'yicha bo'limlarda), `docker-compose*.yml`, `.github/workflows/`, `.gitignore`.
- **Umumiy kod** `shared/` (yoki `packages/<nom>/`) qismida turadi. U ham "Qismlar" jadvalida bo'ladi, unga bog'liq qismlar ko'rsatiladi. Python'da uv workspace, JS'da npm/pnpm workspaces: ular faqat ruxsat bilan, rasmiy hujjat bo'yicha qo'llanadi.
- **Baza sxemasining egasi bitta qism** (odatda `backend`). Migratsiyalar faqat o'sha qismda. Boshqa qismlar modellarni `shared/` dan yoki egasi qismning API'si orqali ishlatadi.
- Bir qism boshqasining ichki fayllarini to'g'ridan-to'g'ri import qilmaydi: faqat `shared/` yoki API orqali.
- **Qurish skill'lari** (`/yangi-bot`, `/yangi-sayt`, `/go-servis`) qism papkasi bo'yicha ishlaydi: skelet belgisi — qism `CLAUDE.md` faylidagi shablon importi, buyruqlar qism papkasida. `docs/` root'da umumiy, xarita esa `docs/map/<qism>.md`.

## 3. "Qismlar" jadvali

`docs/PROJECT_MAP.md` indeksida turadi:

```markdown
| Qism | Papka | Shablon | Lint | Test | Build | Bog'liq | Xarita |
| --- | --- | --- | --- | --- | --- | --- | --- |
| backend | `backend/` | `web-app.md` (backend) | `.venv/bin/ruff check .` | `.venv/bin/pytest` | — | `shared/`, `docker-compose.yml` | `docs/map/backend.md` |
| bot | `bot/` | `tg-bot.md` | `.venv/bin/ruff check .` | `.venv/bin/pytest` | — | `shared/` | `docs/map/bot.md` |
| webapp | `webapp/` | `web-app.md` (frontend) | `npm run lint` | `node_modules/.bin/vitest run` | `npm run build` | — | `docs/map/webapp.md` |
| agent | `agent/` | `go.md` | `GOPROXY=off go vet ./...` | `GOPROXY=off go test -race ./...` | `make build` | — | `docs/map/agent.md` |
```

- Buyruqlar qism papkasi ichida bajariladi. Ular qismning `CLAUDE.md` faylidan va shablonidan olinadi.
- Jadvalda faqat o'rnatilgan vositalar: `.venv/bin/...`, `node_modules/.bin/...`, `npm run`, Go'da `GOPROXY=off go ...` (modul yuklanmaydi). `uv run`, `uvx` va `npx` yozilmaydi: ular paket yuklashi yoki `.venv` va lock faylni o'zgartirishi mumkin, tekshirish rejimidagi skill'larda (`/tahlil`, `/topshir`, `/xavfsizlik`) esa taqiqlangan ([ish-tartibi.md](ish-tartibi.md), 3-bo'lim). Vosita yo'q bo'lsa, `⏭️ o'rnatilmagan`.
- "Bog'liq" ustunidagi yo'l o'zgarsa, shu qism ham tekshiriladi.

## 4. O'zgargan qismlarni aniqlash

1. Taqqoslash nuqtasi: `git merge-base HEAD main` (`main` yo'q bo'lsa `master`).
2. O'zgargan fayllar: `git diff --name-only <nuqta>...HEAD` va `python3 ~/.claude/hooks/git-toza.py` (stage qilingan va qilinmagan, yangi fayllar; sandbox placeholder'larisiz).
3. Har fayl yo'l prefiksi bo'yicha qismga tegishli deb belgilanadi. "Bog'liq" ustunidagi yo'llar ham qo'shiladi.
4. Faqat `docs/` yoki `.md` o'zgargan bo'lsa, lint va test kerak emas. Bu hisobotda aytiladi.
5. Hech bir qismga tegishli bo'lmagan yo'l (yangi root config, CI fayli) o'zgargan bo'lsa yoki aniqlab bo'lmasa, **barcha qismlar** tekshiriladi.
6. Natija ishga tushirishdan oldin foydalanuvchiga ko'rsatiladi: qaysi qismlar va nima sababdan.

## 5. Buyruqlarni ishga tushirish

- Har qism o'z papkasida, ketma-ket ishga tushiriladi. Vositalar rejimi: [ish-tartibi.md](ish-tartibi.md), 3-bo'lim.
- Natija qismlar bo'yicha jadvalda:

  ```text
  | Qism   | Lint | Test       | Build | Sabab               |
  | bot    | ✅   | ✅ 42 ta   | —     | bot/ o'zgardi       |
  | backend| ✅   | ❌ 1 ta    | —     | shared/ o'zgardi    |
  | webapp | ⏭️   | ⏭️         | ⏭️    | o'zgarmadi          |
  ```

- OLDIN va KEYIN solishtiruvida (`/mavjud-*`) OLDIN rejadagi qismlar uchun bajariladi. KEYIN o'zgargan qism OLDIN ro'yxatida bo'lmasa, u uchun "bazaviy holat yo'q" deb yoziladi.
- Root'dagi tekshiruvlar (`maxfiy-tekshir.py`, `docker compose config --quiet`) qismga bog'liq emas, ular har doim ishga tushiriladi.

## 6. CI

- **Trigger'da `paths` filtri qo'yilmaydi.** GitHub hujjatiga ko'ra, filtr sabab o'tkazib yuborilgan workflow'ning tekshiruvlari "Pending" holatida qoladi va majburiy bo'lsa merge'ni bloklaydi.
- **O'rniga uch qatlam:**
  1. `changes` job 4-bo'lim mantiqi bilan qismlarni aniqlaydi va `outputs` ga yozadi. Uchinchi tomon action'i shart emas, `git diff` yetarli;
  2. har qism job'i `if: needs.changes.outputs.<qism> == 'true'` bilan ishlaydi. Hujjatga ko'ra, shart bilan o'tkazib yuborilgan job "Success" deb hisoblanadi;
  3. yig'uvchi job (`ci-ok`) `if: always()` va `needs` bilan barcha job'larni kutadi va birortasi `failure` yoki `cancelled` bo'lsa yiqiladi. Hujjatga ko'ra, muvaffaqiyatsiz job'ga bog'liq job o'tkazib yuboriladi, shuning uchun `always()` kerak. Branch himoyasida **faqat `ci-ok`** majburiy qilinadi.
- Andoza: `~/.claude/skills/ci/andozalar/ci-monorepo.yml`. Hujjat sahifalari: `~/.claude/skills/ci/qoidalar.md`, 7-bo'lim.

## 7. Commit va kontrakt

- Commit scope qism nomi bilan: `feat(bot): ...`, `fix(agent): ...`. Bir nechta qismga tegadigan o'zgarish: `feat(backend,webapp): ...`.
- Qismlararo kontrakt (backend API'si, agent protokoli, umumiy jadval) `docs/PROJECT_MAP.md` indeksida turadi. U o'zgarsa, barcha iste'molchi qismlar bitta o'zgarishda yangilanadi (`~/.claude/skills/mavjud-sayt/api-kontrakt.md`).
- Deploy tartibi qismlar bo'yicha `docs/DEPLOY.md` da: odatda avval baza sxemasi egasi, keyin API, keyin iste'molchilar.
