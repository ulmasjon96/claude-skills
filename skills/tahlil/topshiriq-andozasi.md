# `tekshiruvchi` topshirig'i andozasi

Har bir qism uchun shu matn to'ldirilib yuboriladi.

```text
Loyiha: <nom>, turi: <sayt | tg-bot | web-app | node | go | monorepo | aralash>. Qism: <raqam> · <nom yoki modul> <(i/n), modul bir nechta qismga bo'linsa>.

Quyidagi fayllarning har birini birinchi qatoridan oxirgi qatorigacha o'qi.
2000 qatordan uzun faylni Read'ning offset va limit parametrlari bilan bo'laklab o'qi
(masalan 1–1500, 1501–3000 ...), oxirgi bo'lakkacha. Qisqartirilgan natija bilan qoniqma.

Fayllar (qavsda qatorlar soni, wc -l):
- backend/app/main.py (120)
- backend/app/api/v1/users.py (340)

Avtomatik tekshiruvlardan shu fayllarga tegishlisi:
<ruff yoki flake8, mypy yoki pyright, eslint, tsc, go vet va go build, pytest va php -l natijalaridan shu fayllarning qatorlari, yoki "yo'q">

Loyiha konteksti: <stek, auth usuli, i18n tizimi, baza; 1–2 jumla>.
Profil: <yo'q | multi-tenant: tenant `<Model>`, ajratish ustuni `<ustun>`, egasi zanjiri `<jadval → ... → tenant>`, RLS <ha | yo'q>>.
<Multi-tenant bo'lsa: multi-tenant.md 9-bo'limidagi MT-01…MT-11 jadvali shu yerga to'liq ko'chiriladi.>
Ustuvor (yaqinda qo'shilgan kirish nuqtalari, X-27): <`fayl:qator` — kirish nuqtasi — commit — 🤖 | "yo'q">. Har biri uchun huquq, egasi va validatsiyani alohida tekshir va natijani topilmada yoz.

Javob boshida `## O'qilgan fayllar` ro'yxati bo'lsin. To'liq o'qilgan fayl uchun:
`- [x] <yo'l> (<oxirgi o'qilgan qator>/<jami>)`.
Oxirigacha o'qilmagan fayl uchun:
`- [ ] <yo'l> (<o'qilgan>/<jami>): <sabab>`.
Keyin topilmalarni javob formati bo'yicha yoz.
<Faqat Explore uchun (tekshiruvchi bo'lmasa): ~/.claude/agents/tekshiruvchi.md ning "Ish tartibi", "Nimani tekshirasan", "Darajalar", "Qat'iy qoidalar" va "Javob formati" bo'limlari shu yerga to'liq ko'chiriladi. "## O'qilgan fayllar" va "## Ustuvor kirish nuqtalari" namunalari "Javob formati" ichida.>
```

## Qoidalar

- **Hajm:** bitta topshiriqda ~3000 qatorgacha. Katta fayl alohida topshiriq bo'ladi. 150+ faylli loyihada bitta topshiriqda faqat bitta modulning fayllari bo'ladi ([qamrov.md](qamrov.md), 3-bo'lim).
- **Qayta yuborish:** faqat yetishmagan fayllar yuboriladi, "oldingi urinishda <N>-qatorgacha o'qilgan, davom ettir" degan izoh bilan.
- **Explore fallback:** `Explore` subagent'ida `tekshiruvchi` tizim prompti yo'q: u 🔴/🟡/🟢 darajalarini, `Ishonch` maydonini va `## O'qilgan fayllar` formatini bilmaydi. Shuning uchun andozadagi oxirgi qatorda aytilgan bo'limlar topshiriqqa to'liq ko'chiriladi, aks holda 5–6-qadamlar (qamrov va birlashtirish) ishlamaydi.
- **Kontekst:** loyihaning umumiy ma'lumoti (stek, auth, i18n, profil) har bir topshiriqda qisqa beriladi, chunki subagent suhbat tarixini ko'rmaydi. MT jadvali ham to'liq beriladi: subagent `~/.claude/umumiy/` ni o'qimaydi.
