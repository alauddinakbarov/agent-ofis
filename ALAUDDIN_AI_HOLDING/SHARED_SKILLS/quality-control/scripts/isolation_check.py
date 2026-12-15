#!/usr/bin/env python3
"""Loyihalar izolyatsiyasi: bir loyiha papkasida boshqa loyihaning brend belgilari
(rang HEX, shrift, fiktiv brend nomi) uchrasa — xato. TEMUR va Automation Lab hamma
loyihani boshqaradi, shuning uchun ular tekshirilmaydi.
Ishlatish: isolation_check.py [--root HOLDING] [--json out.json]   exit 0 = PASS, 1 = FAIL
Tokenlar: 00_TEMUR/registry/projects.json -> projects[].brand_tokens"""
import argparse, json, pathlib, re, sys
TEXT = {".md", ".json", ".py", ".txt", ".sh", ".yaml", ".yml", ".html", ".css", ".js", ".ts", ".tsx"}
SKIP_DIRS = {"node_modules", ".git", "__pycache__", "renders", "output"}
EXEMPT = {"00_TEMUR", "01_AUTOMATION_LAB"}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=str(pathlib.Path(__file__).resolve().parents[3]))
    ap.add_argument("--json")
    a = ap.parse_args()
    root = pathlib.Path(a.root)
    reg = json.loads((root / "00_TEMUR/registry/projects.json").read_text())["projects"]
    toks = {p["dir"]: [t for t in p.get("brand_tokens", [])] for p in reg}
    hits = []
    for p in reg:
        d = p["dir"]
        if d in EXEMPT or not (root / d).is_dir():
            continue
        foreign = [(od, t) for od, ts in toks.items() if od != d for t in ts]
        pats = [(od, t, re.compile(re.escape(t), re.I)) for od, t in foreign]
        for f in (root / d).rglob("*"):
            if not f.is_file() or f.suffix.lower() not in TEXT or SKIP_DIRS & set(f.parts):
                continue
            try:
                txt = f.read_text(errors="ignore")
            except Exception:
                continue
            for od, t, rx in pats:
                for m in rx.finditer(txt):
                    line = txt.count("\n", 0, m.start()) + 1
                    hits.append({"file": str(f.relative_to(root)), "line": line, "token": t, "owner": od})
    res = {"verdict": "PASS" if not hits else "FAIL", "violations": hits[:200], "count": len(hits)}
    if a.json:
        pathlib.Path(a.json).write_text(json.dumps(res, ensure_ascii=False, indent=1))
    for h in hits[:50]:
        print(f"LEAK {h['file']}:{h['line']}  '{h['token']}' -> {h['owner']} brendiga tegishli")
    print(f"ISOLATION {res['verdict']} ({len(hits)} ta)")
    return 0 if not hits else 1

if __name__ == "__main__":
    sys.exit(main())
