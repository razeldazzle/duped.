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

The categories overlap in real life — a headline can be simultaneously
sensationalised and missing context. The model picks the most useful primary
label and surfaces secondary concerns in the other fields.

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
  and run-to-run output variance (see finding 3 above).
- **Two categories never measured** — MISSING CONTEXT and UNSUPPORTED have no
  benchmark rows yet, so recall for them is unknown, not zero.
- English-language headlines only.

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
