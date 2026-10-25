# Final review: the exact script

**What to show and what to say, in order.** About **13 minutes**, then questions. Read the **SAY** boxes word for word the first few times, then say them in your own voice. Do the **SHOW** steps exactly.

---

## 0. Set up (before you walk in: 3 minutes)

**Screen layout.** Put these on your screen so you never have to hunt:

| Where | What | How |
|---|---|---|
| Terminal | open in the project folder | `cd "/Users/hariharansundaramoorthy/Documents/my projects/kisancert"` |
| Browser tab 1 | the caseworker console | `http://127.0.0.1:8077/` |
| Browser tab 2 | the farmer's page | `http://127.0.0.1:8077/certificate/1` (says "No certificate numbered 1" until your first audit. That is correct.) |
| Three image windows | the architecture pictures | run once: `open docs/diagrams/fig1_architecture.png docs/diagrams/fig2_gate.png docs/diagrams/fig3_certificate.png` |
| PDF window | the final report, as your backup | `open docs/SWE3004_Final_Report_KisanCert_22MIS0340.pdf` |

**Check the server is alive** (it should be, and its ledger is empty):

```bash
curl -s http://127.0.0.1:8077/api/health
```

It must print `{"status":"ok"}`. If it prints nothing, start it and wait 15 seconds:

```bash
rm -f data/ledger.db data/api_audit.db
./demo.sh serve
```

**Rule:** do not click Audit on anything before the review starts. The first audit must be the flagship case, so it becomes certificate #1.

---

## 1. Run sheet

| Time | Scene | SHOW |
|---|---|---|
| 0:00 | **1. The problem** | Terminal: `./demo.sh data` |
| 1:15 | **2. The gap** | same table on screen |
| 2:00 | **3. The six steps** | the three architecture pictures |
| 4:15 | **4. Demo: the flagship case** | Browser tab 1 |
| 5:30 | **5. Demo: the bank's own words** | Browser tab 1 |
| 7:00 | **6. Demo: the same facts on two dates** | Browser tab 1 |
| 8:30 | **7. Demo: the farmer's page** | Browser tab 2 |
| 9:30 | **8. Demo: it can't be quietly altered** | Browser tab 1 |
| 10:00 | **9. A defect I found in my own system** | Terminal: `./demo.sh defect` |
| 11:00 | **10. The evidence** | Report PDF, page 63 (Table 7.1) |
| 12:15 | **11. Limits, next steps, close** | nothing: look at them |

**Short on time (8 minutes):** Scenes 1, 3 (quickly), 4, 9, 11.

---

## Scene 1. The problem (0:00 to 1:15)

**SHOW:** Terminal. Type `./demo.sh data` and press Enter. Leave the table on screen.

**SAY:**

> Good morning. My project is called KisanCert. I'll start with one farmer.
>
> Ramesh farms two acres in Bihar, on land he leases, so he is a tenant farmer. He applies for a loan of one lakh twenty thousand rupees under the Kisan Credit Card scheme. The bank refuses, and the reason it records is "no land title".
>
> Here is the problem. The RBI's Master Circular on the Kisan Credit Card scheme, at paragraph 4, says the scheme covers "tenant farmers, oral lessees and share croppers", by name. So the reason the bank gave is exactly the reason that rule was written to remove. But nobody checks. Ramesh doesn't know the circular exists, and he goes to a moneylender.
>
> This is not rare. *(Point at the table.)* This is a Government of India survey of fifty-eight thousand rural households. Look at the last two columns. A farmer with under a hundredth of a hectare, a landless cultivator, gets twenty-eight percent of his credit from banks and fifty-six percent from moneylenders. A farmer with four to ten hectares gets eighty percent from banks.
>
> The farmers the law protects most clearly get the least. **The rule is fine. What is missing is anything that checks whether a refusal obeyed it.**

---

## Scene 2. The gap (1:15 to 2:00)

**SHOW:** nothing new. Keep the table.

**SAY:**

> Existing software doesn't do this. Credit scoring predicts the chance of default. Explainable AI tells you which input mattered, which is a number, not a law. Rules-as-code tools work out your own entitlement, but they don't judge someone else's decision.
>
> Nothing takes the reason a bank gave, tests it against the rule in force on that day, stops the refusal, and leaves the farmer holding something he can carry to a grievance forum. That is what I built.

---

## Scene 3. The six steps (2:00 to 4:15)

**SHOW:** Switch to the picture `fig1_architecture.png` (the six-layer architecture). Point at each step as you say it.

**SAY:**

> KisanCert is neuro-symbolic: a learned part and a rule part, with the rules in charge. The risk model is ordinary. It only stands in for the bank's own system, so it is the thing being audited, not my contribution. My contribution is the dated rule layer, the gate, and the verifiable record. There are six steps.
>
> **Step one, the ground.** What reason did the bank give? The bank's own recorded code comes first. If the bank wrote a sentence instead, a small text classifier reads it, but only if it is at least ninety-nine percent sure. Only if no reason was recorded at all do I guess from the risk model, and that is always labelled "inferred".
>
> **Step two, the rule engine.** The RBI rules are written in Prolog, as logic. There are fourteen RBI instruments, and each is stored with the dates it was in force. So a decision is judged against the law of the day it was made. For example, a loan of one lakh eighty thousand with collateral taken is lawful in June 2024, because the collateral-free limit was one lakh sixty thousand, and it is a breach in September 2026, because the limit is now two lakh. Same facts, different answers, because the law moved.

**SHOW:** Switch to `fig2_gate.png` (the gate).

> **Step three, the gate.** If the refusal rests on a ground the rules disallow, it is blocked and sent to a human. The gate can stop a refusal. It can never create one. No code path turns an approval into a refusal.

**SHOW:** Switch to `fig3_certificate.png` (the certificate and hash chain).

> **Step four, the certificate.** Every result is written into a ledger. Each record is hashed together with the previous one and signed with Ed25519, so changing any record breaks everything after it.
>
> **Step five, verification.** Anyone holding the issuer's public key can check a certificate, without the bank's model or the bank's data. The answer is one of three: intact, altered, or unattributable.
>
> **Step six, the interfaces.** A console for a caseworker, and a phone page for the farmer in five languages. Let me show you.

---

## Scene 4. Demo: the flagship case (4:15 to 5:30)

**SHOW (click in this order):**

1. Browser **tab 1** (`http://127.0.0.1:8077/`).
2. Click the button **"Tenant farmer + collateral"**.
3. Click **"Audit decision →"**.
4. Wait one second. The amber **MANDATORY REVIEW** banner appears.

**SAY:**

> This is Ramesh. A tenant farmer in Bihar, no land in his own name, asking for one lakh twenty thousand. The bank decided "deny" and recorded the reason `no_land_title`.

**SHOW:** Point at the amber banner.

> The refusal has been stopped before it was issued, and sent for human review. Paragraph 4 of the KCC Master Circular covers tenant farmers by name, so the absence of a land title is not a lawful ground.

**SHOW:** Point at **"lender's recorded code"** under "Ground tested".

> Notice where the reason came from. It is the bank's own recorded code, not a guess.

**SHOW:** Scroll down to the three breach lines.

> And it found two more things the bank did wrong, nothing to do with the refusal: it demanded collateral on a loan below the two-lakh collateral-free limit, and it charged more than the seven percent concessional rate.

---

## Scene 5. Demo: the bank's own words (5:30 to 7:00)

**SHOW:**

1. Scroll back up. Click **"Refusal in the bank's own words"**.
2. Click **"Audit decision →"**.

**SAY:**

> A real bank doesn't write `no_land_title` in a box. It writes a sentence. This one wrote: "Applicant could not furnish land ownership documents."

**SHOW:** Point at the amber words **"read from the lender's own words by a text classifier"** in the Ground tested area.

> A text classifier reads it as a land-title ground, and the same rule fires. Notice the certificate says the ground was read from text. It is marked as an inferred reading, not a recorded fact.

**SHOW:** Click in the **Recorded reason code** box, clear it, type `patta not available`, click **"Audit decision →"**.

> Now the honest half. *Patta* is the Tamil Nadu land record, exactly the kind of word I want caught. This time the classifier does not act, and the refusal stands. The model ranks it correctly, but at point nine eight seven, and my confidence floor is point nine nine.
>
> That floor is not arbitrary. I collected thirty-five real refusal sentences from State Level Bankers' Committee agendas and RBI reports. Adding them forced the floor up from point nine three to point nine nine, because nothing lower stayed safe. At that floor it acts on only one real phrasing in seventeen.
>
> **So it is safe and nearly silent. I did not lower the floor to make that number look better.** This is the one place the project gave me a negative result, and I have reported it as one.

---

## Scene 6. Demo: the same facts on two dates (7:00 to 8:30)

**SHOW:**

1. Click **"Before the registry's KCC rules (2018)"**.
2. Click **"Compare on another date"**. A box appears: type `2026-09-01` and press OK.
3. A small table appears with two columns: 2018-01-01 and 2026-09-01.

**SAY:**

> Same farmer as before. The only thing I changed is the day it is judged on.
>
> In January 2018 my registry holds no Kisan Credit Card rule, because the Master Circular I encode is dated July 2018. So there is nothing to test the refusal against: the system finds no breach, and it tells you which rule it bound to instead. In 2026 the circular is in the registry, paragraph 4 covers him, and the refusal is stopped.
>
> I want to be precise about what this shows. An earlier Master Circular, from 2017, had the same paragraph 4, and I have not encoded it. So this is the dated registry at work. It is not a claim that the law changed in 2018.

**SHOW (optional, 30 seconds):** Click **"Same facts, judged in 2024"**, click **"Audit decision →"**, then **"Compare on another date"** and type `2026-09-01`.

> Here is a genuine change in the law. The collateral-free limit was one lakh sixty thousand until the end of 2024, and two lakh from 1 January 2025. This loan of one lakh eighty thousand, with collateral taken, shows no breach in June 2024, and shows a breach in September 2026. The bank's decision is the same both times. Only the law is different.

---

## Scene 7. Demo: the farmer's page (8:30 to 9:30)

**SHOW:**

1. Click browser **tab 2**. **Press reload.** (It said "No certificate numbered 1" before. Your first audit created certificate #1.)
2. Click **தமிழ்** (or **हिन्दी**).

**SAY:**

> The console is for a caseworker. This is the other reader: the farmer, who would carry this to a grievance forum, such as the RBI Ombudsman or the district consultative committee.
>
> It is in his own language, on a phone. It says the bank's reason in words, what the rule says, where to take it, and there is a QR code an officer can scan to check it.

**SHOW:** Point at the line `KCC-MC/4` and the long circular name below it.

> The citation stays in English on purpose. A translated circular number is useless to the officer who has to look it up.

**SHOW:** Point at the amber notice at the top.

> And this notice says the translation has not been checked by a native speaker, and the English is authoritative. I would rather say that than pretend.

---

## Scene 8. Demo: it can't be quietly altered (9:30 to 10:00)

**SHOW:**

1. Click browser **tab 1**.
2. Scroll to the bottom of the result. Click **"Verify"**. It says **Valid**.
3. Click **"Tamper test — flip the decision"**. It says **Altered**.

**SAY:**

> Verified: not altered since it was issued. Now I change one field, the decision, from "review" to "approve". Altered. Each record's fingerprint includes the previous record's, so changing anything breaks the chain from that point on. And to verify, you need only the certificate and a thirty-two-byte public key. No bank model, no bank data.

---

## Scene 9. A defect I found in my own system (10:00 to 11:00)

**SHOW:** Terminal. Type `./demo.sh defect` and press Enter. Three lines appear. Point at the second.

**SAY:**

> I want to show you a bug I found in my own system, because it is the most interesting thing in the project.
>
> Dates in the rule engine are compared as text. That is correct for the standard date format. Now look at the second line, 01/09/2026, which is the ordinary way we write a date in India. It used to sort before every rule in the registry. So no law was in force, no protection applied, and a tenant farmer refused for having no land title was left refused. **It produced no error. It just quietly gave the wrong answer, on the exact case the system was built for.**
>
> It now rejects anything that is not a standard date, instead of guessing.
>
> That is one of twenty-five defects I found and fixed, each with a regression test. Others included the verifier trusting a key printed on the certificate, which let a forger's own key return "intact", and a single odd character in a request that could freeze the whole service. Four of them shared one pattern: a silent fallback where there should have been a refusal. The design rule that came out of that is: where the system cannot establish an answer, it says so instead of guessing.

---

## Scene 10. The evidence (11:00 to 12:15)

**SHOW:** Switch to the report PDF. Go to **PDF page 63** (report page 50, Table 7.1, "Results of the Six Evaluation Tracks"). Point at the rows as you mention them.

**SAY:**

> How do I know it works? Six ways, and they are not equal in weight.
>
> A: twenty-two golden cases, written by hand from the circular text before the engine ran. Twenty-two of twenty-two. This is the strongest test, because the engine could genuinely have failed it.
>
> B: a thousand generated applications, checked against an independent second implementation. A hundred percent agreement. I want to be clear about what that means: it is two implementations of one reading agreeing. It is a consistency check, not proof that my reading is right. And when the ground has to be guessed from the model, it is right only seventy-four percent of the time.
>
> C: a hundred edits to signed certificates, a hundred detected, for edits made without the signing key. D: the right law is picked at all fifty-three date boundaries in the registry. E: my test population matches the real survey to within point nine four of a percentage point. F: an old assessment re-run after the registry gains later law comes out byte for byte identical.
>
> And seven hundred eighteen automated tests: seven hundred seventeen pass, and one is opt-in.

---

## Scene 11. Limits, next steps, close (12:15 to 13:30)

**SHOW:** Nothing. Look at them, not the screen.

**SAY:**

> The limits, which I'll state myself. It has never seen a real bank's records. It is at technology readiness level four: validated in the laboratory. The bank decisions in my test data are modelled, because no public dataset of them exists anywhere. A bank that writes a different reason code defeats it, because it audits what the bank says, not what the bank did. A co-operative demanding a no-objection certificate is not a "reason" at all, so it cannot see that. The ledger is tamper-evident, not tamper-proof, and today the verifier is written in Python.
>
> What I would do next: first, a second person to write expected outcomes from the circular text independently, because one person read these circulars and that is my biggest remaining gap. Second, native speakers to check the translations. Third, a bank adapter with anonymised real decisions, which is what takes it from level four to level five.
>
> **In one line: the rules already protect these farmers. KisanCert is a way to check that the rules were obeyed, on the date that mattered, and to leave the farmer holding proof.** Thank you. I'm happy to take questions.

---

## If something goes wrong

| What happens | What you do |
|---|---|
| A page won't load | Reload it. If still stuck: `pkill -f uvicorn`, then `./demo.sh serve`, wait 15 seconds. |
| Tab 2 says "No certificate numbered 1" | You haven't run Scene 4 yet. Run it, then reload tab 2. |
| A button does nothing | Wait three seconds and click once. Do not click repeatedly (there is a rate limit). |
| The demo breaks | Say: "Let me show that from the report instead." Open the report PDF at **page 57** (Chapter 6, Fig. 6.1, the console) and keep talking. Never debug in front of them. |
| You forget a line | Say the next scene's first sentence. Nobody knows the script. |

## Six answers you must have ready

**Why is everything 100 percent?**
> Because compliance isn't a prediction. Given correct facts and a correct reading, the provision settles the matter, so two implementations agree. It is a consistency check. The golden cases are where it could fail, and where the answer isn't 100 percent, such as the fallback at 74 percent, I report it.

**Is the data real?**
> The population is real in structure: 58,035 households from a government survey, cross-checked against the Agriculture Census. The bank's decision is modelled, because no public dataset of those exists, and its one free parameter is fitted to a real measured share. I report how close it lands.

**How do you know your reading of the law is right?**
> I checked 25 provisions word by word against the published text: 23 matched, 2 didn't, and I fixed both. This week I re-read them against RBI's own pages. But one person read the circulars, and a second independent reader is my first piece of future work.

**What stops a bank writing a different reason?**
> Nothing. It audits the reason the bank records. The one partial check is that it flags a reason the applicant's own file contradicts.

**Who holds the signing key?**
> The certificate proves the record was not changed since the issuer signed it, not that the issuer is independent. If a lender runs it, the lender is the one party it doesn't defend against. The intended deployment is an independent holder, which I haven't built.

**What is new?**
> No work I reviewed does all three for an individual credit decision: judges it by the provision in force on the decision date, uses a reconciliation that can never turn an approval into a refusal, and issues a record a holder of the public key can verify without the bank's model or data.

## Never say

"100% accurate" · "proves the bank broke the law" · "legally binding" · "blockchain" · "tamper-proof" · "anyone can verify it" · "patented" · "used by banks" · "the AI decides".
