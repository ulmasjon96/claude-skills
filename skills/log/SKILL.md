---
name: log
description: Siz joylagan log'ni tahlil qiladi - xatolarni imzo bo'yicha guruhlaydi, soni va vaqti bilan tartiblaydi, traceback va kod orqali sababini fayl:qator bilan topadi va har guruh uchun /xato buyrug'ini taklif qiladi. Maxfiy qiymatlarni *** bilan yashiradi. Faqat o'qiydi, serverga ulanmaydi. Qachon: production yoki lokal log'da xato ko'ringanda, mijoz muammo haqida yozganda.
argument-hint: "[log fayli yo'li yoki log matni]"
disable-model-invocation: true
disallowed-tools: Edit Write NotebookEdit
allowed-tools: Read(~/.claude/umumiy/**) Bash(git status *) Bash(git log *) Bash(git rev-parse *) Bash(git grep *) Bash(git blame *) Bash(python3 ~/.claude/hooks/maxfiy-tekshir.py *)
---

# /log — log tahlili

Log: $ARGUMENTS

Qoidalar `~/.claude/umumiy/` da:
- `prod.md`: serverga ulanilmaydi, maxfiylik (3-bo'lim);
- `ish-tartibi.md`: hisobot.

Log olish buyruqlari, formatlar va natija andozasi: [log-formati.md](log-formati.md).

**Bu skill faqat o'qiydi:**
- fayl yozilmaydi va o'zgarmaydi;
- `.env` o'qilmaydi;
- serverga ulanilmaydi.

## 1. Manba

- **Argument fayl yo'li bo'lsa,** fayl o'qiladi. Katta faylda avval oxiri o'qiladi, kerak bo'lsa bo'laklab. Fayl `python3 ~/.claude/hooks/maxfiy-tekshir.py <fayl>` bilan tekshiriladi: maxfiy qiymat bor qatorlar oldindan ma'lum bo'ladi. Chiqish kodi 2 bo'lsa (2 MB dan katta), fayl tekshirilmagan: `split -C 2M` bilan scratchpad'ga bo'lib, har bo'lak tekshiriladi.
- **Argument matn bo'lsa,** o'sha ishlatiladi.
- **Bo'sh bo'lsa,** log so'raladi va uni olish buyruqlari beriladi (`log-formati.md`, 1-bo'lim). Buyruqlarni foydalanuvchi serverda o'zi bajaradi.

## 2. Maxfiylik

- Javobga ko'chirilgan har bir qatorda maxfiy qiymat `***` bilan almashtiriladi: token, JWT, parol, `Authorization`, DB ulanish satri, bot token.
- Shaxsiy ma'lumot (telefon, karta, email) `prod.md`, 3-bo'lim bo'yicha qisman yashiriladi.
- Log'da maxfiy qiymat bo'lsa, bu alohida topilma sifatida aytiladi: kod uni logga yozmasligi kerak.

## 3. Ajratish va guruhlash

1. Format aniqlanadi (`log-formati.md`, 2-bo'lim). Har yozuvdan vaqt, daraja, servis, xabar va traceback ajratiladi.
2. Har bir xato **imzo** oladi: istisno turi va traceback'dagi oxirgi loyiha fayli (`fayl:funksiya`). Traceback yo'q bo'lsa, normalizatsiya qilingan xabar matni (`log-formati.md`, 4-bo'lim).
3. Har guruh uchun: soni, birinchi va oxirgi vaqt, daraja, bitta namuna (yashirilgan).
4. Tartib: avval `CRITICAL` va `ERROR`, keyin `WARNING`; daraja ichida soni bo'yicha. Vaqt Toshkent vaqtida ko'rsatiladi. Log boshqa mintaqada bo'lsa, bu aytiladi.

## 4. Sabab

- Traceback'dagi loyiha fayllari `fayl:qator` bo'yicha o'qiladi.
- Traceback yo'q bo'lsa, xabar matni `git grep -n` bilan qidiriladi.
- Xato qachon paydo bo'lgani `git log` va `git blame` bilan aniqlanadi. Birinchi xato vaqti oxirgi deploy yoki commit bilan solishtiriladi.
- Sabab dalil bilan yoziladi va "tasdiqlangan" yoki "gipoteza" deb belgilanadi.
- Serverdagi kod versiyasi noma'lum bo'lsa, bu aytiladi va tekshirish buyrug'i beriladi (`prod.md`, 2-bo'lim).

## 5. Keyingi qadam

- **Kod xatosi:** har guruh uchun tayyor `/xato <tavsif>` buyrug'i: joy, alomat, takrorlash sharti.
- **Infratuzilma muammosi** (disk to'lgan, xotira yetmadi, baza ulanmayapti, nginx 502, SSL muddati): `/hodisa` taklif qilinadi.
- Ko'p `WARNING` bo'lsa, ular alohida ro'yxatda beriladi, lekin ustuvorligi past bo'ladi.

## Misol

```text
/log ~/Downloads/backend-2026-11-23.log
/log
```

## Hisobot

Natija `log-formati.md`, 3-bo'limdagi andoza bo'yicha. Oxirida:
1. **Nima o'zgardi:** hech narsa (skill faqat o'qiydi).
2. **Nimani tekshirish kerak:** gipotezalarni tasdiqlash uchun qo'shimcha log yoki takrorlash qadamlari.
3. **Qanday xavflar bor:** davom etayotgan xatolar va ularning ta'siri, log'da ko'ringan maxfiy ma'lumot.
