"""Two-rater annotation tool for Duped. headlines.

Measures inter-rater agreement per framing category, with a cognitive-forcing
condition: on assigned items the rater must name the framing cue they noticed
BEFORE the label buttons are revealed.

Run:  streamlit run annotation_app.py
"""
import csv
import hashlib
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

import streamlit as st

LABELS = ["LIKELY ACCURATE", "POTENTIALLY MISLEADING", "SENSATIONALISED",
          "MISSING CONTEXT", "UNSUPPORTED"]
ITEMS_FILE = Path("data/annotation_items.csv")
RESPONSES_FILE = Path("data/annotation_responses.csv")
FROZEN_FILES = ["data/benchmark_v2_template.csv", "benchmark.csv",
                "data/frozen_labels_rater1.csv"]  # rater_1 = frozen key (60-item set)


def load_items():
    with open(ITEMS_FILE, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def load_frozen():
    frozen = {}
    for path in FROZEN_FILES:
        if not Path(path).exists():
            continue
        with open(path, newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                h = (r.get("headline") or "").strip()
                lab = (r.get("true_label") or r.get("label") or "").strip().upper()
                if h and lab:
                    frozen[h] = lab
    return frozen


def load_responses():
    if not RESPONSES_FILE.exists():
        return []
    with open(RESPONSES_FILE, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def append_response(row):
    new = not RESPONSES_FILE.exists()
    with open(RESPONSES_FILE, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["rater", "item_id", "headline", "condition", "cue",
                        "label", "confidence", "timestamp_utc"])
        w.writerow([row["rater"], row["item_id"], row["headline"], row["condition"],
                    row["cue"], row["label"], row["confidence"],
                    datetime.now(timezone.utc).isoformat()])


def assign_conditions(item_ids):
    """Balanced, deterministic per-ITEM condition assignment shared by both
    raters: hash-shuffle the ids, first half 'plain', second half 'forcing'.
    Every double-labelled headline therefore sits in one condition group."""
    ranked = sorted(item_ids, key=lambda i: hashlib.md5(f"item::{i}".encode()).hexdigest())
    half = len(ranked) // 2
    return {i: ("plain" if n < half else "forcing") for n, i in enumerate(ranked)}


def cohens_kappa(pairs):
    """pairs: list of (label_a, label_b). Returns kappa or None."""
    if len(pairs) < 2:
        return None
    n = len(pairs)
    po = sum(a == b for a, b in pairs) / n
    ca, cb = Counter(a for a, _ in pairs), Counter(b for _, b in pairs)
    pe = sum((ca[k] / n) * (cb[k] / n) for k in set(ca) | set(cb))
    if po == 1:
        return 1.0 if pe < 1 else None
    if pe == 1:
        return None
    return (po - pe) / (1 - pe)


def agreement_stats(responses, frozen):
    """Overall + per-category (one-vs-rest, by frozen label) between-rater stats."""
    by_item = defaultdict(dict)
    for r in responses:
        by_item[r["headline"]][r["rater"]] = r["label"]
    raters = sorted({r["rater"] for r in responses})
    out = {}
    if len(raters) == 2:
        a, b = raters
        pairs = [(by_item[h][a], by_item[h][b])
                 for h in by_item if len(by_item[h]) == 2]
        out["overall_n"] = len(pairs)
        out["overall_kappa"] = cohens_kappa(pairs)
        out["overall_raw"] = (sum(x == y for x, y in pairs) / len(pairs)) if pairs else None
        per = {}
        for h, labels in by_item.items():
            if len(labels) != 2:
                continue
            truth = frozen.get(h)
            if truth:
                per.setdefault(truth, []).append(
                    (labels[a] == truth, labels[b] == truth))
        out["per_category"] = {
            cat: {
                "n": len(p),
                "raw_agreement": sum(x == y for x, y in p) / len(p),
                "kappa": cohens_kappa([("yes" if x else "no", "yes" if y else "no") for x, y in p]),
            }
            for cat, p in per.items()
        }
        out["condition"] = {}
        for cond in ("plain", "forcing"):
            cond_pairs = []
            for h in by_item:
                if len(by_item[h]) != 2:
                    continue
                conds = {r["condition"] for r in responses if r["headline"] == h}
                if conds == {cond}:
                    cond_pairs.append((by_item[h][a], by_item[h][b]))
            out["condition"][cond] = {
                "n": len(cond_pairs),
                "raw_agreement": (sum(x == y for x, y in cond_pairs) / len(cond_pairs)) if cond_pairs else None,
                "kappa": cohens_kappa(cond_pairs),
            }
    return out


# ---------------- UI ----------------
st.set_page_config(page_title="Duped. Annotation Study", page_icon="📰")
st.title("📰 Duped. — two-rater annotation study")
st.caption("Label what each headline is *trying to do*. Work alone, no discussing items with the other rater.")

frozen = load_frozen()
responses = load_responses()

with st.sidebar:
    rater = st.text_input("Your name/initials (rater ID)", value="")
    st.divider()
    done = sum(1 for r in responses if rater and r["rater"] == rater)
    st.metric("Items you've labelled", done)
    st.metric("Total responses collected", len(responses))

tab_lab, tab_stats = st.tabs(["Label", "Live agreement"])

with tab_lab:
    if not rater:
        st.info("Enter your rater ID in the sidebar to begin.")
    else:
        items = load_items()
        conditions = assign_conditions([it["item_id"] for it in items])
        already = {r["item_id"] for r in responses if r["rater"] == rater}
        queue = [it for it in items if it["item_id"] not in already]
        if not queue:
            st.success("All items labelled. Thank you — check the Live agreement tab.")
        else:
            it = queue[0]
            cond = conditions[it["item_id"]]
            st.progress((len(items) - len(queue)) / len(items))
            st.subheader(f"{it['item_id']} — {it['publisher']}")
            st.markdown(f"### “{it['headline']}”")
            st.caption(f"Condition: **{cond}**")

            cue = ""
            if cond == "forcing":
                st.warning("🧠 **Before labelling:** name the framing cue you noticed — "
                           "the one word choice, omission, or dramatic element that shapes "
                           "how you read this headline. One short phrase.")
                cue = st.text_input("Framing cue", key=f"cue_{it['item_id']}")
                if not cue.strip():
                    st.stop()

            label = st.radio("Primary label — the writer's aim:", LABELS, key=f"lab_{it['item_id']}")
            conf = st.select_slider("Confidence", options=["H", "M", "L"], key=f"conf_{it['item_id']}")
            if st.button("Submit", type="primary"):
                append_response({"rater": rater, "item_id": it["item_id"],
                                 "headline": it["headline"], "condition": cond,
                                 "cue": cue.strip(), "label": label, "confidence": conf})
                st.rerun()

with tab_stats:
    st.subheader("Inter-rater agreement (live)")
    if len(responses) < 4:
        st.info("Needs both raters to have labelled items. Keep going.")
    else:
        stats = agreement_stats(responses, frozen)
        if stats.get("overall_kappa") is None:
            st.info("Waiting for items labelled by both raters.")
        else:
            c1, c2, c3 = st.columns(3)
            c1.metric("Items double-labelled", stats["overall_n"])
            c2.metric("Raw agreement", f"{stats['overall_raw']:.0%}")
            c3.metric("Cohen's κ", f"{stats['overall_kappa']:.2f}")
            st.divider()
            st.markdown("**Per framing category** (items whose frozen label is in this category)")
            rows = [(cat, d["n"],
                     f"{d['raw_agreement']:.0%}" if d["raw_agreement"] is not None else "–",
                     f"{d['kappa']:.2f}" if d["kappa"] is not None else "–")
                    for cat, d in stats["per_category"].items()]
            st.table({"category": [r[0] for r in rows], "n": [r[1] for r in rows],
                      "raw agreement": [r[2] for r in rows], "κ": [r[3] for r in rows]})
            st.markdown("**By condition**")
            for cond, d in stats["condition"].items():
                if d["n"]:
                    ra = f"{d['raw_agreement']:.0%}" if d["raw_agreement"] is not None else "–"
                    kp = f"{d['kappa']:.2f}" if d["kappa"] is not None else "–"
                    st.write(f"- **{cond}**: n={d['n']}, raw {ra}, κ {kp}")
                else:
                    st.write(f"- **{cond}**: no double-labelled items yet")
            st.markdown("---")
            st.caption("Cue bank (forcing condition):")
            cues = [f"**{r['item_id']}** ({r['rater']}): {r['cue']}"
                    for r in responses if r["cue"]]
            st.write(cues if cues else "none yet")
