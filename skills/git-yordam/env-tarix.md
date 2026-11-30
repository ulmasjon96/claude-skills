# Tasodifan commit qilingan `.env` yoki kalit

Rasmiy manbalar (har gal qayta o'qiladi):
- GitHub, "Removing sensitive data from a repository": https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository
- git-filter-repo: https://github.com/newren/git-filter-repo

`.env` qiymatlari o'qilmaydi va chatga chiqarilmaydi. Faqat o'zgaruvchi nomlari ishlatiladi: `.env.example` dan yoki `git show --stat` dagi fayl nomidan.

**Taqiq:** `.env` li commit uchun yalang `git show <hash>`, `git log -p` va `git diff <a> <b>` ishlatilmaydi. Hash ma'lum bo'lgach, buyruqda `.env` nomi bo'lmaydi va hook bloklamaydi, lekin chiqishda qiymatlar ko'rinadi. Faqat `--stat` va `--name-only`.

## 1. Avval kalitlarni almashtirish

GitHub hujjati ham shundan boshlaydi: birinchi qadam — kalitni bekor qilish yoki almashtirish (revoke, rotate). Tarix tozalangandan keyin ham kalit allaqachon kimdadir nusxalangan bo'lishi mumkin.

1. Qaysi commit'larda bo'lganini aniqlash: `git log --all --format='%h %ad %an' --date=short -- .env '*/.env' '.env.*' '*/.env.*' '*.env' ':!*.env.example'`. Ichki papkadagi `backend/.env.local` va `prod.env` ham topiladi, `.env.example` esa chiqariladi.
2. Push qilinganmi (`git branch -r --contains <hash>`) va repo ochiqmi: bu xavf darajasini belgilaydi.
3. O'zgaruvchilar ro'yxati beriladi. Har birini qanday almashtirish kerakligi xizmatga qarab aytiladi:
   - Telegram bot tokeni: BotFather;
   - baza paroli: `ALTER ROLE` va `.env`;
   - to'lov va API kalitlari: provayder kabineti;
   - Django `SECRET_KEY`: almashtirilsa, foydalanuvchi sessiyalari bekor bo'ladi.
4. Yangi qiymatlarni foydalanuvchi `.env` ga va serverga o'zi yozadi. Production'dagi almashtirish buyruqlari `~/.claude/umumiy/prod.md` bo'yicha tayyorlanadi.

## 2. Takrorlanmasligi uchun

1. `.gitignore` ga `.env`, `.env.*`, `*.env` va `!.env.example` qo'shiladi (ruxsat bilan): `*.env` `prod.env` kabi nomlarni ham qamraydi. Tekshiruv: 1-bo'limda topilgan har fayl uchun `git check-ignore -q --no-index <fayl>` 0 qaytarishi (ignore), `.env.example` uchun esa 1 qaytarishi (ignore emas) kerak. Natija faqat `-q` kodidan olinadi. `git check-ignore -v --no-index <fayl>` faqat mos kelgan qoidani ko'rsatadi: `.env.example` uchun u `!.env.example` inkor qoidasini chiqarib 0 qaytaradi (`~/.claude/umumiy/git.md`, 8-bo'lim).
2. Fayllarni git kuzatuvidan chiqarish. Hozir kuzatilayotganlari: `git ls-files -- .env '*/.env' '.env.*' '*/.env.*' '*.env' ':!*.env.example'`. Har biri uchun `git rm --cached <fayl>`, masalan `git rm --cached .env backend/.env.local`. `pre-himoya` bu buyruqni bloklamaydi: u faylni faqat indeksdan chiqaradi va mazmunini o'qimaydi. Shuning uchun Claude uni ruxsat bilan bajaradi. Fayl diskda qoladi.
3. Commit (ruxsat bilan): `chore: .env git kuzatuvidan chiqarildi`.
4. Loyihada git pre-commit hook yo'q bo'lsa, o'rnatish taklif qilinadi: claude-tizim `README.md`, 3.4-bo'lim.
5. **Push qilinmagan bo'lsa** (1-bo'lim, 2-band: `.env` li commit hech bir remote branch'da yo'q), 3-banddagi oddiy commit yetmaydi: keyingi push `.env` li eski commit'ni ham remote'ga yuboradi. Push'dan oldin lokal tarix tozalanadi, buyruqlarni foydalanuvchi bajaradi (Claude ularni `holatlar.md` dagi jadvaldan emas, shu banddan beradi):
   - `.env` faqat oxirgi commit'da bo'lsa: 2-banddan keyin `git commit --amend --no-edit`;
   - chuqurroq bo'lsa: `git rebase -i <hash>~1`, `.env` li commit `edit` qilinadi, unda `git rm --cached <fayl>` va `git commit --amend --no-edit`, keyin `git rebase --continue`;
   - tekshiruv: `git log --branches --oneline -- .env '*/.env' '.env.*' '*/.env.*' '*.env' ':!*.env.example'` bo'sh chiqishi kerak, shundan keyingina push;
   - kalit lokal tarixda bo'lgan: 1-bo'lim baribir bajariladi (xavf past, lekin nol emas).

## 3. Tarixni tozalash

Kalitlar almashtirilgan bo'lsa, bu qadam qo'shimcha himoya. Repo ochiq bo'lsa yoki mijozga topshiriladigan bo'lsa, u tavsiya qilinadi. Qadamlar GitHub hujjatidan har gal qayta o'qiladi. Quyidagi tartib — skelet:

1. **Vosita.** `git filter-repo --version`. GitHub hujjatiga ko'ra, `--sensitive-data-removal` bayrog'i bor versiya kerak. O'rnatish usuli git-filter-repo README'sidan o'qiladi va ruxsat bilan bajariladi. Vosita bitta skript fayli bo'lib, uni `PATH` ga qo'yish ham mumkin.
2. **To'liq zaxira:** `git clone --mirror <remote> ../<loyiha>-zaxira-<YYYYMMDD>.git`. Bu barcha branch va teglarning nusxasi.
3. **Yangi klon `--mirror` bilan:** `git clone --mirror <remote> ../<loyiha>-tozalash.git`. git-filter-repo yangi klonda ishlaydi, eski klonda to'xtaydi. 6-qadamdagi `git push --mirror` faqat `--mirror` yoki `--bare` klondan beriladi: oddiy klonda u remote'dagi, mahalliy ref'da yo'q branch'larni o'chiradi va remote'da `refs/remotes/*` yaratishi mumkin. GitHub hujjatidagi klonlash usuli boshqacha bo'lsa, bu farq foydalanuvchiga aytiladi.
4. **Qayta yozish: foydalanuvchi o'zi bajaradi**, yangi klonda: `git filter-repo --sensitive-data-removal --invert-paths --path .env`. Har bir maxfiy fayl uchun alohida `--path` beriladi. `pre-himoya` `git filter-repo` ni (`--version` dan tashqari) Claude uchun bloklaydi, shuning uchun buyruq tayyor holda beriladi. Ruxsat savolida javob faqat "Buyruqlarni o'zim bajaraman" yoki "To'xta".
5. **Tekshiruv** (mirror klonda, `-C ../<loyiha>-tozalash.git`):
   - 1-bo'lim, 1-banddagi to'liq pathspec bilan `git -C ../<loyiha>-tozalash.git log --all --oneline -- .env '*/.env' '.env.*' '*/.env.*' '*.env' ':!*.env.example'` bo'sh chiqishi kerak: faqat `-- .env` ildizdagi faylni ko'radi, `backend/.env.local` va `prod.env` ni emas;
   - `maxfiy-tekshir.py` bare mirror'da ishlamaydi (ishchi daraxt yo'q, `--hammasi` esa tarixni ko'rmaydi). Tarix tekshiruvi 9-qadamdagi yangi oddiy klonda: `python3 ~/.claude/hooks/maxfiy-tekshir.py --tarix` kod 0 berishi kerak.
6. **⚠️ Force push faqat foydalanuvchiga beriladi.** Push'dan oldin ref'lar zaxira bilan solishtiriladi: `diff <(git -C ../<loyiha>-zaxira-<YYYYMMDD>.git for-each-ref --format='%(refname)') <(git -C ../<loyiha>-tozalash.git for-each-ref --format='%(refname)')`. Farq bo'lmasligi kerak: aks holda push qaysidir branch yoki tegni o'chiradi yoki ortiqcha ref qo'shadi. Buyruq tozalash klonida, GitHub hujjatidagidek: `git push --force --mirror origin`. Oqibatlari aytiladi:
   - remote'dagi barcha branch'lar qayta yoziladi;
   - GitHub `refs/pull/*` ni yangilashni rad etadi (`deny updating a hidden ref`): bu xatolar kutilgan, qolgan ref'lar push qilinadi;
   - branch himoyasi (rulesets) force push'ni bloklasa, foydalanuvchi uni vaqtincha o'chiradi va keyin qayta yoqadi.
7. **GitHub'dagi qoldiqlar.** Eski commit'lar cache'dagi sahifalarda va PR'lar orqali ochilishi mumkin. Ularni o'chirish uchun GitHub Support'ga murojaat qilinadi. Bu GitHub hujjatida yozilgan.
8. **Hamkorlar.** GitHub hujjatiga ko'ra, ular eski tarixdan ochilgan branch'larni merge emas, rebase qilishi yoki qayta klonlashi kerak.
9. **O'z ishchi papkangiz** ham qayta klonlanadi, lekin eski papkada faqat unda bor narsalar qoladi. Shuning uchun:
   - eski papka o'chirilmaydi, nomi o'zgartiriladi: `mv <loyiha> <loyiha>-eski`, keyin yangi klon;
   - git pre-commit hook `.git/hooks/` da turadi va klonga o'tmaydi: yangi klonda claude-tizim `README.md`, 3.4-bo'lim bo'yicha qayta o'rnatiladi. `.git/info/exclude` va lokal sozlamalar (`git config --local --list`: `user.email`, `tizim.formatter`) ham ko'chiriladi, sozlamalarni foydalanuvchi o'zi qo'yadi;
   - yangi klonga ko'chiriladi: yangi kalitli `.env` va boshqa ignore qilingan kerakli fayllar (`git status --ignored`), faqat mahalliy branch'lar (`git branch -vv` da remote'siz yoki `ahead`), stash'lar (`git stash list`, har biri `git stash branch <nom> stash@{N}` bilan branch qilinadi) va commit qilinmagan ish;
   - eski tarixdagi commit'lar yangi klonga `git format-patch` va `git am` yoki `cherry-pick` bilan o'tkaziladi. `.env` ni o'z ichiga olgan commit ko'chirilmaydi;
   - eski papka hammasi ko'chirilgach ham bir muddat saqlanadi, keyin foydalanuvchi uni o'zi o'chiradi.
