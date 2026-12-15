#!/usr/bin/env bash
# Holding skill'larini foydalanuvchi darajasiga (~/.claude/skills) ulaydi —
# shunda ular Mac'dagi BARCHA lokal Claude Code loyihalarida ko'rinadi.
# Xavfsiz: faqat symlink yaratadi; mavjud papka/fayl ustidan YOZMAYDI, hech narsa o'chirmaydi.
# Ishlatish:  bash install_shared_skills.sh            -> faqat reja (dry-run)
#             bash install_shared_skills.sh --apply    -> symlinklarni yaratadi
set -euo pipefail
HOLDING="$(cd "$(dirname "$0")/.." && pwd)"
DEST="${CLAUDE_SKILLS_DIR:-$HOME/.claude/skills}"
APPLY=0; [[ "${1:-}" == "--apply" ]] && APPLY=1
# Umumiy skill'lar hamma loyihada; loyiha skill'lari ham ulanadi, lekin har biri o'z loyihasi
# nomi bilan boshlangani va SKILL.md ichida "faqat shu loyiha" deb yozilgani uchun aralashmaydi.
[[ $APPLY == 1 ]] && mkdir -p "$DEST"
made=0; kept=0; clash=0
# macOS bash 3.2 mos: mapfile ishlatilmaydi
for s in "$HOLDING"/SHARED_SKILLS/*/ "$HOLDING"/0*_*/.claude/skills/*/; do
  s="${s%/}"; n="$(basename "$s")"; t="$DEST/$n"
  [[ -f "$s/SKILL.md" ]] || continue
  if [[ -L "$t" && "$(readlink "$t")" == "$s" ]]; then echo "KEPT   $n"; kept=$((kept+1)); continue; fi
  if [[ -e "$t" || -L "$t" ]]; then echo "CLASH  $n  (mavjud: $t — tegilmadi)"; clash=$((clash+1)); continue; fi
  if [[ $APPLY == 1 ]]; then ln -s "$s" "$t"; echo "LINKED $n"; else echo "PLAN   $n -> $t"; fi
  made=$((made+1))
done
echo "SUMMARY new=$made kept=$kept clash=$clash apply=$APPLY dest=$DEST"
