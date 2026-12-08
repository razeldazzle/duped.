# Duped.

**Before you believe it, understand how it's framed.**

Duped. is a local AI media-literacy tool that analyses how news headlines
communicate information — not just what they claim. It examines wording,
framing, context and evidence, then classifies each headline using an
author-intent-focused taxonomy and explains its reasoning in plain language.

Everything runs on your own machine. No API keys, no cloud calls, no data
leaving your laptop.

## What it does

Paste a headline (and optionally an article URL), and Duped. returns:

- **A primary assessment** using a five-label taxonomy
- **A reason, potential concerns, evidence status and bottom line**, in plain English
- **A neutral rewrite** of sensational or misleading headlines, showing what changed in the framing
- **The raw model output** for transparency

When an article URL is supplied, the tool extracts the readable article text
and gives it to the model as additional context — explicitly flagged as
untrusted source material, not corroboration.

## The taxonomy

The labels describe the *aim of the writing* rather than the reader's reaction:

| Label | Aim |
|---|---|
| LIKELY ACCURATE | Inform |
| POTENTIALLY MISLEADING | Steer belief through lexical choice |
| SENSATIONALISED | Capture attention (the bait may be positive or negative) |
| MISSING CONTEXT | Frame by selection — true facts, skewed impression |
| UNSUPPORTED | Assert without accountability — nothing checkable |

## Tech stack

- **Python 3.12** · **Streamlit** (UI) · **Ollama** running **Llama 3.2 3B** (local inference)
- **trafilatura** (article extraction)
- Structured output parsing with validation and prompt-injection guards

## Running it

```bash
# 1. Install Ollama, then pull the model
ollama pull llama3.2

# 2. Set up the project
cd ~/Documents/misinfo-checker
python3 -m venv .venv
source .venv/bin/activate
pip install streamlit ollama trafilatura

# 3. Run
streamlit run misinfo_app.py