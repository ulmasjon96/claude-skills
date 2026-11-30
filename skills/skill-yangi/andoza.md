# Yangi skill andozasi

## 1. Frontmatter

```markdown
---
name: <nom>
description: <Nima qiladi: 1-3 jumla, asosiy natija birinchi>. <Nima qilmaydi, agar muhim bo'lsa>. Qachon: <qaysi vaziyatda chaqiriladi>.
argument-hint: "[<variant1> | <variant2>] [izoh]"
disable-model-invocation: true
allowed-tools: Read(~/.claude/umumiy/**) Bash(git status *) Bash(git diff *) Bash(git log *) Bash(git branch *) Bash(git switch *) Bash(git add *) Bash(git commit *) Bash(git rev-parse *)
---
```

**`allowed-tools` ni tanlash.** Ro'yxat ruxsat so'ramasdan bajariladigan buyruqlarni belgilaydi, shuning uchun u tor bo'ladi:

| Skill turi | Qo'shiladi | Qo'shilmaydi |
| --- | --- | --- |
| Faqat o'qiydi (`/davom`, `/log`) | o'qiydigan `git` buyruqlari, `disallowed-tools: Edit Write NotebookEdit` | `git add`, `git commit`, `git switch` |
| Kod yozadi | yuqoridagi namunadagi `git` to'plami | `git push`, `git reset`, `git rebase` |
| Tashqi API | `WebFetch(domain:<rasmiy domen>)`, har domen alohida | umumiy `WebFetch` |
| Skript bilan | `Bash(python3 ${CLAUDE_SKILL_DIR}/<skript>.py *)` | `Bash(python3 *)` |
| Boshqa skill fayllarini o'qiydi | `Read(~/.claude/skills/<nom>/**)` | `Read(~/.claude/**)` |

Xavfli buyruqlar (`reset --hard`, `push`, `rm`, serverga ulanish) `allowed-tools` ga hech qachon kiritilmaydi. Ular har safar ruxsat so'rab bajariladi yoki faqat foydalanuvchiga beriladi.

## 2. Tana

````markdown
# /<nom> — <qisqa sarlavha>

Argumentlar: $ARGUMENTS

Qoidalar `~/.claude/umumiy/` da:
- `ish-tartibi.md`: branch, commit, hisobot;
- `<boshqa umumiy fayl>`: <nima uchun>.

Tafsilotlar: [<yordamchi>.md](<yordamchi>.md).

## 1. <Loyihani o'qish yoki savollar>

## 2. <Asosiy qadamlar>

## 3. <Tekshiruv>

## Misol

```text
/<nom> <variant1> <izoh>
```

## Hisobot

`ish-tartibi.md`, 4-bo'lim. Qo'shimcha: <skill'ga xos bandlar>.
````

## 3. Yordamchi fayllar

- Har fayl bitta mavzu: `<mavzu>.md`. Ular `SKILL.md` yonida, bir darajada turadi. Andoza fayllar (`.yml`, `.conf`) `andozalar/` papkasida bo'lishi mumkin.
- `SKILL.md` har bir yordamchi faylga havola qiladi. Yordamchi fayl boshqa yordamchiga zanjir qilib yubormaydi.
- Bir nechta skill'ga kerak bo'lgan qoida `umumiy/` ga chiqariladi. Shu bilan birga, u ishlatiladigan skill'lar ro'yxati fayl boshida yangilanadi.
- Tashqi xizmat haqidagi fakt (endpoint, maydon, limit, versiya, narx) faylga yozilmaydi. Faylda faqat rasmiy manba URL'i va "nimani o'qish kerak" ro'yxati turadi.

## 4. Atamalar

Tizimdagi atamalar bir xil ishlatiladi:

| Atama | Ma'nosi |
| --- | --- |
| ruxsat bilan | AskUserQuestion orqali "Ha" javobidan keyin |
| rasmiy hujjat | xizmatning o'z sayti, WebFetch bilan o'qiladi |
| hisobot | `ish-tartibi.md` 4-bo'lim: nima o'zgardi, nimani tekshirish kerak, xavflar |
| taklif qiladi | skill boshqa skill'ni o'zi ishga tushirmaydi, buyruqni ko'rsatadi |
