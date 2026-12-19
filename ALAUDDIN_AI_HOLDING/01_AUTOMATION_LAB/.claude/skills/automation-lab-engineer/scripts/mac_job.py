#!/usr/bin/env python3
"""Build and lint a mac_navbat row (n8n data table jsxRYankWBUfVZyL) for the Mac worker.

  mac_job.py --dastur blender --script job.py --fayl hero.png --run-id bny-... --izoh "..."

Prints the JSON row to pass to n8n MCP `add_data_table_rows`. Lints: the script must
write into AGENT_OUT, must not contain secrets, must not delete files outside AGENT_OUT.
"""
import argparse, json, re, sys
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("--dastur", choices=["blender", "freecad", "python"], required=True)
ap.add_argument("--script", required=True); ap.add_argument("--fayl", required=True)
ap.add_argument("--run-id", required=True); ap.add_argument("--izoh", default="")
a = ap.parse_args()
src = Path(a.script).read_text()
errs = []
if "AGENT_OUT" not in src:
    errs.append("skript AGENT_OUT papkasiga yozmaydi (worker 'xato' deb belgilaydi)")
if re.search(r"(shutil\.rmtree|os\.remove|rm -rf)", src):
    errs.append("o'chirish buyrug'i bor — qo'lda tekshir")
if re.search(r"(token|api[_-]?key|password)\s*=\s*['\"][^'\"]{8,}", src, re.I):
    errs.append("maxfiy kalitga o'xshash qiymat bor")
if re.search(r"git[\"', ]+push|git push", src):
    errs.append("Mac'dan git push ishlamaydi (GitHub login yo'q): natijani AGENT_OUT orqali Drive'ga ber")
if a.dastur == "blender" and re.search(r"-a['\"]|render\(animation", src) and "finish(" not in src:
    errs.append("render natijasi AGENT_OUT ga tushmaydi: oxirida mac_job_helpers.finish(..., frames_dir=...) chaqir")
if len(src) > 60000:
    errs.append("skript juda katta: faylni Mac'ga commit qilib, qisqa exec() qatori yubor")
if errs:
    print("LINT FAIL:\n  " + "\n  ".join(errs)); sys.exit(1)
print(json.dumps({"dastur": a.dastur, "skript": src, "fayl_nomi": a.fayl, "holat": "kutilmoqda",
                  "run_id": a.run_id, "izoh": a.izoh}, ensure_ascii=False))
