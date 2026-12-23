import argparse
import csv
import hashlib
import json
import ollama
import trafilatura
from datetime import datetime, timezone
from pathlib import Path

MODEL = "llama3.2"
BENCHMARK_FILE = "benchmark.csv"
RESULTS_DIR = Path("results")

LABELS = ["LIKELY ACCURATE", "POTENTIALLY MISLEADING", "SENSATIONALISED",
          "MISSING CONTEXT", "UNSUPPORTED"]

SYSTEM_PROMPT = (
    "You are an AI-powered headline analysis assistant. Your purpose is to help everyday readers "
    "identify potentially misleading, sensationalised, or inaccurate news headlines.\n\n"
    "Analyse headlines critically. Do not assume that neutral language means factual accuracy or "
    "that sensational language means a headline is false.\n\n"
    "Evaluate: 1) claim accuracy, 2) context, 3) framing, 4) evidence.\n\n"
    "Classify as one of: LIKELY ACCURATE, POTENTIALLY MISLEADING, SENSATIONALISED, "
    "MISSING CONTEXT, UNSUPPORTED.\n\n"
    "Rules: do not invent facts or sources; distinguish wording-only assessments from "
    "evidence-backed ones; if only a headline is provided, say accuracy cannot be verified; "
    "acknowledge uncertainty when evidence is insufficient.\n\n"
    "Your response MUST have exactly five lines:\n"
    "VERDICT: <one of the five labels>\n"
    "REASON: <one sentence>\n"
    "POTENTIAL CONCERNS: <one sentence>\n"
    "EVIDENCE STATUS: <one sentence>\n"
    "BOTTOM LINE: <one sentence>\n"
    "Do not repeat the template or add paragraphs."
)

def get_article_text(url):
    try:
        downloaded = trafilatura.fetch_url(url)
        if downloaded is None:
            return None
        return trafilatura.extract(downloaded)
    except Exception:
        return None

def analyse(headline, article=None):
    user_content = f"Headline: {headline}"
    if article:
        user_content += f"\n\nArticle text:\n{article}"
    response = ollama.chat(
        model=MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_content},
        ],
    )
    return response["message"]["content"]

def extract_verdict(text):
    for line in text.strip().splitlines():
        if line.strip().upper().startswith("VERDICT:"):
            return line.strip()[len("VERDICT:"):].strip().upper()
    return "UNKNOWN"

def main():
    ap = argparse.ArgumentParser(description="Evaluate headline labelling against a benchmark dataset")
    ap.add_argument("--dataset", default=BENCHMARK_FILE, help="CSV with columns: headline, true_label, url (optional)")
    ap.add_argument("--tag", default="round", help="Run tag; outputs go to results/<tag>_*.csv/json")
    args = ap.parse_args()

    RESULTS_DIR.mkdir(exist_ok=True)
    RESULTS_FILE = RESULTS_DIR / f"{args.tag}_results.csv"
    CONFIG_FILE = RESULTS_DIR / f"{args.tag}_config.json"

    with open(args.dataset, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    print(f"Loaded {len(rows)} benchmark headlines from {args.dataset}")

    # archive run config so every result is traceable to what produced it
    config = {
        "tag": args.tag,
        "model": MODEL,
        "dataset": args.dataset,
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "temperature": "ollama-default (not set)",
        "seed": None,
        "system_prompt_sha256": hashlib.sha256(SYSTEM_PROMPT.encode()).hexdigest(),
        "n_items": len(rows),
    }
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(config, f, indent=2)
    print(f"Run config archived to {CONFIG_FILE}")

    confusion = {t: {p: 0 for p in LABELS + ["UNKNOWN"]} for t in LABELS}

    with open(RESULTS_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["headline", "true_label", "model_verdict", "correct", "model_reason"])

        for i, row in enumerate(rows, start=1):
            headline = (row.get("headline") or "").strip()
            true_label = (row.get("true_label") or "").strip().upper()
            url = (row.get("url") or "").strip()
            if not headline:
                continue

            print(f"[{i}/{len(rows)}] {headline[:55]}...")

            article = None
            if url:
                article = get_article_text(url)
                article = article[:8000] if article else None

            raw = analyse(headline, article)
            verdict = extract_verdict(raw)

            reason = ""
            for line in raw.strip().splitlines():
                if line.strip().upper().startswith("REASON:"):
                    reason = line.strip()[len("REASON:"):].strip()

            correct = verdict == true_label
            if true_label in confusion and verdict in confusion[true_label]:
                confusion[true_label][verdict] += 1

            writer.writerow([headline, true_label, verdict, correct, reason])
            f.flush()

    # ----- report -----
    total = sum(sum(d.values()) for d in confusion.values())
    correct = sum(confusion[t][t] for t in LABELS)
    print("\n" + "=" * 55)
    print(f"OVERALL AGREEMENT: {correct}/{total} = {correct/total:.0%}" if total else "No data")
    print("=" * 55)

    header = "true \\ model".ljust(24) + "".join(l[:12].rjust(13) for l in LABELS)
    print("\n" + header)
    for t in LABELS:
        line = t[:22].ljust(24)
        for p in LABELS:
            cell = confusion[t][p]
            line += (f"{cell}*").rjust(13) if t == p and cell else str(cell).rjust(13)
        print(line)
    print("\n(* = diagonal = correct classifications)")

    print("\nPer-true-label recall:")
    for t in LABELS:
        n = sum(confusion[t].values())
        if n:
            print(f"  {t:24} {confusion[t][t]}/{n} = {confusion[t][t]/n:.0%}")

    print(f"\nDetailed per-item results saved to {RESULTS_FILE}")
    print(f"Run config: {CONFIG_FILE}")

if __name__ == "__main__":
    main()