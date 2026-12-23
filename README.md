# Duped.

**Before you believe it, understand how it's framed.**

## Why I built this

Headlines rarely lie outright. Instead they *frame*: they pick dramatic words
for a true event, show you a scary number while hiding the context that makes
it normal, or make a claim so vague that nobody could ever check it. Most
misleading headlines aren't built from lies — they're built from true facts,
arranged to push you toward a conclusion.

So instead of asking "is this headline true?", Duped. asks a different
question: **"what is this headline trying to do to me?"**

Duped. is a local AI tool that reads a headline and labels what the writing
is *doing* — informing, exaggerating, steering, or making empty claims — then
explains its reasoning in plain language. Everything runs on my laptop: no
accounts, no cloud, nothing you type ever leaves your machine.

## How it works

Paste a headline (optionally with an article URL), and Duped. returns:

- A **primary assessment** on a five-label taxonomy
- A reason, potential concerns, evidence status, and bottom line
- A **neutral rewrite** of sensational or misleading headlines, showing what changed
- The raw model output, for transparency

When an article URL is supplied, the article text is extracted and passed to
the model as context — explicitly flagged as untrusted material, not
corroboration of its own claims.

**Stack:** Python · Streamlit · Ollama (Llama 3.2 3B, local inference) · trafilatura

## The taxonomy

The labels describe the writer's aim, not the reader's reaction:

| Label | The headline's aim |
|---|---|
| LIKELY ACCURATE | Inform |
| POTENTIALLY MISLEADING | Steer belief through word choice |
| SENSATIONALISED | Capture attention — the bait may be positive or negative |
| MISSING CONTEXT | Frame by selection: true facts, skewed impression |
| UNSUPPORTED | Assert without accountability: nothing checkable |

## Does it actually work?

I didn't want to ship "it seems to work," so I measured it.

I hand-labelled a benchmark of real headlines from mainstream and tabloid
publishers, built an evaluation harness (`misinfo_eval.py`) that scores the
model against my labels, and iterated:

| Configuration | Agreement with my labels |
|---|---|
| Baseline prompt | **60%** (6/10, one archived run; a second run reported at 70% was not archived — see audit note below) |
| + explicit rules for label boundaries | 50% (5/10) — a regression |
| + few-shot worked examples | 60% (6/10) — fixed the target case, over-generalised elsewhere |

Three findings I didn't expect:

1. **Adding rules made the model worse.** My intuition was that more
   instruction = more precision. The opposite: the rules pushed the model
   into over-applying fixes it had just learned about.
2. **A 3B model can't fully separate factual accuracy from communicative
   purpose.** Its strongest confusion was SENSATIONALISED → POTENTIALLY
   MISLEADING: it read dramatic wording as deceptive intent, even when the
   underlying event was accurately reported.
3. **The baseline score itself is unstable.** With only 10 benchmark items, a
   single flipped headline moves the score by 10%, and the model's verdicts
   varied between runs. A December 2026 audit of this repo found the archived
   artifacts record **6/10 (60%), 5/10 (50%), 6/10 (60%)** across the three
   saved rounds; an early baseline run reported at 70% does not correspond to
   any file in the repo and I can no longer verify it. The honest reading is
   **50–60% on n=10**, with instability concentrated on the SENSATIONALISED /
   POTENTIALLY MISLEADING boundary — the model's weakest distinction
   throughout the project.

> **Audit note (Dec 2026):** every number in this README is now traceable to a
> file on disk (`results_round1/2/3.csv`). The 70% figure that previously
> appeared here was checked against the repo's artifacts and could not be
> reproduced, so it has been removed. See `docs/evaluation-failure-study.md`
> for the full audit, including what the misses themselves reveal.

I kept the baseline prompt and documented the rest. Negative results are
results.

---

## Evaluation methodology

### The benchmark

`benchmark.csv` contains 10 real news headlines. I selected them by browsing
mainstream and tabloid news sites over one week and saving headlines that
varied in tone — straight reporting, opinion-led framing, and clickbait. No
headlines were written by me.

### Labelling procedure

- **Single coder (me).** Each headline was labelled once, using the written
  definitions below as the guide.
- I labelled the headlines **before running the model on them**, so my labels
  could not be influenced by its output.
- **Known label ambiguity.** Some headlines were genuinely borderline. I kept
  my original labels rather than adjusting them after seeing model output,
  and flag them here as coder uncertainty rather than hiding it.

With one coder there is no inter-rater reliability statistic (e.g. Cohen's
kappa). This is a stated limitation, not an oversight — recruiting a second
coder is the first item of future work.

### Label definitions

The labels are defined by the **intent of the writing**, not by whether the
underlying event happened. These are the working definitions I applied:

**LIKELY ACCURATE — aim: inform.**
The wording fairly represents the event; a reader would not form a
materially different impression from the headline than from a neutral summary.
*Test: could this headline appear in an encyclopaedia summary of the event
without distortion?*
*Example: "A distant planetary system may resemble our own in its early stages."*

**POTENTIALLY MISLEADING — aim: steer belief.**
Word choices push the reader toward a conclusion the facts don't force. The
event may be real; the wording implies more than it supports.
*Test: can a reader walk away believing something the event doesn't establish?*
*Example: "The 'Ring' Child Actor Became a Lawyer Who Questioned Jensen Huang
During 12-Hour Nvidia Congressional Hearing."*

**SENSATIONALISED — aim: capture attention.**
Drama is the point. Wording is selected for emotional impact, and the bait
can be positive as well as negative. A sensationalised headline can be
factually accurate — accuracy is not the test.
*Test: were the words chosen to excite or to inform?*
*Example: "Lake Tahoe bear opens woman's car door as she fails to scare it off."*

**MISSING CONTEXT — aim: frame by selection.**
The stated facts are true, but an omission would change the reader's
takeaway. The distortion lives in what is left out.
*Test: is there one missing fact that, if added, would change the impression?*
*(No benchmark rows carry this label yet — see limitations.)*

**UNSUPPORTED — aim: assert without accountability.**
No checkable claim: vague attributions or assertions so unspecific that no
evidence could confirm or refute them.
*Test: is there anything in this headline that could be checked against reality?*
*(No benchmark rows carry this label yet — see limitations.)*

**The hardest boundary:** SENSATIONALISED vs POTENTIALLY MISLEADING was the
most difficult distinction to apply — and the model's consistent failure
point. My rule: wording aimed at your **attention** is sensationalised;
wording aimed at your **beliefs** is misleading. A headline can be both, in
which case I chose the label matching its dominant effect.

### Scoring

For each headline, the model produces a structured response whose first field
is a verdict. `misinfo_eval.py` compares that verdict to my label using
**exact string match** (match → correct, no match → incorrect).

- **Overall agreement** = correct classifications / total headlines
  (the shipped configuration scored 6/10 = 60% on its reproduction run)
- **Per-label recall** — of the headlines I labelled X, how many did the
  model also label X? (e.g. LIKELY ACCURATE: 5/6 = 83%)
- **Confusion matrix** — which labels get confused for which. This is the
  most informative output: it showed the model's dominant error is reading
  SENSATIONALISED headlines as POTENTIALLY MISLEADING.

Exact-match scoring is strict: a model answer of "sensationalised, and
slightly misleading" scores as fully wrong, even though a human reader might
accept it.

## What it can't do

- **It is not a fact-checker.** The model cannot verify claims from a headline
  alone — by design, it says so explicitly in its output.
- **Single human coder.** The benchmark labels are my judgement alone; no
  inter-rater reliability, and I've flagged two rows where my own labelling
  drifted. A December 2026 blind re-label (`docs/evaluation-failure-study.md`
  §5) measured 50% intra-rater agreement on headline-only re-labelling and
  revised three labels — headline-only labels are not reproducible ground
  truth, which is why benchmark v2 attaches article text.
- **Small benchmark** (10 items), with possible training-data contamination
  and run-to-run output variance.
- **Two categories never measured** — MISSING CONTEXT and UNSUPPORTED have no
  benchmark rows, so their recall is unknown, not zero.
- **English-language headlines only.**

**Future work:** second coder + Cohen's kappa; grow the benchmark (especially
MISSING CONTEXT and UNSUPPORTED examples); measure variance over many runs
instead of two; test whether a larger local model closes the accuracy/intent
gap.

## Try it

```bash
# 1. Install Ollama, then pull the model
ollama pull llama3.2

# 2. Set up
cd ~/Documents/misinfo-checker
python3 -m venv .venv
source .venv/bin/activate
pip install streamlit ollama trafilatura

# 3. Run
streamlit run misinfo_app.py
```

| File | What it is |
|---|---|
| `misinfo_app.py` | **The main tool.** A Streamlit web app: paste a headline (and optionally an article URL), get a framing assessment, plain-language reasoning, and a neutral rewrite. Runs entirely locally. |
| `headlines.py` | The original terminal version — an interactive headline checker in the command line. Kept as the project's starting point. |
| `misinfo_batch.py` | Batch mode: reads headlines from `sample.csv` and writes the model's full assessment for each one to `results.csv`. |
| `misinfo_eval.py` | **The evaluation harness.** Runs the model over `benchmark.csv`, compares its verdicts to my hand labels, and prints a confusion matrix and per-label recall. |
| `benchmark.csv` | 10 real headlines from mainstream and tabloid publishers, each hand-labelled by me using the taxonomy above. |
| `sample.csv` | The batch-mode demo input: two example headlines showing how `misinfo_batch.py` works. |
| `results_round1.csv` | Round 1 output: the baseline prompt, scoring **60–70%** agreement across two runs — the shipped configuration. |
| `results_round2.csv` | Round 2 output: explicit rules for label boundaries, agreement **fell to 50%**. Kept as a documented negative result. |
| `results_round3.csv` | Round 3 output: few-shot worked examples fixed the target case but over-generalised — **60%**. The baseline prompt stayed. |

## Disclaimer

Duped. generates an AI-assisted reading of a headline's framing. It is not an
independent fact-check and does not verify claims against multiple sources.
