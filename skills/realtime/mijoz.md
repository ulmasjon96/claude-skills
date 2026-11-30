# Realtime klient: qayta ulanish va holat

Rasmiy manba: https://developer.mozilla.org/en-US/docs/Web/API/WebSocket (`close` hodisasi, yopilish kodlari). Server kodlari va ularning ma'nosi: [server.md](server.md), 2-bo'lim.

## 1. Ulanish

- Ulanishdan oldin har safar yangi bir martalik tiket olinadi ([server.md](server.md), 2-bo'lim). Eski tiket qayta ishlatilmaydi.
- Manzil `wss://` bo'ladi, `http://` sahifada lokal ishlab chiqishdagina `ws://`.
- Ulanish bitta modul yoki hook'da turadi (React'da `useRealtime`). Komponentlar socket'ni o'zi ochmaydi.
- Komponent yoki sahifa yopilganda socket yopiladi: React'da `useEffect` tozalash funksiyasi bilan.

## 2. Qayta ulanish

| Holat | Xulq |
| --- | --- |
| Tarmoq uzildi, server qayta ishga tushdi, `1006` va boshqa kodlar | Eksponensial kutish va jitter: `min(30 s, 1 s · 2^n) · tasodifiy(0.5…1)` |
| Server `tayyor` xabarini yubordi | Hisoblagich `n` nolga qaytadi. `open` hodisasi yetmaydi: server tiketni `accept()` dan keyin tekshiradi, shuning uchun `4001` dan oldin ham `open` keladi |
| `4001` (tiket yo'q yoki eskirgan) | Yangi tiket olinadi va shu kutish bilan qayta ulaniladi. Tiket olinmasa (sessiya tugagan), login sahifasiga yuboriladi, cheksiz urinilmaydi |
| `4003` (ruxsat yo'q) yoki `1008` (protokol buzilishi) | Qayta ulanilmaydi, foydalanuvchiga xato ko'rsatiladi |
| Brauzer `online` hodisasi | Kutish to'xtatiladi va darhol ulaniladi |
| Foydalanuvchi sahifani yopdi yoki logout qildi | Qayta ulanish o'chiriladi |

## 3. Qayta ulangandan keyin

1. Kerakli xonalarga qayta obuna bo'linadi.
2. O'tkazib yuborilgan xabarlar REST orqali olinadi: `GET /api/...?since=<oxirgi id>`.
3. Bir xil `id` li xabar ikki marta ko'rsatilmaydi.

## 4. Interfeys

- **Holat ko'rsatkichi:** "Ulanmoqda…" va "Aloqa yo'q, qayta ulanmoqda" (i18n orqali, uz/ru/en).
- **Aloqa yo'qligida** realtime'ga bog'liq amallar bloklanadi yoki navbatga olinadi, foydalanuvchiga buni ko'rsatib.
- **Ma'lumot.** Realtime xabar keshdagi (`react-query` va boshqalar) ma'lumotni yangilaydi yoki uni qayta yuklashga majbur qiladi. Alohida nusxa saqlanmaydi.

## 5. Testlar (vitest)

`WebSocket` soxta sinf bilan almashtiriladi, vaqt soxtalashtiriladi. Tekshiriladi:
- kutish vaqti o'sadi va ulanishdan keyin nolga qaytadi;
- hisoblagich `open` da emas, `tayyor` xabarida nolga qaytadi;
- `4001` da yangi tiket kutish bilan olinadi, `4003` va `1008` da qayta ulanilmaydi;
- qayta obuna bo'linadi;
- xabarlar `id` bo'yicha takrorlanmaydi;
- unmount'da socket yopiladi.
