---
name: refaktor
description: Kodning xulqini o'zgartirmasdan uni yaxshilaydi. Avval testlar ishga tushiriladi va qoplanmagan joyga xulqni qotiruvchi test yoziladi. Keyin kichik qadamlar bilan o'zgartiriladi, har qadamdan keyin testlar o'tishi kerak. Oxirida OLDIN va KEYIN jadvali beriladi. API kontrakti, ommaviy interfeys va baza sxemasi o'zgarmaydi. Qachon: kod chalkash, takrorlangan yoki testlab bo'lmaydigan bo'lsa, katta funksiya qo'shishdan oldin.
argument-hint: "<nima va nega, masalan: services/order.py dagi takrorlanish>"
disable-model-invocation: true
allowed-tools: Read(~/.claude/umumiy/**) Bash(git status *) Bash(git diff *) Bash(git log *) Bash(git branch *) Bash(git switch *) Bash(git add *) Bash(git commit *) Bash(git rev-parse *) Bash(git grep *) Bash(git restore *)
---

# /refaktor — xulqni o'zgartirmasdan yaxshilash

Vazifa: $ARGUMENTS

Qoidalar `~/.claude/umumiy/` da:
- `ish-tartibi.md`: branch, commit, vositalar, hisobot;
- `testlar.md`: xulqni qotiruvchi test (4-bo'lim);
- `project-map.md`: o'zgarmas kontrakt.

Qadamlar katalogi, taqiqlar va metrikalar: [qadamlar.md](qadamlar.md).

## 1. Maqsad va qamrov

- Nima va nega o'zgaradi: o'qilishi qiyin, takrorlangan, testlab bo'lmaydi yoki yangi funksiyaga tayyorlash. Noaniq bo'lsa, so'raladi.
- Qamrov fayllar ro'yxati bilan aniqlanadi. 3 tadan ortiq fayl bo'lsa, plan mode'da reja tuziladi.
- **Tegilmaydigan narsalar** (`docs/PROJECT_MAP.md`, "O'zgarmas kontrakt"):
  - API va javob maydonlari;
  - bot buyruqlari, `callback_data`, FSM holatlari;
  - baza sxemasi va muhit o'zgaruvchilari nomlari;
  - boshqa modullar import qiladigan ommaviy funksiyalar.
  Ulardan birini o'zgartirish kerak bo'lsa, bu alohida vazifa bo'ladi.

## 2. Branch

`ish-tartibi.md`, 1-bo'lim. Nomi: `refactor/<nom>` (`git.md`, 1-bo'lim).

## 3. OLDIN: o'lchov

- [qadamlar.md](qadamlar.md), 3-bo'lim: qatorlar, eng uzun funksiya, murakkablik, takrorlanish, lint, testlar.
- Natija jadvalning OLDIN ustuniga yoziladi.

## 4. Testlar: xavfsizlik to'ri

- Test bazasi ajratilgani tekshiriladi (`testlar.md`, 6-bo'lim), keyin to'liq testlar ishga tushiriladi. **Yiqilayotgan test bo'lsa, to'xtaladi.** Refaktor faqat yashil holatdan boshlanadi.
- Qamrovdagi kod testlar bilan qoplanganmi, tekshiriladi: coverage bo'lsa u bilan, bo'lmasa `git grep`.
- Qoplanmagan xulq uchun xulqni qotiruvchi testlar yoziladi (`testlar.md`, 4-bo'lim). Ular o'tishi kerak.
- Bu testlar ruxsat bilan alohida commit qilinadi: `test(<qamrov>): refaktordan oldin xulqni qotiruvchi testlar`.

## 5. Kichik qadamlar

- Qadamlar rejasi [qadamlar.md](qadamlar.md) katalogidan tuziladi va ko'rsatiladi. AskUserQuestion bilan so'raladi: "Har qadamni alohida commit qilaymi?" yoki "Oxirida bitta commit".
- Har bir qadam:
  1. bitta turdagi o'zgarish qilinadi;
  2. testlar va lint ishga tushiriladi;
  3. o'tsa, qadam fayllari `git add <fayllar>` bilan stage qilinadi: stage "oxirgi yashil holat" bo'ladi. Tanlangan bo'lsa, commit `refactor(<qamrov>): <qadam>`. Keyin keyingi qadamga o'tiladi;
  4. yiqilsa, faqat shu qadam bekor qilinadi: `git restore --worktree <fayllar>` ishchi daraxtni oxirgi stage qilingan holatga qaytaradi, oldingi qadamlar saqlanadi. Shu qadamda yaratilgan yangi fayllar `git restore` bilan o'chmaydi: ularning ro'yxati va o'chirish buyrug'i (`rm <fayl>`) foydalanuvchiga beriladi. Keyin kichikroq qadam bilan qayta uriniladi, sabab hisobotga yoziladi.
- Test assert'lari o'zgartirilmaydi. Faqat import yo'li kabi mexanik moslashtirish mumkin.
- Ishlash davomida bug topilsa, u tuzatilmaydi. U yozib qo'yiladi va `/xato` taklif qilinadi.

## 6. KEYIN: o'lchov

- OLDIN bilan bir xil metrikalar o'lchanadi va jadval to'ldiriladi.
- Testlar natijasi OLDIN bilan bir xil bo'lishi kerak. Qo'shimcha faqat yangi testlar bo'lishi mumkin.

## 7. Yakunlash

- **`docs/CHANGELOG.md`:** `### O'zgardi` ostida "ichki tuzilma, xulq o'zgarmagan".
- **`docs/PROJECT_MAP.md`** (fayl yoki funksiya yo'llari o'zgarsa) va **`docs/ARXITEKTURA.md`** (tuzilma o'zgarsa) joyida yangilanadi.
- Commit ruxsat bilan.

## Misol

```text
/refaktor services/order.py: chegirma hisobi uch joyda takrorlangan
/refaktor bot/handlers/payment.py ni testlab bo'ladigan qilish
```

## Hisobot

`ish-tartibi.md`, 4-bo'lim. Qo'shimcha:
- OLDIN va KEYIN jadvali (`qadamlar.md`, 4-bo'lim);
- bajarilgan va bekor qilingan qadamlar;
- topilgan, lekin tuzatilmagan xatolar va ular uchun `/xato` buyruqlari.
