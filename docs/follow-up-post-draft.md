# Duped. follow-up post — DRAFT (publish by ~Jan 10)

> Status: skeleton with the December results filled in; the annotation-study
> numbers get added when both raters finish (see `annotation-study-protocol.md`).

## What I measured when I stopped trusting my own benchmark

Last month I built Duped., a local AI tool that labels what a headline is
trying to do — and I reported 50–60% agreement with my hand labels. The
interesting number wasn't the score; it was what was inside the misses. So I
audited the disagreement itself.

Three findings from the audit ([full study](docs/evaluation-failure-study.md)):

1. **Half the "model failures" were label artifacts.** Coded by cause, the
   largest miss cluster (6 of 13) was labels that depend on article context
   the model never saw — framing-by-selection items. From a headline alone,
   the model's answers were correct statements about the text it was given.
2. **My labels didn't survive a blind re-test.** I re-labelled 20 headlines
   blind, weeks later, without the key: 5/10 agreement with my original
   labels. All three high-confidence flips were those same
   context-dependent items — and on two of them my blind label now *matches
   the model's verdict in all three archived runs*.
3. **The score was never one number.** Scored against the revised labels,
   the archived runs read 70/50/60 instead of 60/50/60. A single headline
   flip moves a 10-item benchmark by 10 points, and 4 of 10 items flip
   verdicts between identical model runs.

Then I ran the model three times against ten freshly-labelled rows with
archived configs — the first fully traceable runs of the project:
**9/10, 7/10, 8/10 (80% mean)**. The model I was ready to blame went from 60%
to 80% when the measurement was fixed. The scatter survived (±10 points —
the honest number is "80% ± 10"), and the audit exposed a new systematic
quirk: the model now reads emotional-but-straight reporting (a war casualty
count) as *potentially misleading* — over-applying the sensitivity it used
to lack.

## The follow-up experiment (in progress)

If the labels are the weak component, measure the labellers. I built a
two-rater annotation tool ([`annotation_app.py`](../annotation_app.py)) that:

- has two humans label the same 20 headlines independently, with live
  Cohen's κ per framing category (not just an overall number);
- runs a **cognitive forcing condition**: on half the items the rater must
  *name the framing cue they noticed* before the label buttons appear.

The question: does articulating the mechanism first make labelling more
consistent — and does it help most exactly on the SENSATIONALISED /
POTENTIALLY MISLEADING boundary, which is both my least reproducible seam and
the model's weakest distinction?

## Results

*Added after both raters finish (target: Jan 7). Overall κ, per-category κ,
forcing vs plain comparison, and the cue bank.*

## What changes for Duped.

- Benchmark v2 (40–60 items) attaches article text to every
  context-dependent item; a headline-only PM label is unmeasurable as built.
- Every eval run archives its config (`results/<tag>_config.json`) — the
  unarchived 70% figure that started this audit can't happen again.
- If the forcing condition works, it becomes part of the labelling protocol,
  not just a study.

*Duped. runs entirely locally: Python · Streamlit · Ollama (Llama 3.2 3B).
Nothing you type leaves the machine — including, now, the annotation study.*
