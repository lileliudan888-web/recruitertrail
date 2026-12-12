# RecruiterTrail — Cross-Channel Recruitment Scam Attribution

Team: huihui + Weiweiwei88 · AI BuildFest 2026: Own Your AI

## 1. Title & Problem Statement

**RecruiterTrail: turning scattered recruitment-scam messages into an auditable evidence trail.**

Recruitment scams no longer live in one place. A victim sees a polished job post, moves to WhatsApp or Telegram, receives a "task" with a small payout, and is then asked for a deposit, documents, or crypto. Each single message looks harmless; the fraud is only visible across the chain. Job seekers — especially first-time and cross-border applicants — have no tool that reads the whole thread and explains, with receipts, why it is a scam before money moves.

A typical thread from our evaluation set starts as a professional email from a supposed talent-acquisition officer, moves to a personal WhatsApp account because "the company line is busy," and then asks for an ID card and bank-account details before any interview. No single line proves fraud; the sequence does.

## 2. Proposed Solution

RecruiterTrail is a small language model fine-tuned on Adaption. It takes a recruitment conversation — a single post or a multi-channel thread — and returns a structured attribution report:

- `verdict`: legit / uncertain / scam, with `risk_score` 0–100
- `evidence[]`: verbatim quotes from the input, each annotated with why it is a red flag
- `tactics[]`: scam-tactic labels (advance fees, impersonated employer, unrealistic pay, secrecy/urgency, off-platform lure, document/bank harvesting, task-based bait, crypto payment, and related labels)
- `attribution_stage`: where the thread sits in the scam script (lure → trust-building → small payout → large extraction), or `none` for legitimate hiring
- `safe_next_step`: concrete verification actions (check the employer's real domain, never pay to work, where to report)

The central design constraint is evidence discipline: evidence must quote the input verbatim. If the model cannot cite it, it must downgrade the verdict. Legitimate postings are a first-class class — a tool that flags real jobs is worse than useless, so legitimate controls make up 30% of our seed and holdout data.

The demo is a single-file, standard-library Python app. It calls an OpenAI-compatible endpoint serving our fine-tuned checkpoint when `RECRUITERTRAIL_MODEL_URL` is set, mechanically rejects evidence quotes that are not verbatim substrings of the input, and otherwise falls back to a clearly labelled keyword heuristic. The fallback is never presented as the trained model.

## 3. Dataset Preparation

Real scam threads are scarce, private, and full of personal data; they cannot be scraped or shared. Synthetic generation was therefore a genuine requirement, not a shortcut.

We hand-wrote scenario templates with parameter variation and generated **300 seed examples** (scam 165 / legit 90 / uncertain 45; English 271, Thai 14, Chinese 15) covering 13 tactic labels across WhatsApp, Telegram, Email, SMS, LinkedIn, JobBoard, LINE, and WeChat, including threads that switch channel mid-conversation. All people, companies, amounts, and domains are fictional. A separate **100-row holdout** (scam 55 / legit 30 / uncertain 15) was kept out of training and generation prompts for independent evaluation. Validation confirmed that every evidence quote in all 400 rows is a verbatim substring of its thread, verdict/risk bands are consistent, and the holdout has zero exact or normalized near-duplicate overlap with the seed.

## 4. How We Used Adaption

This project uses Adaption end to end; each stage solved a real bottleneck.

### Invent-a-Dataset — synthetic data where real data cannot be used

We used Invent-a-Dataset to expand the seed design into **4,000 instruction rows** with a fixed output schema, verbatim-evidence requirements, a closed tactic-label set, and legitimate-posting controls. Generation started on 2026-12-12 02:14 (Asia/Bangkok) and used **400 credits** of the account's initial 1,000. The full generation prompt is in the public repository (`invent-prompt.md`).

### Adaptive Data — quality control and domain benchmarking

Adaptive Data evaluation of the generated dataset reported:

- **Quality score: 8.3 / 10**
- **Grade: B**
- **Domain percentile: 25.6**
- **Diversity: 0.19**

Spot-checking found evidence quotes generally verbatim, with one unrelated anomalous row, and the visible sample skewed toward scam examples; the UI did not expose a full class distribution. We report these limitations rather than smoothing them over: the percentile shows clear headroom, and class balance in the generated data is a known weakness to fix with a second adaptation pass.

### AutoScientist — training our own model

We trained with AutoScientist on the generated dataset: **Qwen/Qwen3.5-2B** (the smallest available base model in the run), **SFT with LoRA**, augmentation set to 0. A voucher covered the training cost, so training used **0 credits**; the account balance remained **600 credits** and no payment method was added.

Results reported by AutoScientist:

- **Win rate: adapted model 58 vs. base model 42**
- **Career & Workplace domain: 70 vs. 40**
- **Train loss: 0.3225**
- **Validation loss: 0.3882**
- Trained model: `adaption_qwen3_5_2b_recruitertrail_d9f3e961`; checkpoint exportable from Adaption

No third-party LLM API is used for the trained model; inference runs our own fine-tuned checkpoint.

## 5. Evaluation

Adaption's internal win rate (58 vs. 42) measures the adapted model against its base on dataset-derived evaluation. For an independent reference point, we scored a transparent keyword-heuristic baseline on our 100-row hand-labelled holdout, which never entered training or generation prompts:

| Metric (100-row holdout) | Keyword heuristic baseline |
|---|---|
| Verdict accuracy | 41.0% (41/100) |
| Scam recall | 18.2% (10/55) |
| Legit false-positive rate | 0.0% (0/30) |
| Evidence quotes verbatim | 100.0% (50/50) |

The heuristic is deliberately weak: it only fires on explicit payment/document keywords, so it misses impersonation and trust-building threads that have not yet asked for money — exactly the early-stage cases RecruiterTrail is built to catch. Its 0% legit false-positive rate also shows the cost of keyword matching: safety through silence. These are baseline numbers only; we do not claim holdout metrics for the trained checkpoint until its predictions have been generated and scored with the included `evaluate.py`.

Known limitations, stated plainly:

- **Synthetic-data bias.** Seed data comes from 28 hand-written scenario families with parameter variation; wording diversity is bounded, and the holdout shares scenario families with the seed, so holdout scores will overstate performance on truly novel scripts.
- **Generated-data skew.** The visible Invent sample skewed toward scam rows and included one anomalous row; full class distribution was not exposed by the UI.
- **English-first.** Thai and Chinese examples are present in the seed but are realism checks, not coverage; there are no Chinese holdout rows, so Chinese performance is unmeasured.
- **Uncalibrated risk scores.** Scores are assigned by verdict band, not calibrated probabilities.
- **Not a substitute for verification.** RecruiterTrail explains risk; it does not verify employers. Its safe-next-step output always routes back to official-domain checks and platform reporting.

## 6. Demo & Code

- Demo video: [INSERT VIDEO LINK — 2–3 minutes: obvious scam / grey zone / legitimate posting not flagged]
- Live demo: run locally per the repository README (`python3 demo.py`), or point `RECRUITERTRAIL_MODEL_URL` at an OpenAI-compatible endpoint serving the checkpoint.
- Public repository: [INSERT GITHUB LINK] — seed and holdout data, generation prompt, data documentation, evaluation script, demo app, and reproduction steps.

## 7. Impact & Next Steps

RecruiterTrail is built for the places victims actually are: job boards screening posts before publication, messaging platforms warning at the moment a thread moves off-platform or asks for documents, and campus career centers teaching first-time applicants what a scam script looks like with receipts attached. Because the model is small (2B) and the output is structured JSON, it can run as a screening layer rather than a chatbot.

Next steps: a second Adaptive Data pass to fix class balance and raise the domain percentile; scoring the exported checkpoint on the holdout and publishing those numbers; multilingual expansion (Thai and Chinese first, matching the seed design); preference pairs (DPO) to reward evidence quality; and employer-registry/domain checks to complement the model's judgement with ground truth.

## 8. Team

huihui + Weiweiwei88.
