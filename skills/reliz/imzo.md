# Checksum, raqamli imzo va bosqichma-bosqich chiqarish

Agent tomonidagi tekshiruv: `~/.claude/skills/go-servis/agent-xavfsizlik.md`, 4-bo'lim. Bu fayl reliz qiluvchi tomonini yozadi. Ikkala tomon bir xil formatda ishlaydi.

## 1. Kalitlar

- **Reliz kaliti** (Ed25519) binarlar va yangilanish manifestini imzolaydi. Agent buyruqlarini imzolaydigan server kalitidan **alohida**.
- **Maxfiy kalit** faqat reliz qiluvchining kompyuterida turadi (`~/.config/<loyiha>/reliz.key`, `600`), nusxasi parol menejerida va oflayn. U repo'da, serverda va standart holatda CI secret'larida bo'lmaydi. CI'da imzolash alohida qaror: u `docs/QARORLAR.md` ga xavfi bilan yoziladi.
- **Ochiq kalit** (`reliz.pub`) repo'da turishi mumkin. U agentga build paytida yoziladi.
- **Almashtirish:** agentlar ikkita ochiq kalitni qabul qiladigan versiya avval tarqatiladi (joriy va keyingi). Keyingi relizlar yangi kalit bilan imzolanadi, eski kalit undan keyingi versiyada olib tashlanadi.
- **Kalit yaratish** (foydalanuvchi o'zi bajaradi): `go run ./cmd/imzo keygen -key ~/.config/<loyiha>/reliz.key -pub reliz.pub`. Andoza: [andozalar/imzo.go](andozalar/imzo.go), loyihada `cmd/imzo/main.go`.

## 2. Format

| Fayl | Mazmuni |
| --- | --- |
| `SHA256SUMS` | `sha256sum` chiqishi: har binar uchun `<hash>  <fayl nomi>` |
| `SHA256SUMS.sig` | `SHA256SUMS` ning xom baytlari ustidagi Ed25519 imzo, standart base64, bitta qator |
| `manifest.json` | yangilanish manifesti ([andozalar/manifest.json](andozalar/manifest.json)): versiya, ulush, `rollback`, har platforma uchun URL va SHA-256 |
| `manifest.json.sig` | `manifest.json` baytlari ustidagi imzo, xuddi shu formatda |
| `reliz.pub` | 32 baytli ochiq kalit, standart base64 |

Imzo JSON parse qilinmasdan, faylning aynan o'zi ustida tekshiriladi.

## 3. Reliz qiluvchi qadamlari

1. Build (Claude ruxsat bilan bajaradi): `make build VERSION=v<versiya>` → `dist/<nom>-linux-amd64`, `dist/<nom>-linux-arm64`, `dist/SHA256SUMS`.
2. Imzo (**foydalanuvchi o'zi bajaradi**, chunki maxfiy kalit unda):
   ```bash
   go run ./cmd/imzo sign -key ~/.config/<loyiha>/reliz.key dist/SHA256SUMS > dist/SHA256SUMS.sig
   ```
3. Tekshiruv (Claude bajaradi, faqat ochiq kalit bilan):
   ```bash
   go run ./cmd/imzo verify -pub reliz.pub dist/SHA256SUMS dist/SHA256SUMS.sig
   (cd dist && sha256sum -c SHA256SUMS)
   ```
4. Foydalanuvchi uchun Release yo'riqnomasi: yuklab olgan odam `sha256sum -c SHA256SUMS` va imzo tekshiruvini qanday bajarishi.

## 4. Yangilanish manifesti (o'z-o'zini yangilaydigan dastur)

- `manifest.json` andozadan to'ldiriladi: versiya, `ulush`, har platforma uchun Release URL va `SHA256SUMS` dagi hash.
- **Replay himoyasi maydonlari:**
  - `raqam`: butun son, har yangi imzolangan manifestda (bosqich, to'xtatish, rollback) oldingisidan +1. Oxirgi raqam `docs/DEPLOY.md` ning "Relizlar" bo'limiga yoziladi. Agent oxirgi qabul qilganini saqlaydi va kichik yoki tengini rad etadi;
  - `muddati`: manifest shu vaqtdan keyin qabul qilinmaydi (masalan, `sana` + 30 kun). Bosqich uzoq davom etsa, yangi `raqam` bilan qayta imzolanadi;
  - `dan_versiya`: faqat `rollback: true` da, qaysi versiyadan qaytarilishi. Agent faqat joriy versiyasi shunga teng bo'lsa qaytadi. Oddiy manifestda bo'sh.
- Manifest ham foydalanuvchi tomonidan imzolanadi: `... sign ... manifest.json > manifest.json.sig`. Claude uni ochiq kalit bilan tekshiradi.
- **Imzosiz yoki imzosi noto'g'ri manifest hech qachon tarqatilmaydi.** Agent ham uni o'rnatmaydi (`agent-xavfsizlik.md`, 4-bo'lim).
- Manifestdagi URL'lar faqat Release sahifasiga yoki agent config'idagi ruxsat etilgan hostga ishora qiladi.

## 5. Bosqichma-bosqich chiqarish

| Bosqich | `ulush` | Keyingi bosqichga o'tish sharti |
| --- | --- | --- |
| 1 | 5 | kamida 24 soat: yangilangan agentlar ulanib turibdi, xatolar va qayta tiklanishlar soni oshmagan |
| 2 | 25 | xuddi shu shart |
| 3 | 100 | — |

- Har bosqich — yangi imzolangan manifest, `ulush` va `raqam` (+1) o'zgaradi, `muddati` yangilanadi. Agent o'zini `hash(agent_id) % 100 < ulush` bo'yicha tanlaydi, shuning uchun 5% dagi agentlar 25% da ham qoladi.
- **To'xtatish:** `ulush: 0` bilan yangi manifest. **Orqaga qaytarish:** `rollback: true`, eski versiya va `dan_versiya` bilan alohida imzolangan manifest. Oddiy manifest versiyani pasaytira olmaydi. Ikkalasi ham yangi `raqam` oladi: eski to'xtatish yoki rollback manifestini qayta yuborib bo'lmaydi.
- Bosqichlar va kuzatuv natijalari `docs/CHANGELOG.md` dagi reliz yozuviga emas, `docs/DEPLOY.md` ning "Relizlar" bo'limiga yoziladi.

## 6. Agent kodidagi shartlar (relizdan oldin tekshiriladi)

| ID | Shart | Yo'q bo'lsa |
| --- | --- | --- |
| R-01 | Manifest va binar imzosi `crypto/ed25519` bilan tekshiriladi, ochiq kalit binarda yoki root'ga tegishli config'da | 🔴 reliz to'xtatiladi |
| R-02 | Versiya pasaymaydi, faqat imzolangan `rollback` manifesti (`dan_versiya` joriy versiyaga teng) bundan mustasno. `raqam` oxirgi qabul qilingandan katta, `muddati` o'tmagan | 🔴 |
| R-03 | SHA-256 solishtiriladi, almashtirish atomik, eski binar qoladi, ishga tushmasa qaytariladi | 🔴 |
| R-04 | `ulush` bo'yicha tanlash `agent_id` dan deterministik | 🟡 |
| R-05 | Imzosiz va buzilgan manifest uchun testlar bor, replay testi ham: eski `raqam` li yoki muddati o'tgan imzolangan manifest rad etiladi | 🟡 |
