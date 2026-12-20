# Skills inbox install — FAQAT audit'dan o'tgan skill papkalarini ~/.claude/skills/<nom> ga NUSXALAYDI.
# Mavjud nomga tegmaydi (CLASH), hech narsa o'chirmaydi, kod ishga tushirmaydi. Ro'yxat: APPROVED = [(repo, skill_dir_rel, nom)].
import os, shutil, json
H = os.path.expanduser("~"); OUT = os.environ.get("AGENT_OUT", "."); INBOX = H + "/AgentOfis/skills_inbox"; DEST = H + "/.claude/skills"
APPROVED = globals().get("APPROVED", [])
os.makedirs(DEST, exist_ok=True); R = {}
for repo, rel, name in APPROVED:
    src = os.path.join(INBOX, repo.replace("/", "__"), rel); dst = os.path.join(DEST, name)
    if not os.path.isfile(os.path.join(src, "SKILL.md")): R[name] = "XATO: SKILL.md yo'q"; continue
    if os.path.lexists(dst): R[name] = "CLASH: oldin bor, tegilmadi"; continue
    shutil.copytree(src, dst, symlinks=False, ignore=shutil.ignore_patterns(".git", "node_modules", "*.mp4", "*.mov"))
    R[name] = "O'RNATILDI <- %s/%s" % (repo, rel)
R["dest_now"] = sorted(os.listdir(DEST))
json.dump(R, open(os.path.join(OUT, "skills_inbox_install.json"), "w"), ensure_ascii=False, indent=1)
print("OK install", {k: v for k, v in R.items() if k != "dest_now"})
