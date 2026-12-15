# Holding probe v3 — BEPUL amaliy test (Mac'da lokal): Blender render, FreeCAD STEP, Remotion still,
# Keyframes hujjatlari nusxasi. Hech narsa o'chirilmaydi; faqat ~/AgentOfis/remotion/jobs/holding_test yaratiladi.
import os, json, subprocess, shutil, glob, datetime, time
H = os.path.expanduser("~"); OUT = os.environ.get("AGENT_OUT", "."); R = {"probe": "holding_probe_v3"}
def run(name, cmd, t=240, cwd=None):
    t0 = time.time()
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=t, cwd=cwd)
        R[name] = {"rc": p.returncode, "sec": round(time.time()-t0, 1), "tail": (p.stdout + p.stderr)[-600:]}
    except Exception as e:
        R[name] = {"rc": -1, "err": type(e).__name__}
# 1) Blender (Cycles, 128x72, 8 sample)
bl = "/Applications/Blender.app/Contents/MacOS/Blender"
expr = ("import bpy;s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=8;"
        "s.render.resolution_x=128;s.render.resolution_y=72;s.render.filepath=r'%s/blender_test.png';"
        "bpy.ops.render.render(write_still=True)") % OUT
run("blender", [bl, "-b", "--factory-startup", "--python-expr", expr])
# 2) FreeCAD (quti -> STEP)
fc = (glob.glob("/Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd") + glob.glob("/Applications/FreeCAD.app/Contents/MacOS/FreeCADCmd"))[0]
fs = os.path.join(OUT, "fc_test.py")
open(fs, "w").write("import Part\nb=Part.makeBox(1000,600,300)\nb.exportStep(r'%s/freecad_test.step')\nprint('VOL', b.Volume)\n" % OUT)
run("freecad", [fc, fs])
# 3) Remotion (still 320x180)
job = os.path.join(H, "AgentOfis/remotion/jobs/holding_test"); os.makedirs(job, exist_ok=True)
open(os.path.join(job, "index.jsx"), "w").write(
 "import {registerRoot, Composition, AbsoluteFill} from 'remotion';\n"
 "const T=()=> <AbsoluteFill style={{background:'#111',color:'#fff',fontSize:40,justifyContent:'center',alignItems:'center'}}>HOLDING TEST</AbsoluteFill>;\n"
 "const Root=()=> <Composition id='T' component={T} width={320} height={180} fps={30} durationInFrames={30}/>;\n"
 "registerRoot(Root);\n")
run("remotion", ["/usr/local/bin/npx", "remotion", "still", "jobs/holding_test/index.jsx", "T", os.path.join(OUT, "remotion_test.png")], t=300, cwd=os.path.join(H, "AgentOfis/remotion"))
# 4) Keyframes hujjatlari (faqat o'qish uchun nusxa)
kf = os.path.join(H, "AgentOfis/keyframes")
for f in ["README.md", "SETUP.md", "CLAUDE.md", "AGENTS.md", "VERSION", "runtime.json", "packs/full-visual/SPEC.md", "context/doctor.json"]:
    src = os.path.join(kf, f)
    if os.path.exists(src): shutil.copy(src, os.path.join(OUT, "keyframes_" + f.replace("/", "_")))
R["keyframes_scripts"] = sorted(os.path.basename(p) for p in glob.glob(kf + "/scripts/*.mjs"))
R["outputs"] = sorted(os.listdir(OUT)); R["vaqt"] = datetime.datetime.now().isoformat(timespec="seconds")
json.dump(R, open(os.path.join(OUT, "holding_probe_v3.json"), "w"), ensure_ascii=False, indent=1)
print("OK holding_probe_v3", {k: v.get("rc") for k, v in R.items() if isinstance(v, dict)})
