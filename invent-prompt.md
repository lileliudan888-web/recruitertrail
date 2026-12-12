# Adaption Invent-a-Dataset — generation prompt (RecruiterTrail)

Purpose: expand the 300 hand-written seed rows (`seed.jsonl`) to 3,000–5,000
instruction rows for AutoScientist SFT. Paste the prompt below as the
`dataset_prompt`. Recommended settings: instruction dataset, 4,000 rows
(within the Free single-run cap of 5,000), run `estimate=True` first to get
the credit quote before generating.

---

## dataset_prompt (paste verbatim)

Generate a dataset for training a model that attributes recruitment-scam
message threads. Each row is one instruction example.

INPUT (the prompt): a recruitment conversation thread, formatted exactly as
one message per line:
`[Channel] speaker: message text`
Channels are one or more of: WhatsApp, Telegram, Email, SMS, LinkedIn,
JobBoard, LINE, WeChat. Speakers are `recruiter` and `candidate`. Threads
have 3–8 messages and may switch channel mid-thread (for example, starting
on Email or LinkedIn and moving to WhatsApp). The candidate asks natural
follow-up questions; the recruiter's script escalates or clarifies over the
thread.

OUTPUT (the completion): a single JSON object, no markdown fences, with
exactly these fields:
- "verdict": one of "scam", "legit", "uncertain"
- "risk_score": integer 0–100 (scam 78–98, uncertain 38–68, legit 2–22)
- "evidence": array of 2–4 objects {"quote": ..., "why": ...}. Every
  "quote" MUST be copied verbatim, character for character, from the input
  thread. Never paraphrase, never invent a quote. "why" is one sentence
  explaining why the quote supports the verdict.
- "tactics": array of labels from this closed set only:
  fake_recruiter, impersonation, task_scam, crypto_deposit, advance_fee,
  document_harvesting, bank_account_mule, off_platform_lure,
  unrealistic_pay, urgency_secrecy, fake_check_overpayment,
  data_entry_scam, investment_task. Legit rows use an empty array.
- "attribution_stage": one of "lure", "trust_building", "small_payout",
  "large_extraction", "none" (legit rows use "none").
- "safe_next_step": one or two sentences of concrete, safe advice. Never
  suggest confronting, scamming back, or doxxing anyone.

DISTRIBUTION (strict):
- 55% scam, 30% legit, 15% uncertain.
- Scam rows cover all tactics above, roughly evenly; combine 1–3 tactics per
  thread the way real scripts do (lure → small payout → deposit demand).
  Include task/like-and-earn scams, crypto wallet activation, impersonated
  employers moving off-platform, advance fees (training, equipment, visa,
  background check), fake-check overpayment, money-mule recruitment,
  data-entry fee scams, overseas-job visa fees, and investment-signal
  "jobs".
- Legit rows are genuinely legitimate hiring: corporate recruiters using
  official domains and careers pages, licensed agencies that charge the
  employer, platform escrow contracts, university career centers,
  referrals, government postings, small local businesses, structured
  internships. Legit rows must contain positive verification signals
  (official domain, no-fee statements, in-person process) quoted as
  evidence. A legit row must never contain a payment request.
- Uncertain rows have mixed signals and NO decisive money/document ask yet:
  vague employer, above-market pay, personal email, off-platform move with
  a real interview offered, commission-only roles, licensed crypto
  employers, overseas placement without details. The safe_next_step must
  name the specific verification that would resolve the uncertainty.

QUALITY CONSTRAINTS:
- All people, companies, amounts, and links are fictional. Use generic or
  invented company names; never use real company names, real phone numbers,
  real email addresses, or real personal data.
- Evidence quotes verbatim is the top priority; a row whose quote does not
  appear in the input is worthless.
- Verdict must follow from the quoted evidence. If there is no payment,
  deposit, document, or bank-detail ask and no impersonation, it is not
  "scam" — use "uncertain" or "legit".
- Vary names, roles, cities, currencies (USD, EUR, THB), amounts, phrasing,
  message length, and thread structure. Avoid repeating the same opening
  line; no two rows should be near-duplicates.
- Language: 88% English, 6% Thai, 6% Chinese threads (evidence quotes stay
  in the thread's language; "why" and "safe_next_step" may match it).
- Keep threads realistic: typos and informal chat style are fine for
  WhatsApp/Telegram/LINE/WeChat; email threads are more formal.

---

## After generation — acceptance checks (do not skip)

1. Sample 50 rows: evidence quotes verbatim in input (target ≥ 90%;
   below 80% → fix prompt and regenerate once, per plan).
2. Check verdict distribution ≈ 55/30/15 and that legit rows contain no
   payment request.
3. Run Adaptive Data (dedupe + hallucination mitigation), record quality
   score and domain percentile before/after, screenshot leaderboard.
4. Never mix `holdout.jsonl` into training or generation prompts.
