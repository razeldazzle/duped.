# Why Duped. disagrees with me: a short study of evaluation failure

**Status: miss-coding complete; blind re-label complete (§5.1); first clean
v2 measurement done (§8): 80% ± 10 over three traceable runs; two-rater
annotation study complete (§9): κ=0.24 overall, cognitive forcing κ −0.08 →
0.52; benchmark expansion plan in §7, 10/40+ rows labelled.**

> **Read this as a pilot.** Ten benchmark items and 13 miss-events are enough
> to *generate* hypotheses about why Duped. fails, not to *confirm* them.
> Every proportion below is indicative only; §7 defines the 40–60-item
> expansion that would turn each claim into a measurable one.

The README reports 60–70% agreement between Duped. and my hand labels. This
document asks the more useful question: *what is happening inside the
disagreement?* It codes every miss from the three archived evaluation runs,
looks for clustering by framing type, and sets up a blind re-label to test the
one untested component in the loop — me.

## 1. Data

Three archived runs of `misinfo_eval.py` against the 10-item benchmark
(`results_round1/2/3.csv`). Round configurations are not fully recoverable from
the artifacts (no model/prompt/temperature metadata was recorded at the time);
README context indicates r1 = baseline, r2 = +rules, r3 = +few-shot.

Recorded agreement: **r1 6/10 (60%), r2 5/10 (50%), r3 6/10 (60%)**.

> Note: the README's headline table cites a 70% baseline run. That run is not
> among the archived artifacts. The figures used here are the ones that exist
> on disk. Disagreement is therefore 40–50% across recorded rounds, not 30%.

Across the three rounds there are **13 miss-events on 7 distinct headlines**.
Four headlines were classified correctly in all three rounds.

## 2. Coding the misses

Each miss-event was assigned a primary cause from four categories:

| Code | Definition |
|---|---|
| **MISSING-CONTEXT** | My label depends on information in the article that was not shown to the model (or wasn't fetched), so the model *could not* reach it from the headline alone. |
| **FRAMING-READ** | The model saw the framing but read its communicative intent differently than I did. |
| **BOUNDARY** | The miss is a SENSATIONALISED / POTENTIALLY MISLEADING taxonomy-boundary call; both readings are defensible. |
| **LABEL-DRIFT** | On reflection, my label looks wrong or unstable. |

| # | Headline (short) | True | r1 / r2 / r3 | Misses | Primary cause | Secondary |
|---|---|---|---|---|---|---|
| 1 | Southport survivor, George Cross | PM | LA / LA / LA | 3 | MISSING-CONTEXT | — |
| 2 | Nigerian girls filming way back to school | PM | LA / LA / LA | 3 | MISSING-CONTEXT | — |
| 3 | Lake Tahoe bear opens car door | SENS | PM / LA / SENS | 2 | BOUNDARY | FRAMING-READ |
| 4 | 23/5 overnight stock trading | LA | PM / PM / LA | 2 | FRAMING-READ | MISSING-CONTEXT |
| 5 | 'Ring' actor questioned Jensen Huang | PM | PM / PM / SENS | 1 | BOUNDARY | FRAMING-READ |
| 6 | 7 interiors trends big in 2027 | LA | LA / LA / SENS | 1 | FRAMING-READ | LABEL-DRIFT? |
| 7 | Forecast warns of storms after tornado outbreak | LA | LA / PM / LA | 1 | FRAMING-READ | — |

Distribution over 13 miss-events: **MISSING-CONTEXT 6, FRAMING-READ 5,
BOUNDARY 2** (primary codes; BOUNDARY overlaps with FRAMING-READ in items 3
and 5). LABEL-DRIFT is a flagged possibility on one item, not a confirmed
code. On 13 events the split between the top two causes (6 vs 5) is one
headline away from a tie — read the ordering as a hypothesis to test on the
expanded benchmark, not a measured result.

### What the codes mean in practice

**MISSING-CONTEXT (Southport, Nigerian girls).** The model's own reasons make
the failure mode explicit: *"the headline reports a genuine award"* (Southport,
r3); *"the headline is likely accurate as it is a factual report"* (Nigerian
girls, r2). Both labels were assigned because of *how* the story is framed by
selection — a reading that requires knowing what the reporting omits. From a
headline alone, the model's answers are correct statements about the sentences
it was given. This is a design limitation surfacing as an eval failure: my
labels test context-sensitivity the benchmark format does not deliver.

**FRAMING-READ (23/5 trading, tornado, 2027 trends).** The model engages with
the actual headline text but draws different intent conclusions — reading "is
going as… launch overnight hours" as a trend-implication (r2: "implies a broad
trend… relatively minor development") and over-reading causal ambiguity in
"After" (r2). These are legitimate disagreements between two framers, not
obvious errors.

**BOUNDARY (bear, Ring actor).** The bear headline received three *different*
verdicts across three rounds (PM, LA, SENS). The Ring actor headline flipped
PM → SENS in the few-shot round, with the model rejecting the headline's claim
as fabricated — which straddles "steering belief" (PM) and "attention bait"
(SENS). These items sit on the taxonomy's weakest seam, consistent with
README finding 2.

## 3. Clustering (pilot-scale signals)

Each pattern below held for every item in this pilot, but n=10 means a single
new item could flatten any of them. Treat them as claims the expanded
benchmark must falsify.
**By label.** All three POTENTIALLY MISLEADING items account for 7 of 13
miss-events; PM recall was 1/3 in r1 and r2, 2/3 in r3. Every persistent miss
(≥2 rounds) is a PM or SENS item. The two labels describing *communicative
intent* produce 11 of 13 misses; the six LIKELY ACCURATE items produce only 2
miss-events (both in single rounds).

**By framing mechanism.** The two 3-for-3 misses are both framing-by-selection
items (what the story leaves out), not wording items. Wording-based framing
(sensational language, loaded verbs) is at least sometimes detected;
selection-based framing was detected zero times.

**By publisher.** With n=10 the split (2 tabloid, 8 mainstream) is too small
for any publisher-level claim.

**Model instability.** Four of ten headlines changed verdict between rounds on
identical inputs (items 1, 3, 4, 5 in the table). Round-to-round score movement
is thus partly the model flipping, not prompt quality — 4 flipped items in a
10-item benchmark is ±40% noise exposure. This is README finding 3 made
concrete: with this instability, single-run agreement is not a measurable
property of the configuration at all.

## 4. Two meta-findings about the evaluation itself

1. **The best score is unarchived.** The 70% baseline figure in the README
   does not correspond to any file in the repo. Recorded evidence says 60/50/60.
2. **`sample.csv` self-clobbered.** `misinfo_batch.py` uses the same file for
   `INPUT_FILE` and `OUTPUT_FILE`, destroying its own input on the first run.
   The original sample list (with labels) no longer exists; 3 output rows
   survived. Any conclusion drawn from "the sample" is unevaluable.

Both are failure modes of evaluation *infrastructure*, not of the model —
and both would have been caught by run metadata and immutable datasets
(see README "What it can't do", items 3–4).

## 5. Blind re-label: protocol and results

The untested component in this loop is me. No inter-rater reliability exists,
and the labels in all analyses above are treated as ground truth. Protocol:

1. `data/blind_packet.csv` — 13 headlines (10 benchmark + 3 sample survivors),
   shuffled with a fixed seed (42), original labels removed. Fill
   `label_you_choose`, `confidence_H_M_L`, and a one-line note per item,
   **without re-opening `benchmark.csv`** first.
2. To reach the ~20-item target, add ≥7 fresh headlines (mainstream + tabloid,
   not from the benchmark) to the packet before labelling.
3. Compare against `data/blind_packet_key.csv`. Report (a) intra-rater
   agreement, (b) agreement restricted to high-confidence items, (c) every
   item where confidence was low — those are the drift candidates.
4. Change any label only with a written justification; keep both the old and
   new label in the key so the drift is auditable rather than silently fixed.

Honest disclosure: I (the assistant) have already seen the benchmark labels in
the course of this analysis, so I cannot contribute a blind second coding
myself. The packet is built so the re-label can be done by the author, or by a
fresh human coder who has not seen the key.

### 5.1 Results (December 2026)

The author completed the 20-item packet blind. Two formatting slips (labels
entered one column over, one lowercase confidence value) were normalized into
`data/blind_packet_filled.csv` without altering any choice. Original labels
were consulted only afterwards.

**Intra-rater agreement on the 10 testable rows: 5/10 (50%). Exact 95% CI:
19–81% — the point estimate is unstable by construction; the flip structure
below is the informative part.**

| Item | Original → Blind | Confidence |
|---|---|---|
| Southport George Cross | PM → LA | **H** |
| 'Ring' actor / Jensen Huang | PM → LA | **H** |
| Nigerian girls | PM → LA | **H** |
| Distant planetary system | LA → PM | L |
| Lake Tahoe bear | SENS → PM | L |

Findings:

1. **The flips are not the uncertain rows.** Agreement was 3/6 on
   high-confidence rows vs 2/4 on low-confidence rows. Three of five flips
   were made *with high confidence* — genuine label revision, not hesitation.
2. **Four of five flips move toward LIKELY ACCURATE**, and all three
   high-confidence flips are the pilot's framing-by-selection items (§2,
   MISSING-CONTEXT cluster) — labels whose original coding depended on
   article context that was not in the packet.
3. **On Southport and the Nigerian girls, the blind label now matches the
   model's verdict in all three archived rounds.** Those persistent
   "misses" were label artifacts, not model failures. The pilot's largest
   miss cluster was measuring the stability of the coder's context-dependent
   memory, not the model's framing detection.
4. **Reconstructed scores.** Against the blind-revised labels, the archived
   rounds read **7/10, 5/10, 6/10** (vs 6/5/6 against the originals). That
   the revised-label score for round 1 lands exactly on the unarchived
   "70%" README figure is coincidence-grade evidence, but it raises a live
   hypothesis: the original runs may have been scored against labels closer
   to today's blind labels than to the archived `benchmark.csv`. This cannot
   be verified retroactively — which is the run-metadata lesson of §4 again.
5. **Ten new benchmark rows.** The 7 fresh headlines + 3 sample survivors are
   now labelled with confidence ratings and entered in
   `data/benchmark_v2_template.csv` (n01–n10): 8 LA, 1 PM, 1 SENS.
   Distribution gaps persist: **zero MISSING CONTEXT and zero UNSUPPORTED
   labels across all 20 items** — those categories remain unmeasured and the
   §7 targets stand. The model has not been run on n01–n10; labels are now
   frozen, so that run is the first clean v2 measurement.
6. **What this pass does not show:** that the coder is unreliable. It shows
   that *headline-only labels are not reproducible ground truth* — whether
   because the originals were coded with article context unavailable in the
   packet, or through drift over time, cannot be distinguished here. Both
   explanations argue for the same fixes: article text attached to every
   context-dependent item (§7), and a second coder or scheduled re-label as
   a permanent reliability check.

## 6. What this would change (if the expansion confirms it)

- **Stop reading the score as one number.** The 50–60% range decomposes into
  a context-availability ceiling (6 of 13 misses), genuine framing
  disagreements (5 of 13), and boundary noise (2 of 13). Only the middle
  bucket is a model-quality signal; the first is a benchmark-design signal.
- **The benchmark's PM items test the wrong thing as built.** If the construct
  is "detects framing-by-selection," the case format must include the article
  text — otherwise those rows measure nothing but the model's prior about
  award stories and feel-good features. §7 makes article text mandatory for
  PM items in the expanded benchmark.
- **Repeat runs are mandatory at this instability level.** Single-run agreement
  on n=10 with 4/10 items flipping is reporting noise.
- **Fix the two infrastructure bugs before any further rounds** (archive run
  metadata; batch input ≠ output file).

None of these are safe to act on until the benchmark reaches 40–60 items
(§7). The blind re-label (§5.1) is done, and it *strengthens* the first
bullet: the labels driving the context-availability cluster were themselves
not reproducible headline-only. Until then this document is a pilot report,
not a set of findings.

## 7. Benchmark expansion plan

Full plan in `docs/benchmark-expansion-plan.md`. Headline targets: **40–60
items**, stratified across all five labels (MISSING CONTEXT and UNSUPPORTED
currently have zero rows), with **article text mandatory for every
POTENTIALLY MISLEADING item** so framing-by-selection becomes detectable in
principle. `data/benchmark_v2_template.csv` is the intake schema; labels are
added only via the blind protocol in §5.

## 8. First clean v2 measurement (December 2026)

The model was run three times (`results/v2r1–v2r3`) against the 10 frozen
blind-labelled rows — the first fully traceable runs in the project (config
archived per run, labels blind-tested in §5.1).

**Agreement: 9/10, 7/10, 8/10 → 80% mean, ±10 points across runs.**

| Headline (short) | Frozen | r1 / r2 / r3 |
|---|---|---|
| Congress passes college sports bill | LA | ✓✓✓ |
| Australia “Hackpocalypse” | LA | ✓✓✓ |
| NASA Roman telescope images | LA | ✓✓✓ |
| Bills outlast Bears in a thriller | LA | ✓✗✓ |
| Russia hits central Ukraine | LA | ✓✗✗ |
| Kansai delegation to China | LA | ✓✓✓ |
| FDA multicancer blood test | LA | ✓✓✓ |
| Warren Buffett diet, explained | PM | ✗✓✗ |
| Doctors HATE him | SENS | ✓✗✓ |
| Schumer passes the baton | LA | ✓✓✓ |

Findings:

1. **Cleaner labels lifted the score.** 60% (old labels) → ~70% (archived
   runs re-scored against blind-revised labels, §5.1) → 80% mean on frozen
   v2 rows. The model didn't change; the measurement did. Note the v2 mix is
   easier (8/10 LA) than the original benchmark — the fair comparison is the
   trajectory, not the absolute number.
2. **The ±10 scatter is reproduced on clean labels.** One flipped headline
   moves a 10-item score by 10 points; 4 of 10 headlines flipped at least
   once across identical runs. Single-run agreement remains unreportable.
3. **A new systematic tendency: emotional content → PM.** The Ukraine
   casualty headline (straight reporting of a strike) was labelled
   POTENTIALLY MISLEADING in two of three runs, and the “thriller” sports
   headline once. This echoes the original finding 2 (dramatic wording read
   as deceptive intent) with the polarity reversed: the 3B model now
   over-applies its sensitivity rather than missing it.
4. **The one stable miss is the coder's weakest label.** The Buffett headline
   (PM at confidence L in §5.1) was called LA in two of three runs. With the
   coder's own confidence low and the model stable on LA, that row is a
   label-audit candidate, not a model-failure candidate.
5. **SENS/PM boundary, third appearance.** “Doctors HATE him” was correct
   SENS twice, PM once — the same seam, now on a fresh item.

## 9. Two-rater annotation study (December 2026)

Two independent raters labelled all 20 frozen-label headlines
(`data/annotation_responses.csv`; raters `rater_1` and `rater_2`, separate
sessions, no discussion). Conditions were assigned per item and shared by
both raters: 10 `plain`, 10 `forcing` (name the framing cue before the label
buttons appear).

| Measure | plain | forcing | overall |
|---|---|---|---|
| n (double-labelled) | 10 | 10 | 20 |
| Raw agreement | 60% | 80% | 70% |
| Cohen's κ | −0.08 | **0.52** | 0.24 |

Per framing category (one-vs-rest, by frozen label): LIKELY ACCURATE n=14,
raw 86%, κ=0.42; SENSATIONALISED n=2, raw 50%, κ=0.00; POTENTIALLY
MISLEADING n=4, raw 75%, κ=0.00.

Findings:

1. **Inter-rater reliability is poor (κ=0.24, raw 70%).** This is the second
   independent measurement of label fragility, after the 50% intra-rater
   result in §5.1. The benchmark's ground truth — not only the model — sets
   a ceiling on every agreement score this project can report.
2. **The SENS/PM seam is a human problem too.** Both intent categories sit
   at κ=0.00 (chance-level agreement), while LIKELY ACCURATE reaches 0.42.
   The taxonomy, not rater carelessness, is the weak component: “attention”
   vs “steering” is not a distinction two careful readers reliably make
   from a headline alone.
3. **Cognitive forcing moved κ from −0.08 to 0.52** (raw 60% → 80%). On
   plain items the two raters agreed *below chance*; naming a framing cue
   first produced moderate agreement. Caveats: n=10 per condition, the CI
   is wide, and the two conditions use different item sets, so an
   item-difficulty confound cannot be excluded. Treated as preliminary —
   benchmark v2 labelling will use a within-item design — but the direction
   is strong and mechanistically plausible.
4. **The mechanism is articulation, not cue agreement.** Both raters named a
   cue on all 10 forcing items, but shared cue *words* on only 4 of 10 —
   and consistency improved anyway. What matters is being forced to
   verbalize a mechanism before judging.
5. **Cues are lexical, never contextual.** Every cue named is a word-choice
   cue (“no end in sight”, “hate”, “team up”, “revolutionary”, “rare”);
   zero omission/selection cues. Consistent with §2: the cues that matter
   for context-dependent labels are not in the headline.
6. **Item level: 6/20 disagreements.** Two of them (the ‘Ring’ actor and
   Nigerian girls headlines) are the raters *agreeing with each other*
   against the frozen labels — reproducing rater_1's blind revision from
   §5.1; those `benchmark.csv` rows are stale and benchmark v2 supersedes
   them. One item (the bear) had both raters wrong in different directions
   — the SENS/PM seam again. rater_1's intra-rater check between the blind
   packet and this session: 19/20 stable (only “Hackpocalypse” moved
   LA→SENS), showing the December labels are stable over short intervals —
   the drift is between the original coding and December, not ongoing.
7. **What the model's 80% (§8) means under this measurement:** it was scored
   against labels two humans agree on at κ=0.24. A model can legitimately
   “miss” an item whose label is a coin flip between careful readers. The
   next honest step is scoring against the raters' consensus rather than
   the frozen labels — deferred to benchmark v2.

### 9.1 Per-rater agreement with the frozen labels

| Rater | Agreement with frozen | Low-confidence usage |
|---|---|---|
| rater_1 (coder of the frozen labels) | 14/20 = 70% | 8/20 rows marked L |
| rater_2 (fresh reader) | 12/20 = 60% | 0/20 rows marked L |

The fresh reader agreed *less* with the frozen labels than their author —
while flagging zero low-confidence rows. A first-time reader found the
labels no less slippery than the person who wrote them, without knowing
which items to doubt. The 60% vs 70% difference is not a rater-quality gap;
it is the κ=0.24 observed from each end. (On forcing rows only: rater_1 7/10,
rater_2 6/10.)
