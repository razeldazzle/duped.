import argparse
import csv
import ollama
import trafilatura

MODEL = "llama3.2"
DEFAULT_INPUT = "sample.csv"
DEFAULT_OUTPUT = "batch_output.csv"  # must differ from --input (the old self-clobber bug, see docs/evaluation-failure-study.md §4)

SYSTEM_PROMPT = (
    "You are an AI-powered headline analysis assistant. Your purpose is to help everyday readers "
    "identify potentially misleading, sensationalised, or inaccurate news headlines.\n\n"
    "Analyse headlines critically. Do not assume that neutral language means factual accuracy or "
    "that sensational language means a headline is false.\n\n"
    "Evaluate the following dimensions:\n\n"
    "1. Claim accuracy: Does the headline accurately represent the underlying event or statement?\n"
    "2. Context: Does it omit important qualifications or information that could change the reader's interpretation?\n"
    "3. Framing: Does it use emotionally charged language, exaggeration, or misleading implications?\n"
    "4. Evidence: Are the headline's claims supported by the provided article or independently verifiable sources?\n\n"
    "Classify the headline as one of:\n"
    "- LIKELY ACCURATE\n- POTENTIALLY MISLEADING\n- SENSATIONALISED\n- MISSING CONTEXT\n- UNSUPPORTED\n\n"
    "Important rules:\n"
    "- Do not invent facts, sources, quotations, or supporting evidence.\n"
    "- Distinguish between an assessment based on wording alone and one supported by evidence.\n"
    "- If only a headline is provided, explicitly state that factual accuracy cannot be independently verified.\n"
    "- Do not treat the absence of sensational language as proof of accuracy.\n"
    "- Explain the specific reasons behind your assessment.\n"
    "- Acknowledge uncertainty when evidence is insufficient.\n\n"
    "Your response MUST have exactly five lines, in this order, each starting with the label:\n\n"
    "VERDICT: <one of the five labels, nothing else on this line>\n"
    "REASON: <one sentence>\n"
    "POTENTIAL CONCERNS: <one sentence>\n"
    "EVIDENCE STATUS: <one sentence>\n"
    "BOTTOM LINE: <one sentence>\n\n"
    "Do not repeat the template. Do not add paragraphs before or after the five lines.\n\n"
    "Keep explanations concise, neutral, and accessible to everyday readers."
)

FIELDS = ["VERDICT", "REASON", "POTENTIAL CONCERNS", "EVIDENCE STATUS", "BOTTOM LINE"]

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

def parse_analysis(text):
    result = {f: "" for f in FIELDS}
    for line in text.strip().splitlines():
        line = line.strip()
        for field in FIELDS:
            if line.upper().startswith(field.upper() + ":"):
                result[field] = line[len(field) + 1:].strip()
                break
    result["RAW_OUTPUT"] = text.strip()
    return result

def main():
    ap = argparse.ArgumentParser(description="Batch-classify headlines with the local model")
    ap.add_argument("--input", default=DEFAULT_INPUT, help="input CSV (needs a headline column)")
    ap.add_argument("--output", default=DEFAULT_OUTPUT, help="output CSV (must differ from input)")
    ap.add_argument("--article", action="store_true",
                    help="fetch article text via URL column (default: headline-only, matching the human annotation protocol)")
    args = ap.parse_args()

    if args.input == args.output:
        raise SystemExit("ERROR: --input and --output must differ (self-clobber bug, see docs §4)")

    with open(args.input, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    print(f"Loaded {len(rows)} headlines from {args.input}")
    print(f"Mode: {'headline + article text' if args.article else 'headline-only (human protocol)'}")

    with open(args.output, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(
            ["headline", "url", "verdict", "reason",
             "potential_concerns", "evidence_status", "bottom_line", "raw_output"]
        )

        for i, row in enumerate(rows, start=1):
            headline = (row.get("headline") or "").strip()
            url = (row.get("url") or "").strip() if args.article else ""
            if not headline:
                continue

            print(f"[{i}/{len(rows)}] {headline[:60]}...")

            article = None
            if url:
                article = get_article_text(url)
                article = article[:8000] if article else None

            analysis = parse_analysis(analyse(headline, article))
            writer.writerow([
                headline, url,
                analysis["VERDICT"], analysis["REASON"],
                analysis["POTENTIAL CONCERNS"], analysis["EVIDENCE STATUS"],
                analysis["BOTTOM LINE"], analysis["RAW_OUTPUT"],
            ])
            f.flush()

    print(f"\nDone! Results saved to {args.output}")

if __name__ == "__main__":
    main()