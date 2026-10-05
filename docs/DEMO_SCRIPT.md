# Demonstration script

A twelve-minute demo in seven beats, with what to run and what to say.

Everything here is driven by `./demo.sh`. Run `./demo.sh check` the day before.

---

## Before you walk in

```bash
./demo.sh check
```

Expect: **345 passed**, **14 measures at 100%**, **6 of 8 real cases addressed**.

Then start the server and leave it running — it takes about fifteen seconds to load
SWI-Prolog and the model, and you don't want that pause in the room:

```bash
./demo.sh serve
```

Open two browser tabs and leave them ready:

| Tab | URL |
|---|---|
| 1 | `http://127.0.0.1:8077/` — the caseworker console |
| 2 | `http://127.0.0.1:8077/certificate/1` — the farmer's certificate |

> **Tab 2 will say "No certificate numbered 1." until you run beat 2.** That is correct —
> the ledger starts empty, and beat 2's audit creates certificate #1. Just **reload tab 2**
> when you get to beat 4. Do not be thrown by it during setup.

And one terminal, in the project folder.

> **If the server won't start:** something else is on port 8077. `pkill -f uvicorn`, then
> `./demo.sh serve` again.

---

## Beat 1 · Open with the data, not the code — 2 min

```bash
./demo.sh data
```

**Say:**

> Before I show you any software, here is why it exists. This is the NSS 77th round — a
> Government of India survey of 58,035 rural households. Look at the last two columns.

Point at the first row and the second-to-last row:

> A farmer with under a hundredth of a hectare — a landless cultivator — gets **28%** of
> his credit from banks and **56%** from moneylenders. A farmer with four to ten hectares
> gets **80%** from banks. That's a 52-point gap, and it runs in exactly the opposite
> direction to the RBI's own rule that banks must lend 10% of their credit to small and
> marginal farmers.
>
> The rules already protect these farmers. The KCC Master Circular covers tenant farmers
> and share croppers by name, at paragraph 4. **The gap isn't the rule. It's that nobody
> checks whether a refusal obeyed it.**

**Why this beat first:** it makes the project about a real problem rather than about
Prolog. Most students open with architecture. Opening with evidence is stronger.

---

## Beat 2 · The flagship case — 2 min

**Browser tab 1.** Click the preset **"Tenant farmer + collateral"**, then **Audit decision**.

**Say:**

> A tenant farmer in Bihar, no land in his own name, asks for ₹1,20,000. The bank refuses
> and records the reason as `no_land_title`.

Point at the amber banner:

> The refusal has been **stopped before it was issued** and sent for human review — because
> paragraph 4 of the KCC Master Circular covers tenant farmers explicitly, so the absence
> of land title is not a lawful ground.

Then scroll to **Breaches found**:

> And notice it found two more things the bank did wrong that had nothing to do with the
> refusal: it demanded collateral on a loan below the ₹2,00,000 collateral-free ceiling,
> and it charged 9.5% against the 7% concessional rate.

**If asked "where did the reason code come from?"** — point at `ground_source:
recorded_reason_code`. The bank's own words, not a guess.

---

## Beat 3 · The same facts, judged on two dates — 2 min

**This is the most technically distinctive part. Don't rush it.**

**Click the preset "Same facts, judged in 2024" first** — the flagship case from beat 2 is
a ₹1,20,000 loan, which is under the ceiling on *both* dates, so it shows the same breach
twice and will not demonstrate the flip. This preset is a ₹1,80,000 loan, which straddles
the change.

Then click **"Compare on another date"** and enter **2026-09-01**.

Verified result: **2024-06-01 → approved, no breach. 2026-09-01 → approved, one breach:**
`COLL-24/collateral-demand`.

**Say:**

> Nothing about the application changed. Only the day it is judged on.
>
> The collateral-free ceiling was ₹1,60,000 until January 2025 and ₹2,00,000 after. So a
> ₹1,80,000 loan with security taken is **lawful in June 2024** and **a breach in
> September 2026.** Same conduct, opposite answers.
>
> Every rule in the system carries the dates it was in force. A decision is judged against
> the law of the day it was made, not today's law.

**Then, in tab 1, go to the Registry tab and click "2018".**

> Here's the same registry on 1 January 2018. Only four of fourteen instruments were in
> force, and there was no KCC eligibility rule at all yet. The system says so rather than
> borrowing a rule that didn't govern.

---

## Beat 4 · The farmer's certificate — 2 min

**Browser tab 2 — reload it first** (beat 2 created the certificate it shows). Then
switch the language to **தமிழ்** or **हिन्दी**.

**Say:**

> The console is for a caseworker. This is the other reader — the farmer, who carries this
> to the Banking Ombudsman.
>
> Plain language, his own language, on a phone. The bank's reason in words rather than a
> code. What the rule says. Where to take it. A QR code the officer can scan to verify it.

Point at the dashed block:

> And notice the citation stays in **English**. `KCC-MC/4`, the full circular number. A
> translated circular number is useless to the officer who has to look it up.

Point at the amber caution at the top:

> This says the translation hasn't been checked by a native speaker and English is
> authoritative. I'd rather say that than pretend.

---

## Beat 5 · It can't be quietly altered — 1 min

Back in **tab 1**, at the bottom of the result: click **Verify**, then **Tamper test**.

**Say:**

> Verified — intact. Now I change one field: the decision from "review" to "approve".
>
> Altered. Each record's fingerprint includes the previous record's, so changing anything
> breaks the chain from that point on. And verifying needs only the certificate and a
> 32-byte key — no access to the bank's model or its data, no internet.

---

## Beat 6 · A defect I found in my own system — 2 min

**Terminal.** This is the beat that will make the strongest impression.

```bash
./demo.sh defect
```

**Say:**

> I want to show you a bug I found, because it's the most interesting thing in the project.
>
> Dates in the rule engine are compared as text. That's correct for ISO format. Watch what
> happened with **01/09/2026** — the ordinary way we write a date in India.

Point at the output:

> It sorted *before* every rule in the registry. So no law was in force, no protection
> applied, and **a tenant farmer refused for having no land title was left refused.** It
> produced no error. It just quietly gave the wrong answer — on the exact case the system
> was built for.
>
> It now refuses anything that isn't an ISO date rather than guessing. Twenty-six tests
> cover it.
>
> That's one of nineteen defects I found and fixed. Four of them shared a pattern: a
> silent fallback where there should have been a refusal.

**Why this works:** every project shows what worked. Showing that you attacked your own
system, found something that defeated its core purpose, and fixed it — that is what
separates engineering from a demo.

---

## Beat 7 · Close on honesty — 1 min

```bash
./demo.sh real
```

Let it scroll, then stop on the summary.

**Say:**

> Eight fact patterns reconstructed from real reported incidents — a Maharashtra
> government order, the Tamil Nadu farmers' protest in 2025, an RBI penalty on Union Bank
> for taking collateral it shouldn't have.
>
> **Six are addressed. Two are not, and I've documented both.**
>
> Tamil Nadu has no standing direction like Karnataka's, so I didn't invent one. And when
> a cooperative demands a no-objection certificate, that isn't a *reason* at all — so a
> reason-based auditor can't see it. That's a limit of the whole approach, not a missing
> rule.
>
> There's also an attack that defeats it: a bank that wants to refuse unlawfully can just
> write a different reason code. The system checks what the bank *says*, not what it *did*.
>
> It's at TRL 4 — validated in the lab. The next step needs real bank records, and that's
> a data-access problem, not a programming one.

**End there.** Don't recover into a positive. The honesty is the close.

---

## Quick reference

| Beat | Command or click | Minutes |
|---|---|---|
| 1 Data | `./demo.sh data` | 2 |
| 2 Flagship case | Console → "Tenant farmer + collateral" → Audit | 2 |
| 3 Two dates | Preset "Same facts, judged in 2024" → Compare → `2026-09-01`; Registry → 2018 | 2 |
| 4 Farmer certificate | Tab 2 → தமிழ் | 2 |
| 5 Tamper | Verify, then Tamper test | 1 |
| 6 Defect 16 | `./demo.sh defect` | 2 |
| 7 Real cases | `./demo.sh real` | 1 |

**If you have only five minutes:** beats 1, 2, 6. The problem, the system working, and
the defect you found.

---

## If asked to see more

| Ask | Do |
|---|---|
| "Show me the evidence" | `./demo.sh evidence` — all six tracks |
| "Show me the rules" | Open `src/rules/kcc_psl.pl`, scroll to INSTRUMENT REGISTRY |
| "Did you check against the real circulars?" | `docs/RULE_PROVENANCE.md` — 23 of 25 exact, 2 fixed |
| "How many tests?" | `python3 -m pytest` — 345 (269 core + 76 classifier) |
| "Rebuild the data from the PDFs" | `python3 -m src.data.extract_real` |
| "Is the API secure?" | `export KISANCERT_API_KEYS="you:$(openssl rand -hex 24)"` then serve — 401 without a key |

---

## Three answers to have ready

**"Why is the accuracy exactly 100%?"**
> Compliance isn't a prediction. Given correct facts and a correct reading, the provision
> decides the matter. The 100% is two implementations of the same reading agreeing — a
> consistency check, not validation. It did catch a real defect. But the 22 golden cases,
> hand-written from the circular text, are where the engine can actually fail.

**"Is the dataset real or synthetic?"**
> The population is real — 58,035 households, every characteristic traced to a named table
> in a named government report. The bank's decision layer is modelled, because no such
> data is public anywhere, and its one free parameter is fitted to a real measured
> quantity. Part E reports how close it lands: within 0.94 percentage points.

**"Where is the 'neuro' in neuro-symbolic?"**
> The neural model is the thing being audited, not the contribution. It stands in for the
> bank's existing risk engine. On real repayment data it scores AUC 0.82; in-domain it's
> 0.65 against a modelled label, which says nothing about the world, and I report it that
> way.
