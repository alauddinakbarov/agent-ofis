# Skills install v1 — audit (#152) dan o'tgan skill'larni ~/.claude/skills ga nusxalaydi + yt-dlp (PyPI) o'rnatadi.
# Mavjud nomga tegmaydi, hech narsa o'chirmaydi. Pullik API chaqirilmaydi. Oxirida bepul tekshiruv.
import os, subprocess, json, glob
H = os.path.expanduser("~"); OUT = os.environ.get("AGENT_OUT", "."); D = H + "/AgentOfis/holding/ALAUDDIN_AI_HOLDING"
TJ = "cloudai-x/threejs-skills"; IA = "iart-ai/motion-skills"; BB = "Barty-Bart/motion-graphics"
APPROVED = [("kajisho5/ffmpeg-skill", "", "ffmpeg-skill"), ("kurbaitaev/ghost-editor", "", "ghost-editor"),
            ("agricidaniel/claude-shorts", "", "claude-shorts"),
            ("mattypark/Motion-graphics-skill", "skills/motion-video-director", "motion-video-director")]
APPROVED += [(TJ, "skills/" + n, n) for n in ["threejs-animation", "threejs-asset-pipeline", "threejs-fundamentals", "threejs-geometry",
             "threejs-interaction", "threejs-lighting", "threejs-loaders", "threejs-materials", "threejs-performance",
             "threejs-postprocessing", "threejs-react-three-fiber", "threejs-shaders", "threejs-textures"]]
APPROVED += [(IA, "skills/" + n, n) for n in ["animated-infographic", "animation-principles", "chart-animation", "explainer-video",
             "javascript-animation", "lower-thirds", "motion-art-direction", "remotion-video", "repo-launch-video", "talking-head-b-roll"]]
APPROVED += [(BB, "skills/" + n, n) for n in ["explainer-default", "explainer-engaging", "explainer-high-energy", "motion-broll",
             "object-separation", "sound-effects"]]
exec(open(D + "/01_AUTOMATION_LAB/scripts/mac_probes/skills_inbox_install.py").read())
T = {}
def run(k, cmd, t=300, cwd=None):
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=t, cwd=cwd); T[k] = {"rc": p.returncode, "out": (p.stdout + p.stderr)[-800:]}
    except Exception as e: T[k] = {"rc": -1, "out": repr(e)[:300]}
run("ytdlp_install", [H + "/.local/bin/uv", "tool", "install", "yt-dlp"])
run("ytdlp_version", [H + "/.local/bin/yt-dlp", "--version"])
py = H + "/AgentOfis/holding_venv/bin/python"; fs = H + "/.claude/skills/ffmpeg-skill/scripts"
T["ffmpeg_skill_scripts"] = sorted(os.path.basename(p) for p in glob.glob(fs + "/*.py"))[:60]
if os.path.exists(fs + "/probe.py"):
    run("ffmpeg_skill_probe_help", [py, fs + "/probe.py", "--help"])
T["skill_md_ok"] = {n: os.path.isfile(H + "/.claude/skills/%s/SKILL.md" % n) for _, _, n in APPROVED}
json.dump(T, open(os.path.join(OUT, "skills_install_v1_tests.json"), "w"), ensure_ascii=False, indent=1)
print("OK tests", {k: v.get("rc") for k, v in T.items() if isinstance(v, dict) and "rc" in v}, "skills_ok", sum(T["skill_md_ok"].values()), "/", len(APPROVED))
