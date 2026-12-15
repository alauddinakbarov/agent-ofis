#!/usr/bin/env python3
"""TEMUR — holding task control (run_id, routing, status, gates, reports).

  temur.py route  "<topshiriq matni>"                      -> qaysi loyiha (kalit so'zlar bo'yicha)
  temur.py plan   "<topshiriq matni>" [--project ID]       -> loyiha + skill + vosita + ijrochi + kerakli ruxsat
  temur.py intake "<topshiriq matni>" [--project ID] [--source claude_project] -> holding_topshiriqlar qatori (JSON)
  temur.py new    --project P --title T [--input k=v]... --criteria "..." [--criteria ...]
                  [--approval "nima|narx"]...               -> runs/<run_id>.json, loyiha TASKS.md
  temur.py status <run_id> <status> [--note ...]
  temur.py output <run_id> <path> [--qc qc.json]
  temur.py meet   <run_id> <criterion_index> --evidence "..."
  temur.py approve <run_id> <approval_index> granted|denied
  temur.py gate   <run_id>                                  -> done uchun darvoza (exit 1 = yo'q)
  temur.py report <run_id>                                  -> REPORTS/ va loyiha STATUS.md
  temur.py validate <run_id|path>                           -> sxema bo'yicha tekshiruv
  temur.py list

The gate refuses `done` unless: every output exists, every attached QC json says PASS,
every criterion is met with evidence, and no approval is still `needed`.
"""
import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TEMUR = ROOT / "00_TEMUR"
RUNS = TEMUR / "runs"
REG = json.loads((TEMUR / "registry/projects.json").read_text())
PROJ = {p["id"]: p for p in REG["projects"]}
SCHEMA = json.loads((TEMUR / "schemas/task.schema.json").read_text())
STATUSES = SCHEMA["properties"]["status"]["enum"]
SHORT = {"temur": "tmr", "automation-lab": "lab", "sxf-house": "sxf", "ai-architecture": "arch",
         "bu-nimadan-yasalgan": "bny", "nega-shunday": "ns", "1618-frames": "f1618",
         "hasan-va-aka-ukalar": "hasan"}
ROUTES = [  # (project, keywords) — first strongest match wins
    ("hasan-va-aka-ukalar", ["hasan", "husan", "aka-uka", "bolalar", "tayyorlanadi"]),
    ("nega-shunday", ["nega shunday", "fizika", "physics", "nega_shunday"]),
    ("1618-frames", ["1618", "oltin nisbat", "golden ratio", "phi", "fibonacci"]),
    ("bu-nimadan-yasalgan", ["nimadan yasalgan", "what is it made", "teardown", "kompyuter yig", "pc yig",
                             "ichida nima", "qismlar", "explainer"]),
    ("sxf-house", ["sxf", "uy loyiha", "xususiy uy", "smeta", "qurilish"]),
    ("ai-architecture", ["arxitektura", "chizma", "floor plan", "render bino", "fasad", "dxf", "twinmotion"]),
    ("automation-lab", ["n8n", "workflow", "mcp", "avtomat", "integratsiya", "skript", "api"]),
    ("temur", ["holding", "hisobot", "strategiya", "temur"]),
]


def now():
    return dt.datetime.now().strftime("%Y-%m-%dT%H:%M")


def slug(s):
    s = s.lower().translate(str.maketrans("ʻʼ'`’", "     "))
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:32] or "task"


def path_of(run_id):
    p = Path(run_id)
    return p if p.suffix == ".json" and p.exists() else RUNS / f"{run_id}.json"


def load(run_id):
    p = path_of(run_id)
    if not p.exists():
        sys.exit(f"run topilmadi: {run_id}")
    return json.loads(p.read_text())


def save(t):
    RUNS.mkdir(parents=True, exist_ok=True)
    (RUNS / f"{t['run_id']}.json").write_text(json.dumps(t, indent=2, ensure_ascii=False))


def validate(t):
    errs = []
    for k in SCHEMA["required"]:
        if k not in t:
            errs.append(f"{k} yo'q")
    if t.get("project_id") not in PROJ:
        errs.append("project_id noma'lum")
    if not re.match(SCHEMA["properties"]["run_id"]["pattern"], t.get("run_id", "")):
        errs.append("run_id formati noto'g'ri")
    if t.get("status") not in STATUSES:
        errs.append("status noto'g'ri")
    if not t.get("acceptance_criteria"):
        errs.append("acceptance_criteria bo'sh")
    for a in t.get("approvals", []):
        if a.get("status") not in ("needed", "granted", "denied"):
            errs.append("approval status noto'g'ri")
    return errs


def route(text):
    low = text.lower()
    scores = [(sum(k in low for k in kws), pid) for pid, kws in ROUTES]
    best = max(scores)
    return best[1] if best[0] else "temur"


CAPS = json.loads((ROOT / "00_TEMUR/registry/capabilities.json").read_text())


def plan(text, project=None):
    """Topshiriq -> loyiha, loyiha skill'i, mos vositalar, ijrochi va ruxsat talabi.
    'missing' vosita tanlanmaydi, 'paid' yoki nashr — har doim tasdiq talab qiladi."""
    pid = project or route(text)
    if pid not in PROJ:
        raise SystemExit(f"noma'lum loyiha: {pid}")
    low = text.lower()
    caps, missing = [], []
    for c in CAPS["capabilities"]:
        if any(k in low for k in c["keywords"]):
            (missing if c["status"] == "missing" else caps).append(c)
    needs = [c["id"] for c in caps if c["cost"] == "paid" or c.get("approval")]
    where = []
    for c in caps:
        for w in c["where"]:
            if w not in where:
                where.append(w)
    return {"project_id": pid, "dir": PROJ[pid]["dir"], "project_skill": PROJ[pid]["skill"],
            "qc_skill": "quality-control",
            "existing_skills": PROJ[pid].get("existing_skills", []),
            "capabilities": [{"id": c["id"], "tool": c["tool"], "skills": c["skills"], "status": c["status"], "cost": c["cost"]} for c in caps],
            "executors": where or ["claude_code_cloud"],
            "approval_required": needs,
            "unavailable": [{"id": c["id"], "note": c.get("note", "")} for c in missing]}


def gate(t):
    problems = []
    for o in t["outputs"]:
        p = ROOT / o["path"] if not Path(o["path"]).is_absolute() else Path(o["path"])
        if not p.exists() or p.stat().st_size == 0:
            problems.append(f"output yo'q: {o['path']}")
        if o.get("qc"):
            q = ROOT / o["qc"] if not Path(o["qc"]).is_absolute() else Path(o["qc"])
            v = json.loads(q.read_text()).get("verdict") if q.exists() else None
            if v != "PASS":
                problems.append(f"QC PASS emas ({v}): {o['qc']}")
    if not t["outputs"]:
        problems.append("hech qanday output yo'q")
    for i, c in enumerate(t["acceptance_criteria"]):
        if not c.get("met") or not c.get("evidence"):
            problems.append(f"mezon #{i} bajarilmagan/dalilsiz: {c['text']}")
    for i, a in enumerate(t["approvals"]):
        if a["status"] == "needed":
            problems.append(f"ruxsat kutilmoqda #{i}: {a['what']}")
    return problems


def main():
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    r = sp.add_parser("route"); r.add_argument("text")
    n = sp.add_parser("new"); n.add_argument("--project", required=True); n.add_argument("--title", required=True)
    n.add_argument("--input", action="append", default=[]); n.add_argument("--criteria", action="append", default=[])
    n.add_argument("--approval", action="append", default=[])
    s = sp.add_parser("status"); s.add_argument("run_id"); s.add_argument("status", choices=STATUSES); s.add_argument("--note", default="")
    o = sp.add_parser("output"); o.add_argument("run_id"); o.add_argument("path"); o.add_argument("--qc")
    m = sp.add_parser("meet"); m.add_argument("run_id"); m.add_argument("idx", type=int); m.add_argument("--evidence", required=True)
    a = sp.add_parser("approve"); a.add_argument("run_id"); a.add_argument("idx", type=int); a.add_argument("decision", choices=["granted", "denied"])
    g = sp.add_parser("gate"); g.add_argument("run_id")
    rp = sp.add_parser("report"); rp.add_argument("run_id")
    v = sp.add_parser("validate"); v.add_argument("run_id")
    pl = sp.add_parser("plan"); pl.add_argument("text"); pl.add_argument("--project")
    it = sp.add_parser("intake"); it.add_argument("text"); it.add_argument("--project"); it.add_argument("--source", default="claude_project")
    it.add_argument("--criteria", action="append", default=[])
    sp.add_parser("list")
    x = ap.parse_args()

    if x.cmd == "route":
        pid = route(x.text)
        print(json.dumps({"project_id": pid, "dir": PROJ[pid]["dir"], "skill": PROJ[pid]["skill"]}, ensure_ascii=False))
    elif x.cmd == "plan":
        print(json.dumps(plan(x.text, x.project), ensure_ascii=False, indent=1))
    elif x.cmd == "intake":
        pl = plan(x.text, x.project)
        rid = f"{SHORT[pl['project_id']]}-{dt.datetime.now():%Y%m%d-%H%M}-{slug(x.text[:40])}"
        ex = pl["executors"][0]
        row = {"project_id": pl["project_id"], "run_id": rid, "manba": x.source, "topshiriq": x.text,
               "ijrochi": ex, "skill": pl["project_skill"], "holat": "yangi",
               "tasdiq": "kerak: " + ", ".join(pl["approval_required"]) if pl["approval_required"] else "kerak_emas",
               "acceptance_criteria": " / ".join(x.criteria) or "QC PASS + egasi ko'rib chiqadi",
               "natija": "", "izoh": "mavjud emas: " + ", ".join(u["id"] for u in pl["unavailable"]) if pl["unavailable"] else ""}
        print(json.dumps(row, ensure_ascii=False))
    elif x.cmd == "new":
        if x.project not in PROJ:
            sys.exit(f"noma'lum loyiha: {x.project}. Bor: {', '.join(PROJ)}")
        if not x.criteria:
            sys.exit("kamida bitta --criteria kerak (acceptance criteria)")
        rid = f"{SHORT[x.project]}-{dt.datetime.now():%Y%m%d-%H%M}-{slug(x.title)}"
        t = {"project_id": x.project, "run_id": rid, "title": x.title, "status": "new",
             "inputs": dict(kv.split("=", 1) for kv in x.input), "outputs": [],
             "acceptance_criteria": [{"text": c, "met": False, "evidence": ""} for c in x.criteria],
             "approvals": [{"what": a.split("|")[0], "cost": (a.split("|") + [""])[1], "status": "needed"} for a in x.approval],
             "history": [{"t": now(), "event": "created"}]}
        errs = validate(t)
        if errs:
            sys.exit("; ".join(errs))
        save(t)
        tasks = ROOT / PROJ[x.project]["dir"] / "TASKS.md"
        with tasks.open("a") as f:
            f.write(f"- [ ] {rid} | {x.title} | acceptance: {' / '.join(x.criteria)}\n")
        print(rid)
    elif x.cmd == "status":
        t = load(x.run_id)
        if x.status == "done":
            pr = gate(t)
            if pr:
                print("RAD ETILDI — darvoza o'tmadi:\n  " + "\n  ".join(pr))
                sys.exit(1)
        t["status"] = x.status
        t["history"].append({"t": now(), "event": f"status={x.status}", "note": x.note})
        save(t); print(f"{t['run_id']}: {x.status}")
    elif x.cmd == "output":
        t = load(x.run_id)
        t["outputs"].append({"path": x.path, **({"qc": x.qc} if x.qc else {})})
        t["history"].append({"t": now(), "event": f"output {x.path}"}); save(t); print("ok")
    elif x.cmd == "meet":
        t = load(x.run_id)
        t["acceptance_criteria"][x.idx].update(met=True, evidence=x.evidence)
        t["history"].append({"t": now(), "event": f"criterion {x.idx} met"}); save(t); print("ok")
    elif x.cmd == "approve":
        t = load(x.run_id)
        t["approvals"][x.idx]["status"] = x.decision
        t["history"].append({"t": now(), "event": f"approval {x.idx} {x.decision}"}); save(t); print("ok")
    elif x.cmd == "gate":
        pr = gate(load(x.run_id))
        print("GATE PASS" if not pr else "GATE FAIL\n  " + "\n  ".join(pr)); sys.exit(1 if pr else 0)
    elif x.cmd == "report":
        t = load(x.run_id); p = PROJ[t["project_id"]]
        pr = gate(t)
        lines = [f"# {p['name']} — {t['title']}", "", f"- run_id: `{t['run_id']}`", f"- status: **{t['status']}**",
                 f"- gate: {'PASS' if not pr else 'FAIL'}", "", "## Inputs", "```json",
                 json.dumps(t["inputs"], indent=2, ensure_ascii=False), "```", "", "## Outputs"]
        lines += [f"- `{o['path']}`" + (f" (QC: `{o['qc']}`)" if o.get("qc") else "") for o in t["outputs"]] or ["- (yo'q)"]
        lines += ["", "## Acceptance criteria"]
        lines += [f"- [{'x' if c['met'] else ' '}] {c['text']}" + (f" — {c['evidence']}" if c.get("evidence") else "") for c in t["acceptance_criteria"]]
        lines += ["", "## Ruxsatlar"] + ([f"- {a['what']} ({a.get('cost') or 'narx yo`q'}): {a['status']}" for a in t["approvals"]] or ["- (kerak emas)"])
        if pr:
            lines += ["", "## Ochiq muammolar"] + [f"- {x_}" for x_ in pr]
        lines += ["", "## Tarix"] + [f"- {h['t']} {h['event']} {h.get('note', '')}" for h in t["history"]]
        out = ROOT / "REPORTS" / f"{dt.date.today()}_{t['project_id']}_{t['run_id']}.md"
        out.write_text("\n".join(lines) + "\n")
        st = ROOT / p["dir"] / "STATUS.md"
        with st.open("a") as f:
            f.write(f"| {dt.date.today()} | {t['run_id']} | {t['status']} | {t['title']} (hisobot: REPORTS/{out.name}) |\n")
        print(out.relative_to(ROOT))
    elif x.cmd == "validate":
        e = validate(load(x.run_id)); print("VALID" if not e else "INVALID: " + "; ".join(e)); sys.exit(1 if e else 0)
    elif x.cmd == "list":
        for f in sorted(RUNS.glob("*.json")):
            t = json.loads(f.read_text()); print(f"{t['status']:<18} {t['run_id']}  {t['title']}")


if __name__ == "__main__":
    main()
