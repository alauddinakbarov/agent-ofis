#!/usr/bin/env python3
"""Build a '1618 frames — queue' row with the house caption format and AI disclosure.
  queue_row.py --title T --kind REELS|STORY_IMAGE --media URL --at 2026-12-20T14:00:00Z [--line L --meta "cobalt · observatory · 8 seconds" --model "Veo 3.1 (Google)"]
Status is always 'queued'; adding the row to n8n still needs the owner's yes.
"""
import argparse, json, sys, datetime as dt
ap = argparse.ArgumentParser()
for k in ("title", "kind", "media", "at"): ap.add_argument("--" + k, required=True)
ap.add_argument("--line", default=""); ap.add_argument("--meta", default=""); ap.add_argument("--model", default="")
a = ap.parse_args(); e = []
if a.kind not in ("REELS", "STORY_IMAGE"): e.append("kind REELS yoki STORY_IMAGE")
if not a.media.startswith("https://"): e.append("media_url https bo'lishi kerak")
try:
    t = dt.datetime.fromisoformat(a.at.replace("Z", "+00:00"))
    if t.tzinfo is None: e.append("vaqt mintaqasi (Z yoki +05:00) kerak")
except ValueError: e.append("publish_at ISO formatda emas")
if a.kind == "REELS" and not a.model: e.append("REELS uchun --model (AI belgisi) majburiy")
if e: print("XATO: " + "; ".join(e)); sys.exit(1)
cap = "" if a.kind == "STORY_IMAGE" else "\n".join(x for x in [a.title, a.line, "", a.meta, f"Video: {a.model} · idea & words: Claude", "", "#1618 #aiart #goldenratio"] if x is not None)
print(json.dumps({"title": a.title, "kind": a.kind, "media_url": a.media, "caption": cap, "publish_at": a.at, "status": "queued", "result": ""}, ensure_ascii=False))
