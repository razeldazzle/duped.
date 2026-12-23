# Annotation study protocol — two raters, two conditions

**Tool:** `annotation_app.py` (Streamlit). Run with `streamlit run annotation_app.py`,
share your screen or run locally side-by-side for each rater. Responses append to
`data/annotation_responses.csv`.

## Design

- **Raters:** 2 humans working **independently** — no discussing items, no seeing
  each other's labels, no seeing the frozen benchmark labels. Rater 1 = you;
  Rater 2 = someone who has not read the README, the study, or this repo's labels.
- **Items:** the 20 frozen-label headlines (`data/annotation_items.csv`).
- **Conditions, assigned per item (both raters see the same condition for the
  same headline, balanced 10/10, deterministic):**
  - `plain` — label directly.
  - `forcing` — before the label buttons appear, the rater must type the framing
    cue they noticed (one phrase). The cue is stored with the response.

## Why this design answers two questions at once

1. **Inter-rater agreement per framing category.** Cohen's κ overall, plus
   one-vs-rest κ per category, shown live in the app. The pilot (§5.1 of the
   failure study) measured *intra*-rater agreement at 50%; this is the missing
   *inter*-rater number, broken down by where it breaks.
2. **Does naming the cue first change labelling?** The `forcing` condition
   operationalizes a cognitive forcing function: articulate the mechanism before
   the judgement. Compare per-condition raw agreement and κ between conditions,
   and read the cue bank for what raters actually name on the SENS/PM boundary.

## Procedure (per rater, ~20 minutes)

1. Enter rater ID (initials are fine).
2. Label all 20 items in the order presented (fixed per rater).
3. Forcing items: one phrase in the cue box — do not skip, do not agonize.
4. Confidence H/M/L on every item; L is allowed and useful.
5. Do not look at `benchmark.csv`, the key, or the other rater's screen.

## Reading the results (when both raters finish)

- Overall κ ≥ 0.6 = labels are reproducible ground truth for benchmark v2.
  κ < 0.4 = the pilot's instability is a *coder* property, not only a model one —
  and single-coder agreement scores must be reported with that caveat.
- Per-category κ: the prediction from the pilot is that the SENSATIONALISED /
  POTENTIALLY MISLEADING rows have the lowest κ.
- Forcing vs plain: if κ and agreement-with-frozen-label rise under `forcing`,
  the cue-naming step is a cheap fix worth folding into benchmark v2 labelling.
- The cue bank is qualitative data: which cues raters name on items where they
  disagree with each other is the interesting list.

## Timeline

- Rater sessions: by ~Jan 5
- Analysis + commit `data/annotation_responses.csv`: by ~Jan 7
- Follow-up post published with results: by ~Jan 10 (`docs/follow-up-post-draft.md`
  is the starting draft)
