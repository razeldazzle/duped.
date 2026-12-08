import ollama
import trafilatura

MODEL = "llama3.2"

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

def get_article_text(url):
    """Fetch a web page and extract the main article text."""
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

def show_analysis(text):
    print("\n" + "=" * 60)
    for line in text.strip().splitlines():
        line = line.strip()
        if line:
            print(line)
    print("=" * 60)

print("Headline Misinformation Analyser (type 'quit' to exit)")
while True:
    headline = input("\nEnter a headline: ").strip()
    if not headline:
        continue
    if headline.lower() in ("quit", "q", "exit"):
        break

    url = input("Article URL (or press Enter to skip): ").strip()
    article = None
    if url:
        print("Fetching article...")
        article = get_article_text(url)
        if article:
            article = article[:8000]  # keep it manageable for the model
            print(f"Got the article ({len(article)} characters).")
        else:
            print("Couldn't fetch that URL — analysing the headline only.")

    print("Analysing...")
    show_analysis(analyse(headline, article))