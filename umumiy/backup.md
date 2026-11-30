# Backup: shifrlangan, boshqa joyda, sinovdan o'tgan

Skill'lar shu qoidalarga tayanadi: `/backup`, `/deploy`, `/topshir`, `/monitoring`, `/hodisa`. Qo'lda dump va migratsiyadan oldingi lokal backup: [postgres.md](postgres.md), 1–2-bo'limlar. Serverga ulanilmaydi: barcha server buyruqlarini foydalanuvchi o'zi bajaradi ([prod.md](prod.md), 1-bo'lim).

Asosiy qoida: tiklab bo'lmaydigan backup — backup emas. Shuning uchun backup shifrlanadi, server tashqarisida saqlanadi va muntazam ravishda lokal kompyuterda tiklab ko'riladi.

## 1. Nima saqlanadi

- **PostgreSQL:** `pg_dump -Fc` (siqilgan format, `pg_restore` bilan tanlab tiklash mumkin).
- **Media:** foydalanuvchilar yuklagan fayllar (bind mount papka yoki Docker volume).
- **`.env`:** avtomatik backup'ga standart holatda kirmaydi. U parol menejerida yoki alohida maxfiy joyda saqlanadi. Loyiha so'rasa, u ham shu ochiq kalit bilan shifrlangan holda qo'shiladi.
- **Manifest:** sana, kod versiyasi (`git rev-parse --short HEAD`), fayllar hajmi va SHA-256, jadvallar ro'yxati va ularning taxminiy qatorlar soni (`pg_stat_user_tables`), media fayllar soni. Manifest maxfiy emas, u tiklash sinovida solishtirish uchun kerak.

## 2. Shifrlash va kalitlar

- Backup **ochiq kalit** bilan shifrlanadi: age (`age -R <ochiq kalitlar fayli>`) yoki gpg (`--encrypt --recipient`). Variantlar: `~/.claude/skills/backup/variantlar.md`.
- **Maxfiy kalit serverda turmaydi.** Server faqat shifrlay oladi, ocha olmaydi. Server buzilsa ham, eski backup'lar ochilmaydi.
- **Maxfiy kalit egasida:** parol menejerida va bitta oflayn nusxada (flesh). Kalit yo'qolsa, backup'lar ham yo'qolgan hisoblanadi. Shuning uchun kalitlar fayliga ikki ochiq kalit yozilishi mumkin: egasi va zaxira kalit.
- **Kalit almashtirish:** yangi ochiq kalit kalitlar fayliga qo'shiladi, eskisi darhol olib tashlanadi: aks holda har yangi backup eski maxfiy kalit bilan ham ochiladi. Eski maxfiy kalit faqat eski backup'larni ochish uchun, eng eski backup saqlanib turgan muddatgacha saqlanadi. Kalit sizib chiqqani uchun almashtirilsa, eski kalit bilan shifrlangan backup'lar o'chiriladi yoki serverdan tashqarida yangi kalit bilan qayta shifrlanadi (`age -d -i <eski kalit> f.age | age -R <yangi kalitlar> > f.yangi.age`).
- Parol buyruqqa yozilmaydi. Docker'da `pg_dump` konteyner ichidagi muhit o'zgaruvchilari bilan ishlaydi.

## 3. Boshqa joyga nusxa va saqlash muddati

- **Kamida bitta nusxa server tashqarisida:** rclone orqali S3-mos bucket, boshqa server yoki bulut disk. Faqat serverda turgan backup server bilan birga yo'qoladi.
- **Kirish huquqi minimal:** tashqi joyga yozish kaliti faqat backup papkasiga. Iloji bo'lsa, server o'chira olmaydigan (faqat qo'shish, object lock yoki versiyalash) joy tanlanadi. Shunda buzilgan server backup'larni ham o'chira olmaydi.
- **Saqlash muddati** (standart, loyiha bilan kelishiladi):
  - lokal: 7 kun;
  - tashqi: kunlik 14 kun, haftalik 8 hafta, oylik 6 oy.
- Muddati o'tgani avtomatik o'chiriladi:
  - lokal: `find ... -mtime`;
  - tashqi: bucket lifecycle qoidasi. Qoida `kunlik/`, `haftalik/`, `oylik/` prefikslari bo'yicha yoziladi, versiyalangan bucket'da eski (noncurrent) versiyalar uchun ham. Server o'chira olmaydigan joyda serverdan o'chirish ishlamaydi;
  - skriptdagi `rclone delete --min-age` faqat `RCLONE_PRUNE=1` bilan va faqat o'chirish ruxsat etilgan joyda ishlatiladi. Uning xatosi backup'ni muvaffaqiyatsiz qilmaydi.
- Tashqi joy berilmasa, backup xato bilan tugaydi (B-03). Faqat lokal nusxa ataylab tanlansa, `BACKUP_FAQAT_LOKAL=1` va sababi `docs/DEPLOY.md` ga yoziladi.
- Tashqi joyga ko'chirilgach, faqat shu yangi nusxa papkasi `rclone check <lokal> <tashqi>/kunlik/<sana> --one-way` bilan solishtiriladi. Butun papkalar solishtirilmaydi: lokal va tashqi saqlash muddatlari har xil, ikki tomonlama `rclone check` doim farq ko'rsatadi.

## 4. Yaxlitlik

- Har fayl hajmi chegaradan katta (0 bayt yoki juda kichik — xato).
- `set -euo pipefail`: `pg_dump` yiqilsa, quvurdagi shifrlash muvaffaqiyatli tugagan bo'lsa ham skript shu joyda to'xtaydi. `pipefail` yolg'iz o'zi faqat quvur kodini o'zgartiradi: `set -e` siz keyingi qadamlar muvaffaqiyat deb davom etadi.
- SHA-256 manifestga yoziladi va tiklash sinovida tekshiriladi.
- Vaqtinchalik fayllar backup papkasining ichida yaratiladi va oxirida atomik `mv` qilinadi. Yarim yozilgan fayl tayyor backup sifatida qolmaydi.

## 5. Jadval va qulf

- systemd timer (`Persistent=true`: server o'chiq bo'lgan vaqtdagi ish keyin bajariladi) yoki cron.
- Bir vaqtda faqat bitta backup ishlaydi: `flock -n`.
- Vaqt server vaqtida: Toshkent vaqtiga moslash `~/.claude/skills/cron/variantlar.md`, 2-bo'lim (tizim cron) bo'yicha. Yuklama kam vaqt tanlanadi.
- Log journald'ga yoki loyiha log fayliga yoziladi: boshlanish, fayllar, hajm, davomiylik, tashqi nusxa natijasi. Maxfiy qiymat logga tushmaydi.

## 6. Kuzatuv

- **Muvaffaqiyat:** oxirida heartbeat URL'ga so'rov (uptime xizmatidagi "push" monitor). Belgilangan vaqtda so'rov kelmasa, xizmatning o'zi ogohlantiradi (`/monitoring`).
- **Xato:** Telegram alert boti orqali xabar (`~/.claude/skills/monitoring/telegram-xabar.md`). Token buyruq argumentida ko'rinmasligi uchun `curl -K -` orqali stdin'dan beriladi.
- Oxirgi muvaffaqiyatli backup vaqti backup papkasidagi faylga yoziladi.

## 7. Tiklash sinovi: faqat lokal

- Sinov **foydalanuvchining lokal kompyuterida**, production serverda emas. Production bazasi turgan konteynerda sinov bazasi yaratilmaydi.
- Maxfiy kalit faqat lokal kompyuterda bo'ladi, shuning uchun sinovni foydalanuvchi o'z terminalida ishga tushiradi. Claude kalitni o'qimaydi, faqat natijani tahlil qiladi.
- **Tartib** (`~/.claude/skills/backup/andozalar/tiklash-sinov.sh`):
  1. eng yangi nusxa tashqi joydan yuklanadi (serverdagisi emas: tashqi nusxa ham tekshirilsin);
  2. SHA-256 manifest bilan solishtiriladi;
  3. vaqtinchalik PostgreSQL konteyneri ishga tushadi, versiyasi production bilan bir xil;
  4. dump ochilib, to'g'ridan-to'g'ri `pg_restore` ga beriladi. Ochilgan dump diskda qolmaydi;
  5. jadvallar ro'yxati manifest bilan bir xil bo'lishi kerak, qatorlar soni manifestdagi taxminiy son bilan solishtiriladi;
  6. media arxivi ochilib, fayllar soni solishtiriladi;
  7. konteyner va vaqtinchalik fayllar o'chiriladi.
- **Chastota:** kamida oyda bir marta va har katta o'zgarishdan keyin (yangi jadval, yangi media papkasi). Oxirgi sinov sanasi va natijasi `docs/DEPLOY.md` ning "Backup" bo'limiga yoziladi.

## 8. Production'da tiklash

Bu sinov emas, hodisa: `/hodisa` va [postgres.md](postgres.md), 2-bo'lim. Avval tanlangan nusxa lokal kompyuterda 7-bo'lim bo'yicha tekshiriladi, keyin foydalanuvchi uni serverda o'zi tiklaydi: ilova to'xtatilgan holda, joriy holatning backup'i olingandan keyin.

## 9. Tekshiruvlar

| ID | Tekshiruv | Daraja |
| --- | --- | --- |
| B-01 | Avtomatik backup sozlanmagan | 🔴 |
| B-02 | Backup shifrlanmagan yoki maxfiy kalit serverda turadi | 🔴 |
| B-03 | Server tashqarisida nusxa yo'q | 🔴 |
| B-04 | Saqlash muddati yo'q (disk to'ladi) yoki kelishilganidan qisqa | 🟡 |
| B-05 | Media fayllar backup'ga kirmaydi | 🟡 |
| B-06 | Tiklash sinovi qilinmagan yoki 30 kundan eski | 🟡 |
| B-07 | Backup xatosi kuzatilmaydi: heartbeat ham, xato xabari ham yo'q | 🟡 |
| B-08 | Backup fayllari git'ga tushishi mumkin: `git check-ignore -q --no-index backups/x.dump` (`/backups/`), `*.dump`, `*.age`, `*.gpg` ignore qilinmaydi | 🟡 |
