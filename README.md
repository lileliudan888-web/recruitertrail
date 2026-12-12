# RecruiterTrail

**Cross-channel recruitment-scam attribution with an auditable evidence trail.**
AI BuildFest 2026: Own Your AI · Team: huihui + Weiweiwei88

Recruitment scams move across channels: a polished job post, a WhatsApp or
Telegram thread, a small "task" payout, then a request for a deposit,
documents, or crypto. Each message looks harmless alone; the fraud is only
visible across the chain. RecruiterTrail reads the whole thread and returns a
structured report — verdict, verbatim evidence quotes, tactic labels, scam
stage, and a safe next step — before money moves.

## Output schema

```json
{
  "verdict": "legit | uncertain | scam",
  "risk_score": 0,
  "evidence": [{"quote": "<verbatim from input>", "why": "..."}],
  "tactics": ["advance_fee", "off_platform_lure"],
  "attribution_stage": "lure | trust_building | small_payout | large_extraction | none",
  "safe_next_step": "..."
}
```

Evidence must quote the input verbatim. The demo enforces this mechanically:
non-verbatim quotes are dropped, and a `scam` verdict with no surviving
evidence is downgraded to `uncertain`.

## How it was built (Adaption end to end)

1. **Seed data (hand-written).** 300 examples (scam 165 / legit 90 /
   uncertain 45) from scenario templates with parameter variation, plus a
   100-row holdout never used in training or generation prompts. All people,
   companies, and domains are fictional — real scam threads contain personal
   data and cannot be scraped or shared. See `DATA.md`.
2. **Invent-a-Dataset.** Expanded the seed design to **4,000 instruction
   rows** with a fixed schema, verbatim-evidence requirements, and a closed
   tactic-label set. Generation prompt: `invent-prompt.md`. Cost: 400 credits.
3. **Adaptive Data evaluation.** Quality **8.3/10, Grade B, domain
   percentile 25.6, diversity 0.19**. Spot-checks found evidence generally
   verbatim, one anomalous row, and a visible skew toward scam examples;
   the UI did not expose the full class distribution.
4. **AutoScientist training.** **Qwen/Qwen3.5-2B**, SFT + LoRA, augmentation
   0. Model: `adaption_qwen3_5_2b_recruitertrail_d9f3e961`.
   **Win rate vs. base: 58 vs. 42** (Career & Workplace domain 70 vs. 40).
   Train loss 0.3225, validation loss 0.3882. Training cost: 0 credits
   (voucher); account balance remained 600 credits.

## Run the demo

Python 3, standard library only — no dependencies.

```bash
python3 demo.py
# open http://127.0.0.1:8765
```

To serve the trained checkpoint, point the demo at any OpenAI-compatible
chat endpoint:

```bash
RECRUITERTRAIL_MODEL_URL=http://127.0.0.1:8000/v1 \
RECRUITERTRAIL_MODEL=recruitertrail \
python3 demo.py
```

Without a model endpoint, the demo uses a transparent keyword heuristic so
the UI can be rehearsed. It is labelled `heuristic-fallback (not the trained
model)` in the output and must not be presented as the trained model.

Try it with a thread like:

```text
[Email] recruiter: Omar, talent acquisition at Pioneer Tech Labs. We found your resume online for a remote position.
[Email] candidate: Thank you. Could you share the job description?
[Email] recruiter: Of course, but add my personal WhatsApp, the company line is busy.
[WhatsApp] recruiter: Great, you are here. Before we proceed, we need your ID card and bank account details before the interview.
```

## Evaluation

`evaluate.py` scores predictions against the 100-row holdout:

```bash
python3 evaluate.py --heuristic          # keyword baseline
python3 evaluate.py predictions.jsonl    # {"id": ..., "output": {...}} per line
```

Keyword-heuristic baseline on the holdout (measured, reproducible with the
command above):

| Metric | Baseline |
|---|---|
| Verdict accuracy | 41.0% (41/100) |
| Scam recall | 18.2% (10/55) |
| Legit false-positive rate | 0.0% (0/30) |
| Evidence quotes verbatim | 100.0% (50/50) |

The heuristic only fires on explicit payment/document keywords, so it misses
early-stage impersonation threads — the cases RecruiterTrail targets.
Holdout metrics for the trained checkpoint are not claimed until its
predictions are generated and scored with this script.

## Repository layout

| Path | Contents |
|---|---|
| `demo.py` | Single-file demo (stdlib only), pluggable model endpoint |
| `evaluate.py` | Holdout scoring (accuracy / scam recall / legit FP / verbatim rate) |
| `invent-prompt.md` | Exact Invent-a-Dataset generation prompt |
| `DATA.md` | Seed/holdout schema, distribution, validation, limitations |
| `data/seed.jsonl` | 300 seed rows |
| `data/holdout.jsonl` | 100 holdout rows (evaluation only) |
| `gen_seed.py` | Seed/holdout generator + validator (fixed RNG, reproducible) |
| `WRITEUP.md` | Competition writeup |

## Limitations

- Synthetic-data bias: 28 hand-written scenario families; holdout shares
  families with seed, so holdout scores overstate novel-script performance.
- Generated data skewed toward scam rows in spot-checks; full class
  distribution not exposed by the platform UI.
- English-first; Thai/Chinese seed rows are realism checks, not coverage.
  No Chinese holdout rows — Chinese performance is unmeasured.
- Risk scores are verdict-band assignments, not calibrated probabilities.
- RecruiterTrail explains risk; it does not verify employers. Always confirm
  via the employer's official domain and report suspicious threads.
