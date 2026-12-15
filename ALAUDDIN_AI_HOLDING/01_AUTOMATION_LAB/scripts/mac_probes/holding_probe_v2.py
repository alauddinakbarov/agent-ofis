# Holding probe v2 — FAQAT O'QISH. Keyframes/Remotion papka tuzilmasi, Claude Code, Blender/FreeCAD versiyalari.
# Maxfiy fayllar (nomi '.' bilan boshlanadigan) o'qilmaydi va ro'yxatga kiritilmaydi.
import os, json, glob, subprocess, datetime
H = os.path.expanduser("~")
def tree(p, depth=2, limit=60):
    p = os.path.expanduser(p); out = []
    if not os.path.isdir(p): return "YO'Q"
    for root, dirs, files in os.walk(p):
        dirs[:] = sorted(d for d in dirs if not d.startswith(".") and d != "node_modules")
        lvl = root[len(p):].count(os.sep)
        if lvl >= depth: dirs[:] = []
        for f in sorted(files):
            if not f.startswith("."): out.append(os.path.join(root, f).replace(H, "~"))
        if len(out) > limit: break
    return out[:limit]
def run(cmd, t=60):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=t)
        return (r.stdout + r.stderr).strip()[:300]
    except Exception as e: return "YO'Q: " + type(e).__name__
claude_bins = [p for p in [f"{H}/.local/bin/claude", f"{H}/.claude/local/claude", "/opt/homebrew/bin/claude", "/usr/local/bin/claude", f"{H}/.npm-global/bin/claude"] if os.path.exists(p)]
blenders = {os.path.basename(a): run([a + "/Contents/MacOS/Blender", "--version"]).splitlines()[0:1] for a in glob.glob("/Applications/Blender*.app")}
fc = glob.glob("/Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd") + glob.glob("/Applications/FreeCAD.app/Contents/MacOS/FreeCADCmd")
out = {
  "probe": "holding_probe_v2", "vaqt": datetime.datetime.now().isoformat(timespec="seconds"),
  "keyframes": tree("~/AgentOfis/keyframes"), "remotion": tree("~/AgentOfis/remotion"),
  "remotion_pkg": run(["cat", os.path.expanduser("~/AgentOfis/remotion/package.json")])[:300],
  "claude_skills_synced": tree("~/.claude/skills/synced", 1, 80),
  "claude_bins": claude_bins, "claude_version": run([claude_bins[0], "--version"]) if claude_bins else "YO'Q",
  "uv": [p for p in [f"{H}/.local/bin/uv", "/opt/homebrew/bin/uv"] if os.path.exists(p)],
  "blender_versions": blenders,
  "freecad": run([fc[0], "--version"]) if fc else "freecadcmd topilmadi",
  "tools_bin": sorted(os.listdir(f"{H}/AgentOfis/tools/bin")) if os.path.isdir(f"{H}/AgentOfis/tools/bin") else "YO'Q",
  "mcp_config_keys": run(["/usr/bin/python3", "-c", "import json,os;d=json.load(open(os.path.expanduser('~/Library/Application Support/Claude/claude_desktop_config.json')));print(sorted(d.get('mcpServers',{}).keys()))"]),
}
d = os.environ.get("AGENT_OUT", ".")
with open(os.path.join(d, "holding_probe_v2.json"), "w") as f: json.dump(out, f, ensure_ascii=False, indent=1)
print("OK holding_probe_v2")
