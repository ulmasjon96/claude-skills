---
name: tezlik
description: Sekin joylarni topadi va tuzatadi - N+1 so'rovlar, indeks yo'qligi, katta javoblar, async ichida sinxron chaqiruvlar va frontend bundle hajmi. Avval o'lchaydi, sababni dalil bilan topadi, tuzatgach qayta o'lchaydi va OLDIN va KEYIN jadvalini beradi. O'lchovsiz, taxmin bilan tuzatmaydi. Qachon: sahifa, endpoint yoki bot javobi sekinlashganda yoki topshirishdan oldin.
argument-hint: "[sahifa, endpoint, handler yoki qism]"
disable-model-invocation: true
allowed-tools: Read(~/.claude/umumiy/**) Bash(git status *) Bash(git diff *) Bash(git log *) Bash(git branch *) Bash(git switch *) Bash(git add *) Bash(git commit *) Bash(git rev-parse *) Bash(git grep *) Bash(git restore *)
---

# /tezlik — o'lchov bilan tezlashtirish

Qamrov: $ARGUMENTS

Qoidalar `~/.claude/umumiy/` da:
- `ish-tartibi.md`: branch, commit, vositalar, hisobot;
- `testlar.md`: so'rovlar sonini tekshirish (6-bo'lim);
- `postgres.md`: indeks migratsiyasi xavflari.

O'lchash usullari: [olchov.md](olchov.md). Sekinlik sabablari va tuzatishlar: [naqshlar.md](naqshlar.md).

**Asosiy qoida: o'lchovsiz tuzatilmaydi.** Har bir o'zgarishdan oldin va keyin raqam bo'ladi. Raqam yaxshilanmasa, o'zgarish bekor qilinadi.

## 1. Muammo

Noaniq bo'lsa, so'raladi:
- qaysi sahifa, endpoint yoki bot handler sekin;
- qanchalik sekin (foydalanuvchi ko'rgan vaqt) va qachondan beri;
- maqsad, masalan "javob 300 ms dan kam";
- qaysi muhitda: lokal yoki production. Production raqamlarini foydalanuvchi beradi, serverga ulanilmaydi.

## 2. Branch

`ish-tartibi.md`, 1-bo'lim. Nomi: `fix/tezlik-<joy>`.

## 3. OLDIN: o'lchov

- **Baza qayerda** (bazaga ulanadigan har amaldan oldin: test ma'lumot yaratish, `EXPLAIN ANALYZE`, indeks migratsiyasi, `downgrade`): `docker compose ps` va AskUserQuestion "`<ENV nomi>` lokal yoki dev bazaga qaraydimi?" (`/migratsiya`, 1-qadam). `.env` o'qilmaydi. Tasdiqsiz yoki production bo'lsa, faqat bazaga ulanmaydigan o'lchovlar (kod, so'rovlar ro'yxati, bundle).
- [olchov.md](olchov.md) bo'yicha: so'rovlar soni, javob vaqti va hajmi, `EXPLAIN`, profil, bundle hajmi.
- Sekinlik lokal ma'lumot kamligi sababli ko'rinmasa, test ma'lumot yaratish ruxsat bilan taklif qilinadi: lokal bazada, ko'rsatilgan hajmda.
- Har bir raqam jadvalga yoziladi: joy, metrika, qiymat, sharoit.

## 4. Sabab

- [naqshlar.md](naqshlar.md) dagi belgilar bo'yicha qidiriladi.
- Har bir topilma dalil bilan yoziladi: `fayl:qator`, so'rovlar ro'yxati yoki `EXPLAIN` chiqishi.
- Topilmalar jadvali: sabab, taklif, kutilgan ta'sir, xavf. AskUserQuestion (multiSelect) bilan qaysilarini tuzatish tanlanadi. Bir savolda 2–4 variant bo'ladi. Topilmalar ta'siri kattasidan tartiblanadi: 2–4 topilma bitta savolda; ko'p bo'lsa, savollar soni `ceil(n/4)` va topilmalar ularga teng bo'linadi (5 → 3+2, 9 → 3+3+3), shunda savolda bitta variant qolmaydi. Bir chaqiruvda ko'pi bilan 4 savol (16 topilma), qolgan raqamlar "Other" orqali yoziladi. Bitta topilma bo'lsa, variantlar "Tuzat" va "Tuzatma".

## 5. Tuzatish: birma-bir

Har bir tanlangan topilma uchun:

1. Minimal tuzatish (`naqshlar.md` dagi yechim). Yangi kutubxona yoki kesh faqat ruxsat bilan. Indeks bo'lsa, migratsiya shu qadamda loyiha vositasi bilan yaratiladi va tasdiqlangan lokal bazaga ruxsat bilan qo'llanadi (`upgrade`): KEYIN o'lchovi indeks bilan olinadi.
2. Regression test: so'rovlar soni chegarasi yoki boshqa o'lchanadigan shart (`testlar.md`, 6-bo'lim).
3. To'liq testlar va lint.
4. **KEYIN o'lchov**, OLDIN bilan bir xil sharoitda. Yaxshilanmasa, faqat shu topilma bekor qilinadi va hisobotga yoziladi:
   - indeks migratsiyasi lokal bazaga qo'llangan bo'lsa, avval ruxsat bilan `downgrade`;
   - o'zgargan fayllar `git restore --worktree <fayllar>`: oldingi tuzatishlar stage qilingan (6-qadam), ular saqlanadi;
   - shu topilmada yaratilgan yangi fayllar (regression test, migratsiya) `git restore` bilan o'chmaydi: ro'yxati va o'chirish buyrug'i (`rm <fayl>`) foydalanuvchiga beriladi. Aks holda tuzatishsiz qolgan test keyingi topilmani yiqitadi.
5. Indeks qo'shilgan bo'lsa, production uchun `/migratsiya` taklif qilinadi: katta jadvalda `CONCURRENTLY` va bloklanish xavfi.
6. Tuzatish fayllari (test va migratsiya bilan) `git add <fayllar>` bilan stage qilinadi, keyin commit ruxsat bilan: `perf(<qamrov>): <joy> tezlashtirildi` (`git.md`, 2-bo'lim). Commit rad etilsa ham stage qoladi, keyingi topilmadagi `git restore` uni o'chirmaydi.

## 6. Yakunlash

- **`docs/CHANGELOG.md`:** `### O'zgardi` ostida, raqamlar bilan.
- **`docs/HOLAT.md`:** tuzatilmagan topilmalar "Ma'lum muammolar" ga yoziladi.

## Misol

```text
/tezlik /api/v1/orders ro'yxati 3 soniya ochiladi
/tezlik frontend bundle hajmi
```

## Hisobot

`ish-tartibi.md`, 4-bo'lim. Qo'shimcha:
- OLDIN va KEYIN jadvali (`olchov.md`, 7-bo'lim);
- bekor qilingan urinishlar va sababi;
- production'da natijani tekshirish qadamlari (`docs/DEPLOY.md` bo'yicha, foydalanuvchi bajaradi).
