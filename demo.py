#!/usr/bin/env python3
"""RecruiterTrail demo — single-file, stdlib only.

Inference is pluggable: set RECRUITERTRAIL_MODEL_URL to an OpenAI-compatible
chat endpoint serving the AutoScientist checkpoint. Without it, the demo
falls back to a transparent keyword heuristic so the UI/video can be built
and rehearsed before training finishes. The fallback is labelled in the UI
and must not be presented as the trained model.
"""
import json, os, re, urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer

PROMPT = """You are RecruiterTrail. Read the recruitment conversation and reply
with ONLY a JSON object: {"verdict":"legit|uncertain|scam","risk_score":0-100,
"evidence":[{"quote":"<verbatim from input>","why":"..."}],
"tactics":["..."],"attribution_stage":"lure|trust_building|small_payout|large_extraction|none",
"safe_next_step":"..."}. Evidence quotes must be copied verbatim; if you
cannot cite evidence, downgrade the verdict."""

SIGNALS = [
    (r"(deposit|upfront fee|pay.*(fee|deposit)|training fee)", "advance_fee", 35),
    (r"(usdt|crypto|bitcoin|wallet)", "crypto_payment", 25),
    (r"(rating products|like.*videos|task.*commission|刷单)", "task_scam", 30),
    (r"(passport|id card|bank account|证件)", "document_harvesting", 25),
    (r"(don't tell|keep.*secret|保密|act now|urgent|today only)", "urgency_secrecy", 15),
    (r"(whatsapp|telegram).*(continue|move|chat)", "off_platform_lure", 10),
    (r"(\$\d{3,}.*(daily|per day)|easy money|no experience.*high pay)", "unrealistic_pay", 20),
]

def heuristic(text):
    score, evidence, tactics = 5, [], []
    for pat, tactic, pts in SIGNALS:
        m = re.search(pat, text, re.I)
        if m:
            score += pts; tactics.append(tactic)
            s = max(0, text.rfind("\n", 0, m.start()) + 1)
            e = text.find("\n", m.end()); e = len(text) if e < 0 else e
            evidence.append({"quote": text[s:e].strip()[:200],
                             "why": f"Matches {tactic.replace('_',' ')} pattern"})
    score = min(score, 97)
    verdict = "scam" if score >= 55 else "uncertain" if score >= 25 else "legit"
    stage = "large_extraction" if "advance_fee" in tactics else \
            "trust_building" if tactics else "none"
    return {"verdict": verdict, "risk_score": score, "evidence": evidence,
            "tactics": tactics, "attribution_stage": stage,
            "safe_next_step": "Verify the employer on its official domain, "
            "never pay to work, and report the thread to the platform.",
            "_engine": "heuristic-fallback (not the trained model)"}

def model(text):
    url = os.environ.get("RECRUITERTRAIL_MODEL_URL")
    if not url:
        return heuristic(text)
    body = json.dumps({"model": os.environ.get("RECRUITERTRAIL_MODEL", "recruitertrail"),
        "messages": [{"role": "system", "content": PROMPT},
                     {"role": "user", "content": text}],
        "temperature": 0}).encode()
    req = urllib.request.Request(url.rstrip("/") + "/chat/completions", body,
                                 {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as r:
        out = json.load(r)["choices"][0]["message"]["content"]
    result = json.loads(out[out.index("{"):out.rindex("}") + 1])
    # Enforce the verbatim-evidence constraint mechanically.
    result["evidence"] = [e for e in result.get("evidence", [])
                          if e.get("quote", "") in text]
    if not result["evidence"] and result.get("verdict") == "scam":
        result["verdict"] = "uncertain"
    result["_engine"] = "autoscientist-checkpoint"
    return result

PAGE = """<!doctype html><meta charset=utf-8><title>RecruiterTrail</title>
<style>body{font-family:system-ui;max-width:760px;margin:40px auto;padding:0 16px}
textarea{width:100%;height:180px}button{padding:10px 22px;font-size:16px}
.card{border:1px solid #ccc;border-radius:12px;padding:16px;margin-top:16px}
.scam{color:#b00020}.legit{color:#137333}.uncertain{color:#b06000}
blockquote{border-left:3px solid #f0b429;margin:8px 0;padding-left:10px}</style>
<h1>RecruiterTrail</h1><p>Paste a recruitment conversation (any channel).
Get an auditable evidence trail before money moves.</p>
<textarea id=t placeholder="[WhatsApp] recruiter: ..."></textarea><br>
<button onclick=run()>Analyse</button><div id=out></div>
<script>async function run(){let r=await fetch('/analyse',{method:'POST',
body:document.getElementById('t').value});let d=await r.json();
document.getElementById('out').innerHTML='<div class=card><h2 class='+d.verdict+'>'+
d.verdict.toUpperCase()+' · risk '+d.risk_score+'/100</h2><p>Stage: '+
d.attribution_stage+' · Tactics: '+(d.tactics.join(', ')||'none')+'</p>'+
d.evidence.map(e=>'<blockquote>'+e.quote+'<br><small>'+e.why+'</small></blockquote>').join('')+
'<p><b>Safe next step:</b> '+d.safe_next_step+'</p><small>'+d._engine+'</small></div>'}
</script>"""

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200); self.send_header("Content-Type", "text/html")
        self.end_headers(); self.wfile.write(PAGE.encode())
    def do_POST(self):
        text = self.rfile.read(int(self.headers["Content-Length"])).decode()
        self.send_response(200); self.send_header("Content-Type", "application/json")
        self.end_headers(); self.wfile.write(json.dumps(model(text)).encode())
    def log_message(self, *a): pass

if __name__ == "__main__":
    print("http://127.0.0.1:8765")
    HTTPServer(("127.0.0.1", 8765), H).serve_forever()
