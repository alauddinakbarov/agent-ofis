"""Diktor so'z vaqtlaridan (ElevenLabs words) kadr chegaralarini hisoblaydi -> timing.json.
python3 make_timing.py words.json TEMPO LEAD out.json
Kadr i = i-gap boshlanishidan (keyingi gap boshlanishigacha); K10 (logo) 30 kadr."""
import json, sys
words, tempo, lead = json.load(open(sys.argv[1])), float(sys.argv[2]), float(sys.argv[3])
FPS = 30
sent, cur = [], []
for w in words:
    if w.get("type", "word") != "word": continue
    cur.append({"t": w["text"], "s": round(w["start"] / tempo + lead, 3), "e": round(w["end"] / tempo + lead, 3)})
    if w["text"].endswith((".", "!", "?")): sent.append(cur); cur = []
if cur: sent.append(cur)
assert len(sent) == 9, len(sent)
b = [0] + [round(s[0]["s"] * FPS) - 2 for s in sent[1:]] + [round((sent[-1][-1]["e"] + 0.35) * FPS)]
shots = {f"K{i + 1}": [b[i], b[i + 1]] for i in range(9)}
shots["K10"] = [b[9], b[9] + 30]
out = {"tempo": tempo, "lead": lead, "total": b[9] + 30, "shots": shots, "sentences": sent}
json.dump(out, open(sys.argv[4], "w"), ensure_ascii=False, indent=1)
for k, (a, c) in shots.items(): print(k, a, c, c - a, round((c - a) / FPS, 2), "s")
print("total", out["total"], out["total"] / FPS)
