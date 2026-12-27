# Duped. follow-up post — ready to publish

> Status: December results + two-rater study results complete.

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

Two raters labelled the same 20 headlines independently — never discussing,
never seeing each other's answers. One was me; the other (rater_2 — thank you)
had never seen the project, the taxonomy debates, or the model's answers.

**Humans agree at κ = 0.24 (raw 70%).** Corrected for chance, that's poor —
the second independent measurement showing the labels, not just the model,
are the weak component of this project.

The per-rater view makes it vivid: I agreed with my own frozen labels on
14/20; the fresh reader, on 12/20 — while flagging *zero* low-confidence
rows. A first-time reader found the labels no less slippery than the person
who invented them, without even knowing which items to doubt.

**By category, the pattern is decisive:** plain factual headlines (LIKELY
ACCURATE) reach κ = 0.42, while the two intent categories — SENSATIONALISED
and POTENTIALLY MISLEADING — sit at **κ = 0.00: chance-level agreement**.
Two careful readers cannot reliably separate "trying to grab your attention"
from "trying to steer your belief" from a headline alone. The model's
weakest boundary is a *human* boundary.

**The cognitive forcing condition worked.** On half the items, raters had to
name the framing cue they noticed *before* the label buttons appeared:

| | plain | forcing |
|---|---|---|
| raw agreement | 60% | 80% |
| Cohen's κ | −0.08 | **0.52** |

Without articulation, raters agreed *below chance*. Naming a mechanism first
— a free, ten-second intervention — produced moderate agreement. (Caveats:
ten items per condition and different item sets per condition, so this is
promising, not proven; benchmark v2 will test it with a within-item design.)

The cue bank tells its own story: every single cue was a *word choice* —
"no end in sight", "hate", "team up", "revolutionary" — and not one was an
omission. Even when forced to articulate the mechanism, readers reach for
the words, not the missing context. That's why context-dependent labels keep
failing for humans and models alike: the evidence isn't in the headline.

And on two headlines, the raters agreed *with each other* against my original
labels — reproducing exactly the revisions from my blind re-test. The ground
truth, it turns out, was the most revised artifact in the project.

## What changes for Duped.

- Benchmark v2 (40–60 items) attaches article text to every
  context-dependent item; a headline-only PM label is unmeasurable as built.
- Every eval run archives its config (`results/<tag>_config.json`) — the
  unarchived 70% figure that started this audit can't happen again.
- The forcing condition becomes part of the labelling protocol, not just a
  study: naming the framing cue first is now step zero for every benchmark
  row, and benchmark v2 gets a second-coder κ per category as a permanent
  reliability check.
- The SENS/PM boundary goes on the taxonomy-revision list: two humans at
  κ = 0.00 means the categories, not the raters, need work.

*Duped. runs entirely locally: Python · Streamlit · Ollama (Llama 3.2 3B).
Nothing you type leaves the machine — including, now, the annotation study.*
