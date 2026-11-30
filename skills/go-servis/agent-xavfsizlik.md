# Agent xavfsizligi

Agent mijoz serverida ishlaydi va markaziy serverdan buyruq oladi. Markaziy server buzilsa ham yoki tarmoqdagi kimdir aralashsa ham, agent faqat oldindan ruxsat berilgan, imzolangan va muddati o'tmagan amallarni bajarishi kerak. Bu fayldagi har bir band agentda majburiy.

## 1. Ulanish

- **Faqat chiquvchi ulanish:** agent markaziy serverga o'zi ulanadi (HTTPS long-poll yoki WebSocket). Agentda tashqariga ochiq port yo'q.
- **TLS:** sertifikat tekshiruvi doim yoqiq, `InsecureSkipVerify` yo'q. Kerak bo'lsa, server sertifikati yoki CA config'da qotiriladi (pinning).
- **Agent autentifikatsiyasi:** har agentning o'z tokeni (`.env`, systemd `EnvironmentFile`, fayl `600`) yoki mTLS sertifikati. Token logga tushmaydi.
- **Timeout'lar:** ulanish, o'qish va umumiy so'rov uchun. Javob hajmi cheklangan.

## 2. Amallar: faqat whitelist

- Amallar kodda yozilgan yopiq ro'yxat: nom → handler → argumentlar sxemasi. Ro'yxatda yo'q nom rad etiladi va loglanadi.
- **Ixtiyoriy shell yo'q:** `exec`, `run`, `shell` kabi umumiy amal bo'lmaydi. `sh -c`, `bash -c` ishlatilmaydi.
- **Tashqi dastur kerak bo'lsa:**
  - mutlaq yo'l bilan chaqiriladi (`/usr/bin/systemctl`), `PATH` dan qidirilmaydi;
  - argumentlar alohida beriladi (`exec.CommandContext(ctx, yol, arg1, arg2)`), satr yig'ilmaydi;
  - argument qiymatlari ham ro'yxatdan: masalan, qayta ishga tushirish mumkin bo'lgan servislar nomlari config'da;
  - timeout va chiqish hajmi chegarasi bor, natija qisqartirilib yuboriladi.
- **Argumentlar** qat'iy tekshiriladi: tur, uzunlik, regex, ruxsat etilgan qiymatlar.
- **Fayl yo'li** ruxsat etilgan papkaga nisbatan nisbiy yo'l sifatida qabul qilinadi va shu papka orqali ochiladi:
  - Go 1.24+ da `os.Root`: `root, err := os.OpenRoot(papka)`, keyin `root.Open(nisbiy)`. U `..` va papkadan tashqariga olib chiqadigan symlink'ni ochish paytida rad etadi, shuning uchun tekshiruv va ochish orasida poyga (TOCTOU) yo'q;
  - eski Go'da: `filepath.IsLocal(nisbiy)`, keyin `filepath.EvalSymlinks` natijasi uchun `filepath.Rel(papka, haqiqiy)` qayta tekshiriladi (`..` bilan boshlanmasligi kerak). Bu usulda poyga qoladi, shuning uchun Go 1.24+ ga o'tish afzal;
  - `strings.HasPrefix(filepath.Clean(p), papka)` ishlatilmaydi: `/var/lib/app` prefiksi `/var/lib/app-boshqa/...` ni ham o'tkazadi va symlink'ni ko'rmaydi.
- **Huquqlar:** agent root emas. Root talab qiladigan amal faqat polkit qoidasi bilan, aniq servis va amal uchun ruxsat etiladi. `sudo` ishlatilmaydi: unit'dagi `NoNewPrivileges=yes` va bo'sh `CapabilityBoundingSet=` ([andozalar/servis.service](andozalar/servis.service)) setuid `sudo` ni ishlamaydigan qiladi.

| Amal | Argumentlar | Tekshiruv | Bajaradi |
| --- | --- | --- | --- |
| `holat` | — | — | CPU, xotira, disk, servislar holati |
| `servis_qayta` | `servis` | `servis` config'dagi ro'yxatda | `/usr/bin/systemctl --no-ask-password restart <servis>` |

`servis_qayta` uchun polkit qoidasi. Uni foydalanuvchi serverda o'rnatadi (`docs/DEPLOY.md`), ro'yxat agent config'idagi ro'yxat bilan bir xil:

```javascript
// /etc/polkit-1/rules.d/50-<nom>.rules (egasi root, 644)
polkit.addRule(function (action, subject) {
    var servislar = ["<servis>.service"];
    if (action.id === "org.freedesktop.systemd1.manage-units" &&
        subject.user === "<nom>" &&
        servislar.indexOf(action.lookup("unit")) >= 0 &&
        action.lookup("verb") === "restart") {
        return polkit.Result.YES;
    }
});
```

- JavaScript qoidalarini polkit 0.106 va undan yangi versiyalar o'qiydi (`pkaction --version`). Eski 0.105 dagi `.pkla` fayllari ruxsatni servis nomi bo'yicha cheklay olmaydi: bunday serverda `servis_qayta` qo'shilmaydi va bu foydalanuvchiga aytiladi.
- Tekshirish: agent foydalanuvchisi nomidan ro'yxatdagi servis qayta ishga tushadi, boshqa servis va boshqa amal (`stop`) rad etiladi.

## 3. Imzolangan buyruqlar

- **Format:** buyruq tanasi (`agent_id`, `buyruq_id` — tasodifiy nonce, `amal`, `argumentlar`, `berilgan_vaqt`, `muddati`) bayt ko'rinishida va uning Ed25519 imzosi alohida maydonda keladi.
- **Tekshirish tartibi** (har biri o'tmasa, buyruq rad etiladi, sababi loglanadi va serverga "rad" javobi ketadi):
  1. imzo **xom baytlar** ustida `ed25519.Verify` bilan tekshiriladi, JSON parse'dan oldin;
  2. `agent_id` shu agentniki;
  3. `muddati` o'tmagan va `berilgan_vaqt` kelajakda emas (soat farqi uchun kichik bardosh, config'da);
  4. `buyruq_id` ilgari ko'rilmagan: ko'rilgan ID'lar muddati tugaguncha diskda saqlanadi (replay himoyasi);
  5. `amal` whitelist'da va argumentlar sxemaga mos.
- **Kalitlar:**
  - buyruq imzolash kaliti markaziy serverda (KMS yoki alohida xizmatda bo'lsa yaxshi), agentda faqat ochiq kalit;
  - ochiq kalit binarga build paytida yoziladi yoki config'da turadi (fayl root'ga tegishli, agentga faqat o'qish);
  - kalit almashtirish uchun agent bir vaqtda ikki ochiq kalitni qabul qila oladi (eski va yangi).
- Ed25519 standart kutubxonada: `crypto/ed25519`. Boshqa kutubxona kerak emas.

## 4. Imzolangan yangilanishlar

- **Manifest:** versiya, `raqam` (har yangi manifestda +1), `muddati`, rollback uchun `dan_versiya`, fayl URL'i, SHA-256 va Ed25519 imzo. Yangilanish kaliti buyruq kalitidan **alohida**, uning maxfiy qismi reliz qiluvchida (`/reliz`). Fayllar formati: `~/.claude/skills/reliz/imzo.md`, 2-bo'lim. Kalit, imzo va manifest uchun bir xil `cmd/imzo` vositasi: `~/.claude/skills/reliz/andozalar/imzo.go`.
- **Tekshirish tartibi:**
  1. manifest imzosi tekshiriladi;
  2. **replay himoyasi:** `raqam` agent diskda saqlagan oxirgi qabul qilingan raqamdan katta va `muddati` o'tmagan. Aks holda manifest rad etiladi. Shu bilan eski imzolangan `rollback` yoki `ulush: 0` manifestini qayta yuborib, agentni eski versiyaga qaytarib yoki yangilanishni muzlatib bo'lmaydi. Qabul qilingan `raqam` atomik yoziladi (vaqtinchalik fayl va `rename`);
  3. versiya joriydan katta (versiya pasaytirish hujumidan himoya). Orqaga qaytarish faqat alohida imzolangan "rollback" manifest bilan va faqat agentning joriy versiyasi manifestdagi `dan_versiya` ga teng bo'lsa;
  4. fayl vaqtinchalik joyga (binar bilan bir papkaga) yuklanadi, hajmi cheklangan, SHA-256 solishtiriladi;
  5. bajarish huquqi beriladi va yangi binar timeout bilan `--version` qilib ishga tushirib ko'riladi: u ishlamasa (boshqa arxitektura, buzilgan fayl), o'rnatilmaydi. Keyin u atomik `rename` bilan almashtiriladi, eski binar `<nom>.old` bo'lib qoladi;
  6. agent `StateDirectory` ga `yangilanish.json` (`versiya`, `urinish: 0`) ni atomik yozadi va `os.Exit(3)` bilan chiqadi. Unit'dagi `RestartForceExitStatus=3` uni qayta ishga tushiradi. 0 kodi yoki SIGTERM bilan chiqilsa, `Restart=on-failure` agentni qayta ishga tushirmaydi;
  7. **rollback'ni agentning o'zi qiladi.** `main` boshida, boshqa ishdan oldin `yangilanish.json` o'qiladi. U bo'lsa, `urinish` bittaga oshirilib atomik yoziladi. `urinish` 3 dan oshsa yoki yangi versiya belgilangan vaqtda serverga ulana olmasa, `<nom>.old` `rename` bilan joyiga qaytariladi, `yangilanish.json` o'chiriladi, hodisa loglanadi va agent yana `os.Exit(3)` bilan chiqadi. Serverga birinchi muvaffaqiyatli ulanishdan keyin `yangilanish.json` o'chiriladi;
  8. eski binar ham ishlamasa, unit'dagi `StartLimitIntervalSec` va `StartLimitBurst` cheksiz qayta ishga tushishni to'xtatadi: unit `failed` holatiga o'tadi va bu monitoringda ko'rinadi.
- **Imzosiz yoki imzosi noto'g'ri yangilanish hech qachon o'rnatilmaydi**: xato loglanadi, joriy versiya ishlashda davom etadi.
- **Bosqichma-bosqich:** manifestda ulush (masalan, 5% → 25% → 100%). Agent o'zini `hash(agent_id) % 100 < ulush` bo'yicha tanlaydi, shunda bir xil agentlar har safar bir xil guruhda bo'ladi.

## 5. Aloqa uzilganda xavfsiz xulq

- Yangi amal boshlanmaydi: amal faqat imzolangan va muddati o'tmagan buyruq bilan bajariladi.
- Joriy amal o'z timeout'i bilan tugaydi yoki bekor qilinadi. Yarim qolgan holat loglanadi.
- Faqat passiv ish davom etadi: lokal kuzatuv va metrikalarni hajmi cheklangan buferga yig'ish.
- Qayta ulanish eksponensial backoff va jitter bilan, eng uzun kutish chegaralangan.
- Ulanish tiklangach, agent avval holatini yuboradi. Uzilish paytida muddati o'tgan buyruqlar bajarilmaydi.
- Markaziy server javob bermasa, agent o'zicha "xavfsiz" deb hisoblangan biror amalni (masalan, servisni to'xtatish) qilmaydi. Bunday xulq faqat foydalanuvchi bilan kelishilib, config'da aniq yoziladi.

## 6. Serverdagi joylashuv

- Alohida tizim foydalanuvchisi (`useradd --system --no-create-home --shell /usr/sbin/nologin <nom>`).
- Binar `/opt/<nom>/` da. O'z-o'zini yangilasa, faqat shu papkaga yozish huquqi bor. Holat `/var/lib/<nom>` da (`StateDirectory`).
- Maxfiy qiymatlar `/etc/<nom>/env` da, `600`, egasi root. systemd `EnvironmentFile` orqali o'qiladi.
- Unit huquqlari: [andozalar/servis.service](andozalar/servis.service). O'rnatgandan keyin `systemd-analyze security <nom>` natijasi tekshiriladi.

## 7. Testlar

- Noto'g'ri imzo, boshqa kalit, o'zgartirilgan bayt → rad.
- Boshqa `agent_id`, muddati o'tgan, kelajakdagi vaqt, takroriy `buyruq_id` → rad.
- Whitelist'dan tashqari amal, ruxsatsiz argument (`../`, ro'yxatda yo'q servis nomi) → rad.
- Tashqi dastur faqat ro'yxatdagi yo'l va argumentlar bilan chaqiriladi (exec qatlami interfeys orqali soxtalashtiriladi).
- Yangilanish: imzosiz, noto'g'ri hash, eski versiya, `--version` ishlamaydigan binar → o'rnatilmaydi; to'g'ri manifest → atomik almashtirish va 3 kodi bilan chiqish.
- Rollback: `yangilanish.json` bor va `urinish` chegaradan oshgan → `<nom>.old` joyiga qaytadi va fayl o'chiriladi; serverga ulangach `yangilanish.json` o'chiriladi.
- Aloqa uzilganda yangi amal bajarilmaydi, qayta ulanishda muddati o'tgan buyruq rad etiladi.
- Token va kalitlar logga tushmaydi.
