# Xatolar haqida Telegram xabari

Rasmiy hujjat:
- `sendMessage`: https://core.telegram.org/bots/api#sendmessage
- cheklovlar: https://core.telegram.org/bots/faq

## 1. Sozlama

- `.env` da: `ALERT_BOT_TOKEN` (alohida bot tavsiya etiladi) va `ALERT_CHAT_ID` (admin chati yoki guruh). Backup xabarlari uchun ikkalasi `/etc/<loyiha>/backup.env` ga ham yoziladi: `backup.service` ilova `.env` ini o'qimaydi.
- Ikkalasi bo'sh bo'lsa, xabar yuborilmaydi va ilova odatdagidek ishlaydi.

## 2. Qanday ishlaydi

- Standart `logging` uchun `ERROR` darajasidagi handler yoziladi.
- Yuborish so'rovni sekinlatmasligi kerak: stdlib `QueueHandler` va `QueueListener` bilan alohida oqimda bajariladi. Async ilovada fon vazifasi ham bo'ladi.
- Yuborish `httpx` orqali `sendMessage` ga POST bilan, qisqa timeout bilan qilinadi.
- **Yuborish xatosi** faqat lokal logga yoziladi. U hech qachon istisno chiqarmaydi va qayta yuborish halqasiga tushmaydi.

## 3. Chastota chegarasi

- **Takrorni birlashtirish:** bir xil imzo (istisno turi va joy) 10 daqiqada bir marta yuboriladi. Keyingi xabarda "oxirgi 10 daqiqada N marta" deb yoziladi.
- **Telegram cheklovi:** bitta chatga sekundiga 1 xabardan, guruhga daqiqasiga 20 xabardan ko'p yuborilmaydi. 429 javobi kelsa, xabar tashlab yuboriladi.

## 4. Mazmun

```text
🔴 <loyiha> · <environment>
<istisno turi>: <qisqa xabar>
Joy: <fayl:qator>
Vaqt: <DD.MM.YYYY HH:MM> (Toshkent)
Takror: <N> marta / 10 daqiqa
```

- `parse_mode` ishlatilmaydi, oddiy matn yuboriladi. Shunda log matni belgilash (markup) sifatida o'qilmaydi.
- Hujjatga ko'ra matn chegarasi 4096 belgi. Xabar taxminan 3500 belgigacha qisqartiriladi.
- Maxfiy qiymat va shaxsiy ma'lumot yashiriladi (`~/.claude/umumiy/prod.md`, 3-bo'lim). Foydalanuvchi ismi va telefoni yuborilmaydi, faqat ichki ID.
- Traceback to'liq yuborilmaydi, faqat oxirgi loyiha qatori. To'liq traceback Sentry'da yoki logda qoladi.
