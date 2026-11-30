# Versiya, CHANGELOG va tag

Rasmiy manbalar: https://semver.org/, https://www.conventionalcommits.org/.

## 1. Keyingi versiya

Oxirgi tag'dan beri commit'lar (`git log <oxirgi tag>..HEAD --format='%h %s%n%b'`) turlari bo'yicha:

| Commit | Versiya | Izoh |
| --- | --- | --- |
| `feat!:`, `fix!:` yoki tanasida `BREAKING CHANGE:` | MAJOR | `0.x` da MINOR |
| `feat:` | MINOR | |
| `fix:`, `perf:` | PATCH | |
| faqat `docs`, `test`, `chore`, `ci`, `refactor` | reliz shart emas | foydalanuvchi xohlasa PATCH |

- Tag formati: `v<MAJOR>.<MINOR>.<PATCH>`. Oldindan sinov uchun `-rc.N` qo'shimchasi.
- Tag yo'q bo'lsa, birinchi versiya foydalanuvchi bilan kelishiladi: odatda `v0.1.0`, production'ga tayyor bo'lsa `v1.0.0`.
- Taklif commit ro'yxati bilan ko'rsatiladi: qaysi commit qaysi bandga sabab bo'lgani. Commit xabari turi noto'g'ri bo'lsa (masalan, buzuvchi o'zgarish `fix:` deb yozilgan), bu alohida aytiladi.

## 2. Versiya qayerda turadi

- **Python:** `pyproject.toml` dagi `version` (yoki loyihadagi `__version__`).
- **Node:** `package.json` dagi `version`. Tag'ni npm yaratmasligi uchun `npm version <versiya> --no-git-tag-version`.
- **Go:** faylda emas, build paytida `-ldflags "-X main.version=<tag>"` (`~/.claude/skills/go-servis/tuzilma.md`, 2-bo'lim).
- **Monorepo:** har qismning o'z versiyasi bo'lsa, tag `<qism>/v<versiya>` ko'rinishida. Umumiy versiya bo'lsa, oddiy `v<versiya>`. Tanlov `docs/QARORLAR.md` ga yoziladi.
- Barcha fayllar bitta commit'da yangilanadi: `chore(reliz): v<versiya>`.

## 3. CHANGELOG yozuvi

`docs/CHANGELOG.md` qoidasi o'zgarmaydi: eski yozuvlarga tegilmaydi, yangi yozuv izohdan keyin, eng tepaga qo'shiladi.

```markdown
## YYYY-MM-DD — v1.4.0

### Qo'shildi
- <foydalanuvchi ko'radigan natija>

### Tuzatildi
- <...>

### Xavfsizlik
- <tuzatilgan zaiflik, tafsilotsiz>
```

- Manba: oxirgi tag'dan keyingi CHANGELOG yozuvlari va commit'lar. Ichki atamalar (`A-001`, branch nomlari) yozilmaydi.
- GitHub Release matni shu yozuvdan olinadi. Unga checksum va imzoni tekshirish yo'riqnomasi qo'shiladi ([imzo.md](imzo.md), 3-bo'lim).

## 4. Tag

- Tag `main` dagi merge commit'iga qo'yiladi. Uni foydalanuvchi qo'yadi: `git tag -a v1.4.0 -m "v1.4.0"`. Imzolangan tag (`git tag -s`) foydalanuvchida imzo sozlangan bo'lsa.
- Push qilingan tag ko'chirilmaydi va o'chirilmaydi. Xato bo'lsa, yangi PATCH versiya chiqariladi.
