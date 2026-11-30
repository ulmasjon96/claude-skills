# claude-tizim boshqaruvi: tizim [holat|yangila|tekshir|zaxira|saqla "xabar"]
# saqla: stage qilingan o'zgarishlarni feature branch'da commit qiladi (push'siz), xabar majburiy.
# saqla, yangila va zaxira Claude ichida (CLAUDECODE) ishlamaydi, pre-himoya ham ularni bloklaydi.

# Git shaxsi: commit'lar shu email bilan qilinadi. `tizim tekshir`, `tizim holat` va SessionStart
# hook'i (hooks/git-shaxs.py) joriy repo'dagi `git config user.email` ni shu qiymat bilan solishtiradi.
# O'z git email'ingizni yozing (GitHub noreply tavsiya etiladi: <ID>+<login>@users.noreply.github.com).
# Bo'sh qolsa, email tekshirilmaydi (git-shaxs.py: "sozlanmagan").
TIZIM_GIT_EMAIL=""

# `tizim` har chaqirilganda shu faylni qayta o'qiydi: fayl yangilansa (`tizim yangila`, merge),
# ochiq terminalda `source ~/.zshrc` shart emas. O'qib bo'lmasa, xotiradagi eski nusxa ishlaydi.
# Test: test_tizim.py
tizim() {
  source "$(_tizim_papka)/tizim.sh" || echo "⚠️ tizim.sh qayta o'qilmadi, eski nusxa ishlaydi" >&2
  _tizim_bajar "$@"
}

# Repo papkasi: ~/.claude/hooks symlink'i (ornatish.sh ulaydi) ko'rsatgan joyning otasi, u bo'lmasa
# ~/projects/claude-skills. Repo ko'chirilsa, ornatish.sh qayta ishga tushirilgach `tizim` yangi
# joyda ishlaydi (README 6.2).
_tizim_papka() {
  local h
  h=$(readlink -f "$HOME/.claude/hooks" 2>/dev/null)
  if [ -n "$h" ] && [ -f "${h%/*}/tizim.sh" ]; then
    printf '%s\n' "${h%/*}"
  else
    printf '%s\n' "$HOME/projects/claude-skills"
  fi
}

_tizim_bajar() {
  local T
  T=$(_tizim_papka)
  case "$1" in
    ""|holat)
      git -C "$T" status -sb
      # Faqat SKILL.md li papkalar va nishoni bor symlink'lar (uzilgan link sanalmaydi).
      echo "Repo'dagi skill'lar: $(find "$T/skills" -mindepth 2 -maxdepth 2 -name SKILL.md 2>/dev/null | wc -l)"
      echo "Ulangan symlink'lar: $(find ~/.claude/skills -mindepth 1 -maxdepth 1 -type l -exec test -e {} \; -print 2>/dev/null | wc -l)"
      TIZIM_GIT_EMAIL="$TIZIM_GIT_EMAIL" python3 "$T/hooks/git-shaxs.py" --holat
      ;;
    yangila)
      # Claude ichida rad etiladi: git pull va ornatish.sh hook tekshiruvidan tashqarida ishlaydi.
      if [ -n "${CLAUDECODE:-}" ]; then
        echo "❌ tizim yangila Claude ichida ishlamaydi: o'z terminalingizda bajaring." >&2
        return 1
      fi
      git -C "$T" pull --ff-only && bash "$T/ornatish.sh"
      ;;
    tekshir)
      # Barcha tekshiruvlar ishga tushadi, birortasi yiqilsa natija ❌ va exit 1.
      local xato=0
      python3 "$T/skills/skill-yangi/tekshir.py" --hammasi || xato=1
      python3 "$T/skills/skill-yangi/tekshir.py" --havolalar || xato=1
      claude plugin validate "$T/skills" || xato=1
      python3 "$T/hooks/test_pre_himoya.py" || xato=1
      python3 "$T/hooks/test_git_toza.py" || xato=1
      python3 "$T/hooks/test_maxfiy_tekshir.py" || xato=1
      python3 "$T/hooks/test_post_format.py" || xato=1
      python3 "$T/hooks/test_git_shaxs.py" || xato=1
      python3 "$T/test_tizim.py" || xato=1
      python3 "$T/test_ornatish.py" || xato=1
      python3 "$T/test_andozalar.py" || xato=1
      python3 "$T/test_skriptlar.py" || xato=1
      # Git email faqat ogohlantiradi, natijani ❌ qilmaydi.
      TIZIM_GIT_EMAIL="$TIZIM_GIT_EMAIL" python3 "$T/hooks/git-shaxs.py" --tekshir
      if [ "$xato" = 0 ]; then echo "✅ tizim tekshir: hammasi o'tdi"; else echo "❌ tizim tekshir: xato bor (yuqoriga qarang)"; fi
      return "$xato"
      ;;
    zaxira)
      if [ -n "${CLAUDECODE:-}" ]; then
        echo "❌ tizim zaxira Claude ichida ishlamaydi: o'z terminalingizda bajaring." >&2
        return 1
      fi
      bash "$T/zaxira.sh"
      ;;
    saqla)
      # Faqat oldin `git add` qilingan o'zgarishlar commit qilinadi, main/master'da emas, maxfiy
      # ma'lumot tekshiruvidan keyin. Push qilinmaydi: merge va push README 5-bo'limdagidek qo'lda.
      shift
      if [ -n "${CLAUDECODE:-}" ]; then
        echo "❌ tizim saqla Claude ichida ishlamaydi: o'z terminalingizda bajaring." >&2
        return 1
      fi
      # Xabar majburiy va umumiy/git.md, 2-bo'lim formatida: `tur(soha): tavsif` yoki `tur: tavsif`.
      local xabar="$*"
      if ! printf '%s\n' "${xabar%%$'\n'*}" |
        grep -Eq '^(feat|fix|docs|refactor|test|chore|perf|ci)(\([^)]+\))?: [^ ]'; then
        echo "❌ tizim saqla: commit xabari kerak, format \`tur(soha): tavsif\` (umumiy/git.md, 2-bo'lim). Masalan: tizim saqla \"chore(skills): /tuzat ga misol qo'shildi\"" >&2
        return 1
      fi
      local branch
      branch=$(git -C "$T" symbolic-ref --quiet --short HEAD)
      case "$branch" in
        main|master|"")
          echo "❌ tizim saqla: '${branch:-detached HEAD}' da commit qilinmaydi. Avval branch oching: git -C \"$T\" switch -c chore/<nom>" >&2
          return 1
          ;;
      esac
      git -C "$T" status --short
      if git -C "$T" diff --cached --quiet; then
        echo "❌ tizim saqla: stage qilingan o'zgarish yo'q. Avval: git -C \"$T\" add <fayllar>" >&2
        return 1
      fi
      (cd "$T" && python3 hooks/maxfiy-tekshir.py) || {
        echo "❌ tizim saqla: maxfiy-tekshir commit'ni to'xtatdi (yuqoriga qarang)." >&2
        return 1
      }
      git -C "$T" commit -m "$xabar" || return 1
      echo "Push qilinmadi: branch'ni ko'rib chiqing, main'ga merge va push'ni o'zingiz qiling (README 5)."
      ;;
    *)
      echo "tizim [holat|yangila|tekshir|zaxira|saqla \"xabar\"]"
      ;;
  esac
}
