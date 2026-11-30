---
name: xato
description: Bitta aniq xatoni tuzatadi. Avval uni yiqiladigan test bilan qayta hosil qiladi, asl sababini dalil bilan topadi, minimal tuzatish kiritadi va regression test qoldiradi. /tuzat dan farqi shuki, docs/AUDIT.md kerak emas va faqat bitta xato tuzatiladi. Qachon: foydalanuvchi aniq bug haqida xabar berganda (xato matni, log yoki takrorlash qadamlari bilan).
argument-hint: "<xato tavsifi, xato matni yoki qadamlar>"
disable-model-invocation: true
allowed-tools: Read(~/.claude/umumiy/**) Bash(git status *) Bash(git diff *) Bash(git log *) Bash(git branch *) Bash(git switch *) Bash(git add *) Bash(git commit *) Bash(git rev-parse *) Bash(git grep *) Bash(git blame *)
---

# /xato — bitta xatoni tuzatish

Xato: $ARGUMENTS

Qoidalar: `~/.claude/umumiy/ish-tartibi.md` (branch, commit, vositalar, hisobot). Loyiha xaritasi bor bo'lsa, `docs/PROJECT_MAP.md` dan foydalan.

**`/tuzat` dan farqi:** `/tuzat` `docs/AUDIT.md` dagi bir nechta topilmani guruh-guruh tuzatadi. `/xato` audit'siz, faqat foydalanuvchi aytgan **bitta** xatoni tuzatadi.

## 1. Ma'lumot

Quyidagilar kerak:
- kutilgan natija va haqiqiy natija;
- takrorlash qadamlari;
- xato matni yoki log;
- xato qayerda chiqadi (lokal yoki production) va qachondan beri.

Biror narsa yetishmasa, bitta xabarda so'ra. Production loglarini foydalanuvchi o'zi beradi: serverga ulanilmaydi.

## 2. Branch

`ish-tartibi.md`, 1-bo'lim. Nomi: `fix/<qisqa-nom>`.

## 3. Joyni topish

- Stack trace dagi `fayl:qator` dan boshla.
- `docs/PROJECT_MAP.md` va `git grep` bilan tegishli handler, endpoint yoki komponentni top.
- Xato qachondan beri borligini `git log -S "<kod parchasi>"` va `git blame` bilan aniqla.

## 4. Qayta hosil qilish

- Loyihaning test vositasi bilan xatoni takrorlaydigan test yoz. Birinchi ishga tushirishdan oldin test bazasi ajratilganini tekshir (`testlar.md`, 6-bo'lim). Uni ishga tushirib, **yiqilishini** ko'rsat, xato matni bilan.
- **`docs/TENANT.md` dagi T-ID bo'lsa,** test allaqachon bor: undagi `xfail(strict=True)` belgisini olib tashla va yiqilishini ko'rsat.
- Test yozib bo'lmasa (masalan, UI yoki tashqi xizmat), takrorlash skripti yoki aniq qo'lda bajariladigan qadamlarni yoz va sababini ayt.
- **Xato qayta hosil bo'lmasa,** to'xta. Gipotezalarni va yana qanday ma'lumot kerakligini ayt. Taxminga asoslangan tuzatish qilinmaydi.

## 5. Asl sabab

- Alomatdan sababgacha "nega?" zanjiri tuziladi, 3–5 qadam. Har bir qadam `fayl:qator` dalili bilan:

  ```text
  Alomat: /orders sahifasi 500 qaytaradi
  1. api/orders.py:42 — order.user.name: user None
  2. Nega None? services/order.py:18 — o'chirilgan foydalanuvchining buyurtmalari filtrlanmaydi
  3. Nega? migratsiya 0012 user_id ni ON DELETE SET NULL qilgan
  Asl sabab: services/order.py:18 — user_id NULL bo'lgan buyurtmalar hisobga olinmagan
  ```

- Asl sabab topilmaguncha tuzatish kiritilmaydi.

## 6. Minimal tuzatish

- Faqat asl sabab tuzatiladi. Refaktor, nomlarni o'zgartirish va aloqasiz formatlash qilinmaydi.
- Yangi kutubxona faqat ruxsat bilan qo'shiladi.
- To'g'ri tuzatish katta bo'lsa (3 tadan ortiq fayl yoki arxitektura o'zgarishi), to'xta va plan mode'ni taklif qil.

## 7. Tekshiruv

- Regression test endi **o'tadi**.
- To'liq testlar va lint ishga tushiriladi. Boshqa test yiqilsa, sababini tushuntir. Testni o'chirib yoki xatoni bostirib natijani "yashil" qilma.

## 8. O'xshash joylar

Shu xato naqshini `git grep` bilan boshqa joylarda ham qidir. Topilganlarni `fayl:qator` bilan ro'yxat qil, lekin tuzatma: ular alohida, ruxsat bilan tuzatiladi.

## 9. Yakunlash

- `docs/CHANGELOG.md` ga `### Tuzatildi` ostida yangi yozuv qo'shiladi.
- Xarita o'zgargan bo'lsa, `docs/PROJECT_MAP.md` yangilanadi.
- T-ID bo'lsa, `docs/TENANT.md` dagi `Holat` va "Tuzatishlar tarixi" yangilanadi (`~/.claude/skills/tenant-tekshir/tenant-formati.md`).
- Commit ruxsat bilan qilinadi: `fix(<qamrov>): <qisqa tavsif>`. Regression test va tuzatish bitta commit'da turadi.

## Misol

```text
/xato buyurtmalar sahifasi o'chirilgan foydalanuvchi bo'lsa 500 qaytaradi
```

## Hisobot

`ish-tartibi.md`, 4-bo'lim. Qo'shimcha:
- sabab zanjiri;
- regression test nomi va uning OLDIN (yiqildi) va KEYIN (o'tdi) natijasi;
- o'xshash joylar ro'yxati.
