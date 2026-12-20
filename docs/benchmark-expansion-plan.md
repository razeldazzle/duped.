# Benchmark expansion plan (n=10 → 40–60)

The current benchmark cannot support the conclusions the project needs. This
plan grows it to a size where the pilot findings in
`evaluation-failure-study.md` can be confirmed or falsified.

## Targets

| Label | Now | Target | Constraint |
|---|---|---|---|
| LIKELY ACCURATE | 6 | 12–15 | mix of publishers, incl. deliberately plain stories |
| POTENTIALLY MISLEADING | 3 | 12–15 | **article URL mandatory** (see below) |
| SENSATIONALISED | 1 | 8–10 | include "positive bait", not only scary stories |
| MISSING CONTEXT | 0 | 8–10 | label undefined without an article — URL mandatory |
| UNSUPPORTED | 0 | 8–10 | URL optional; the construct is a headline with nothing checkable |

**Total: 40–60 items.** At least 40, so a single flipped item moves the score
by ≤2.5% instead of 10%.

## Rules

1. **Article text for every PM and MISSING CONTEXT item.** The pilot's largest
   miss cluster was labels that depend on context the model never saw. A PM
   row without article text doesn't test framing detection — it tests the
   model's priors. Store the URL; the eval harness fetches and truncates as
   today, and `article_fetched` records whether extraction succeeded.
2. **Label blind.** New items enter `data/benchmark_v2_template.csv` with
   labels hidden from any model output first; label before ever running the
   model on the item. Post-hoc labels contaminate the benchmark.
3. **Use the blind packet protocol** (`data/blind_packet.csv`) for the labelling
   pass: confidence column mandatory, notes for anything below High.
4. **One row per publisher per framing mechanism** where possible — the pilot
   had no publisher-level signal at n=10; keep the new set spread enough that
   clustering checks stay possible.
5. **Freeze before evaluating.** Once labelling closes, the file is immutable;
   any later label change is a new version (v2.1, v2.2…) with a written
   justification row. Never edit in place (the `sample.csv` clobber is the
   cautionary tale — `misinfo_batch.py` destroyed its own input file).

## Schema (`data/benchmark_v2_template.csv`)

`id, headline, publisher, industry, url, article_fetched, true_label,
confidence_H_M_L, labelled_date, note`

- `article_fetched`: `yes/no/pending` — filled by the harness, not the labeler
- `confidence_H_M_L`: from the blind pass; Low items are audited before use
- `labelled_date`: when the blind label was entered (needed for the
  "re-label after 2 weeks" reliability check later)

## Sequencing

1. Blind re-label of the existing 13-item packet (this week) — establishes
   intra-rater agreement before scaling the same process
2. Collect 30–50 new headlines (mainstream + tabloid), enter into template
   without labels
3. Blind-label the new rows; audit Low-confidence items
4. Re-run the eval harness with run metadata recorded (unblocks the two bugs
   documented in the study §4)
5. Re-test the pilot's three clustering claims on n=40–60
