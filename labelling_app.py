"""Frozen-label pass: label the 40 fresh headlines blind.

Plain reading only — no conditions, no forcing cues, no agreement tab.
Output goes to data/frozen_labels_new.csv (separate from the study log).
These labels become the frozen key for the 60-item annotation study.

Run:  streamlit run labelling_app.py
"""
import csv
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import streamlit as st

LABELS = ["LIKELY ACCURATE", "POTENTIALLY MISLEADING", "SENSATIONALISED",
          "MISSING CONTEXT", "UNSUPPORTED"]
ITEMS_FILE = Path("data/new_headlines_20261227.csv")
OUTPUT_FILE = Path("data/frozen_labels_new.csv")
ID_OFFSET = 20  # existing annotation items are a01..a20


def load_items():
    with open(ITEMS_FILE, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    # deterministic ids by row order: a21..a60
    for i, r in enumerate(rows, start=ID_OFFSET + 1):
        r["item_id"] = f"a{i:02d}"
    return rows


def load_done():
    if not OUTPUT_FILE.exists():
        return set()
    with open(OUTPUT_FILE, newline="", encoding="utf-8") as f:
        return {r["item_id"] for r in csv.DictReader(f)}


def append_label(row):
    new = not OUTPUT_FILE.exists()
    with open(OUTPUT_FILE, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["item_id", "headline", "publisher", "label",
                        "confidence", "note", "timestamp_utc"])
        w.writerow([row["item_id"], row["headline"], row["publisher"],
                    row["label"], row["confidence"], row["note"],
                    datetime.now(timezone.utc).isoformat()])


st.set_page_config(page_title="Duped. frozen labelling", page_icon="🧊")
st.title("🧊 Frozen labelling — 40 fresh headlines")
st.caption("Headline only. Read it the way you'd read it scrolling your feed, "
           "then label the writer's aim. No article, no cues, no rush.")

items = load_items()
done = load_done()
queue = [it for it in items if it["item_id"] not in done]

c1, c2 = st.columns(2)
c1.metric("Labelled", len(done))
c2.metric("Remaining", len(queue))

if not queue:
    st.success("All items labelled. Send data/frozen_labels_new.csv back to Mistral AI "
               "to merge into the 60-item annotation set.")
    with open(OUTPUT_FILE, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    counts = Counter(r["label"] for r in rows)
    st.markdown("**Your label distribution (informational only):**")
    for lab, n in counts.most_common():
        st.write(f"- {lab}: {n}")
    st.stop()

st.progress((len(items) - len(queue)) / len(items))

it = queue[0]
st.subheader(f"{it['item_id']} — {it['publisher']}")
st.markdown(f"### “{it['headline']}”")

label = st.radio("Primary label — the writer's aim:", LABELS,
                 key=f"lab_{it['item_id']}")
conf = st.select_slider("Confidence", options=["H", "M", "L"],
                        key=f"conf_{it['item_id']}")
note = st.text_input("Note (optional)", key=f"note_{it['item_id']}")

if st.button("Submit", type="primary"):
    append_label({"item_id": it["item_id"], "headline": it["headline"],
                  "publisher": it["publisher"], "label": label,
                  "confidence": conf, "note": note.strip()})
    st.rerun()
