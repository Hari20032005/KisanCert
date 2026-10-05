# Refusal phrasings

`refusal_phrasings.csv` is the training and evaluation data for
`src/model/reason_classifier.py`. It lives here and not in `data/real/` because
`data/real/SOURCES.md` promises nothing in that directory is hand-written. Most of this
file is.

## Provenance tiers

Every row says where it came from. They are reported separately in every evaluation and
never blended.

| `provenance` | Meaning | Rows |
|---|---|---:|
| `source_verbatim` | Text in quotation marks in this repo's docs, or a title returned by a web search, attributable to a named outlet. All are headlines or one journalist's sentence. | 5 |
| `source_paraphrase` | This repo's wording of a named source (a news report, an RBI working-group finding, a state direction). | 7 |
| `user_brief` | The four phrases in the task that asked for this classifier. No source named. Held out of the final model (`split_role = test_only`). | 4 |
| `author_written` | Written by the assistant that built the classifier, to cover the regional land-record vocabulary and the procedural barriers. No external source. | 223 |

**There is no bank-authored refusal text in this file.** The twelve external rows are
third-party descriptions of the practice, in a different register from a loan officer's
reason field. The original page was opened for none of them: the hosts were not
reachable from the environment that built this (`fetch_status` records this per row).

## What a label is anchored to

`label` is `landholding`, `credit_score` or `other`. `label_basis` names the entry of
`REASON_CODE_MAP` the phrase paraphrases (for example `land_records_unavailable`). That
mapping is the repo's own, written by the project author, so a label is anchored to the
rule base's vocabulary and not to an independent reading. **No second person has labelled
these rows.** Inter-annotator agreement is the thing that would turn a phrase's source into
a label's source, and it has not been measured.

Two label groups are legal judgements and are marked `boundary = 1`:

* `encumbrance`: an encumbrance certificate evidences registered charges on a property,
  which is security diligence and not title, so it is labelled `other`. Below ₹2 lakh,
  demanding security is itself a collateral-free breach, not a landholding ground. This is
  unsourced.
* `boundary_land_security`, `boundary_cibil_default`: phrases that share vocabulary with an
  actionable class and are not one (a CIBIL report showing a defaulter is `prior_default`,
  not `credit_score`).

## Columns

`id, text, label, ground_detail, provenance, split_role, group, register, boundary,
label_basis, source, url, retrieved, locator, fetch_status`

`group` is what the evaluation holds out: a regional record (patta, chitta, adangal,
RTC/pahani, 7/12, khatauni/jamabandi, record of rights), a kind of procedural barrier, or
one real-world event. `url` is filled only where a search returned one; it is not evidence
that the page was read.

## Adding real rows

This is what the classifier needs and what it does not have: phrases a *bank or a
cooperative society wrote*, with the source named. Add rows, keep `provenance` honest,
then re-run

    python3 -m src.model.train_reason_classifier

which re-derives the floor from all of it and rewrites `eval/reason_classifier_summary.json`.
The tests fail if the committed summary does not match this file's hash.

Candidate sources, none of them opened by whoever built this: state-level bankers'
committee minutes that list reasons for rejecting KCC applications; parliamentary
questions on KCC rejections; High Court judgments that quote a bank's rejection letter;
RBI Ombudsman case summaries.

## Scope

Latin script only. Text in Devanagari, Tamil or Kannada script shares no character n-grams
with this data and abstains.
