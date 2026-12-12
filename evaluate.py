#!/usr/bin/env python3
"""Score predictions against the 100-row holdout (never trained on).

Usage:
  python3 evaluate.py predictions.jsonl   # {"id":..., "output":{...}} per line
  python3 evaluate.py --heuristic         # baseline using demo.py fallback
Prints the exact table the Writeup needs. No numbers are invented:
metrics come only from the prediction file you pass in.
"""
import json, sys
from pathlib import Path

HERE = Path(__file__).parent
_hp = HERE / "holdout.jsonl"
if not _hp.exists(): _hp = HERE / "data" / "holdout.jsonl"
holdout = [json.loads(l) for l in _hp.read_text().splitlines() if l.strip()]

if "--heuristic" in sys.argv:
    sys.path.insert(0, str(HERE))
    from demo import heuristic
    preds = {h["id"]: heuristic(h["input_text"]) for h in holdout}
else:
    preds = {}
    for line in Path(sys.argv[1]).read_text().splitlines():
        if line.strip():
            r = json.loads(line); preds[r["id"]] = r.get("output", r)

n = correct = scam_tp = scam_n = legit_fp = legit_n = quotes = verbatim = 0
for h in holdout:
    p = preds.get(h["id"])
    if not p: continue
    n += 1; gold = h["output"]["verdict"]
    correct += p.get("verdict") == gold
    if gold == "scam":
        scam_n += 1; scam_tp += p.get("verdict") == "scam"
    if gold == "legit":
        legit_n += 1; legit_fp += p.get("verdict") == "scam"
    for e in p.get("evidence", []):
        quotes += 1; verbatim += e.get("quote", "") in h["input_text"]

pct = lambda a, b: f"{100*a/b:.1f}% ({a}/{b})" if b else "n/a"
print(f"scored {n}/{len(holdout)} holdout rows")
print(f"| Verdict accuracy | {pct(correct, n)} |")
print(f"| Scam recall | {pct(scam_tp, scam_n)} |")
print(f"| Legit false-positive rate | {pct(legit_fp, legit_n)} |")
print(f"| Evidence quotes verbatim | {pct(verbatim, quotes)} |")
