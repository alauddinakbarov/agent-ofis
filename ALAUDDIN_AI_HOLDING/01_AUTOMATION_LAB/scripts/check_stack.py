#!/usr/bin/env python3
"""Inventory of the local technology stack (read-only). Writes JSON + Markdown.

  check_stack.py [--out ../INTEGRATIONS/stack_<host>.md]

Never installs anything. Each tool: found / version / purpose in the holding.
"""
import argparse, json, platform, shutil, subprocess, socket, datetime as dt
from pathlib import Path

TOOLS = [  # (name, candidates, version args, purpose)
    ("blender", ["blender", "/Applications/Blender.app/Contents/MacOS/Blender"], ["--version"], "3D model, Cycles render (BNY, Nega shunday, Arxitektura)"),
    ("bpy (python module)", [], None, "Blender headless render without GUI (bulut)"),
    ("freecad", ["freecad", "freecadcmd", "/Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd"], ["--version"], "Parametrik CAD (Arxitektura, SXF)"),
    ("ffmpeg", ["ffmpeg"], ["-version"], "Video yig'ish, kodlash, QC"),
    ("ffprobe", ["ffprobe"], ["-version"], "Video metama'lumot, QC"),
    ("python3", ["python3"], ["--version"], "Skriptlar"),
    ("node", ["node"], ["--version"], "Remotion, Three.js, HyperFrames"),
    ("npx", ["npx"], ["--version"], "Remotion/HyperFrames CLI"),
    ("git", ["git"], ["--version"], "Versiya nazorati"),
    ("gh", ["gh"], ["--version"], "GitHub API"),
    ("imagemagick", ["magick", "convert"], ["-version"], "Rasm konvert, kontakt varaq"),
    ("chromium", ["/opt/pw-browsers/chromium", "chromium", "google-chrome"], ["--version"], "Three.js/WebGL headless render, skrinshot"),
    ("davinci resolve", ["/Applications/DaVinci Resolve/DaVinci Resolve.app/Contents/MacOS/Resolve"], None, "Rang va montaj (qo'lda)"),
    ("after effects", ["/Applications/Adobe After Effects 2026/aerender", "aerender"], None, "Nega shunday/Hasan yakuniy montaj"),
    ("twinmotion", ["/Applications/Twinmotion.app"], None, "Arxitektura real-time vizualizatsiya"),
]


def ver(cmd, args):
    try:
        o = subprocess.run([cmd] + args, capture_output=True, text=True, timeout=20)
        return (o.stdout or o.stderr).strip().splitlines()[0][:80]
    except Exception as e:  # noqa: BLE001
        return f"(versiya o'qilmadi: {type(e).__name__})"


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out"); a = ap.parse_args()
    rows = []
    for name, cands, args, purpose in TOOLS:
        if name.startswith("bpy"):
            try:
                import importlib.util as iu
                found = iu.find_spec("bpy") is not None
            except Exception:  # noqa: BLE001
                found = False
            rows.append({"tool": name, "found": found, "path": "python import" if found else "", "version": "", "purpose": purpose}); continue
        path = next((c if Path(c).exists() else shutil.which(c) for c in cands if (Path(c).exists() or shutil.which(c))), None)
        rows.append({"tool": name, "found": bool(path), "path": path or "",
                     "version": ver(path, args) if path and args else "", "purpose": purpose})
    host = f"{socket.gethostname()} ({platform.system()} {platform.machine()})"
    md = [f"# Stack inventarizatsiyasi — {host}", f"Sana: {dt.datetime.now():%Y-%m-%d %H:%M}", "",
          "| Vosita | Bor | Versiya | Holdingdagi vazifasi |", "|---|---|---|---|"]
    md += [f"| {r['tool']} | {'✅' if r['found'] else '❌'} | {r['version']} | {r['purpose']} |" for r in rows]
    txt = "\n".join(md) + "\n"
    print(txt)
    if a.out:
        Path(a.out).write_text(txt); Path(a.out).with_suffix(".json").write_text(json.dumps(rows, indent=2))


if __name__ == "__main__":
    main()
