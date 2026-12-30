"""Standalone labelling app for rater_2 — Duped. 60-item annotation study.

Blind: contains headlines only, NO answer key, NO other rater's data.
Conditions are assigned with the same deterministic rule as the study app,
so your labels land in the same plain/forcing groups.

Setup (once):   pip install streamlit
Run:            streamlit run annotation_app_rater2.py
Your responses save to rater2_responses.csv in this folder.
When done, send that file back to the study organizer.
"""
import csv
import hashlib
from datetime import datetime, timezone
from pathlib import Path

import streamlit as st

ITEMS = [
    ("a01", "A distant planetary system may resemble our own in its early stages", "Phys.org"),
    ("a02", "Australia’s Summer of Cyber-Attacks: Why There May Be No End in Sight for the “Hackpocalypse”", "The Guardian"),
    ("a03", "Bills Outlast Bears in a Thriller Behind Four TD Passes from Josh Allen", "The Athletic"),
    ("a04", "Congress Gives Final Approval to Landmark College Sports Bill", "The New York Times"),
    ("a05", "Doctors HATE him: local man discovers miracle cure they don't want you to know", ""),
    ("a06", "How 23/5 stock trading is going as Nasdaq and NYSE Arca launch overnight hours", "MarketWatch"),
    ("a07", "Instinct and DoorDash team up for agent-led deliveries", "TechCrunch"),
    ("a08", "Kansai Business Leader Delegation to Visit China from Dec. 20", "The Asahi Shimbun"),
    ("a09", "Lake Tahoe bear opens woman's car door as she fails to scare it off", "New York Post"),
    ("a10", "Lionel Messi says he will weigh his future one year at a time while seeking joy", "The Straits Times"),
    ("a11", "NASA Reveals Stunning First Images from Its Revolutionary Roman Space Telescope", "ScienceDaily"),
    ("a12", "New Forecast Warns of More Severe Storms After Rare December Tornado Outbreak", "Men's Journal"),
    ("a13", "One Killed and Seven Injured After Russia Hits Central Ukraine with Ballistic Missiles and Jet-Powered Drones", "Euronews"),
    ("a14", "Schumer says it's time to 'pass the baton' in speech addressing his 2028 retirement", ""),
    ("a15", "Southport attack survivor receives George Cross for helping others", "Daily Express"),
    ("a16", "The 'Ring' Child Actor Became a Lawyer Who Questioned Jensen Huang During 12-Hour Nvidia Congressional Hearing", "Variety"),
    ("a17", "The FDA Has Approved the First Multicancer Detection Blood Test", "Science News"),
    ("a18", "The Nigerian girls filming their way back to school", "Al Jazeera"),
    ("a19", "These 7 Interiors Trends Will Be Big in 2027", "Vogue"),
    ("a20", "Warren Buffett's Coca-Cola and McDonald's diet, explained by a dietitian", ""),
    ("a21", "Israel hits 'military target' near Beirut in worst breach of June ceasefire", "The Guardian"),
    ("a22", "If AI is so good, why is no one using it?", "The Guardian"),
    ("a23", "Tom Brown's special recipe: the porridge saving lives in Nigeria", "The Guardian"),
    ("a24", "Zelensky warns of more Russian attacks after strikes on Kyiv leave large swaths without water, power", "CNN"),
    ("a25", "If you fear AI will kill arts degrees, you'll hate what's happening in China", "CNN"),
    ("a26", "Norovirus is here for the holidays. Here's how to avoid it — and what to do if you get sick", "CNN"),
    ("a27", "Too much screen time for kids can lead to grave dangers. How parents can guide a healthy habit", "CNN"),
    ("a28", "New York banned AI-powered toys. Why parents should follow its lead", "CNN"),
    ("a29", "NY Dem state Sen Cordell Cleare sued for unpaid rent since 2018 on $583 rent-stabilized Harlem unit: report", "Fox News"),
    ("a30", "Incoming Dem socialist slammed for appearing to criticize police after Jacky Liang's death", "Fox News"),
    ("a31", "New heart disease guidelines change how doctors calculate risk — and how you can lower it", "CNN"),
    ("a32", "Working the night shift changes your heart structure", "Borneo Bulletin"),
    ("a33", "9 Chinese arrested over alleged Tokyo store points fraud", "NHK"),
    ("a34", "Is Your Hair Actually Thinning—or Are You Just Losing More of It?", "Vogue"),
    ("a35", "Poison for Christmas", "The Cut"),
    ("a36", "The Liberation Star Carrie Coon Can See the Appeal of a Cult", "Vogue"),
    ("a37", "King Charles drives right past Andrew Mountbatten-Windsor's home on Boxing Day... but swerves face-to-face meeting as police investigation into his brother gathers pace", "Daily Mail"),
    ("a38", "Korean food is having a global moment - but is struggling at home", "BBC"),
    ("a39", "Man dies following shooting in Republic of Ireland", "BBC"),
    ("a40", "Boko Haram kills 56 Chad soldiers near Niger border, army says", "BBC"),
    ("a41", "Canada's bet to make Niagara Falls the Las Vegas of the north faces long odds", "BBC"),
    ("a42", "Poland and Finland report new Russian military airspace violations", "Al Jazeera"),
    ("a43", "Ousted PM Sheikh Hasina vows to return to Bangladesh amid deadly protest", "Al Jazeera"),
    ("a44", "A 15-year-old cheerleader vanished while walking home in 1970. Now a 75-year-old man has been arrested in her murder", "CNN"),
    ("a45", "Bucks fire GM Jon Horst, days after NBA penalized the team for salary cap circumvention scheme", "CNN"),
    ("a46", "Referee made 'lot of mistakes in a row' - Liverpool angry at Hull goal", "BBC"),
    ("a47", "Heavy snow hits coastal regions of the Sea of Japan", "NHK"),
    ("a48", "Around 80 people stuck on Toronto Islands following ferry incident heading back to mainland: police", "CTV"),
    ("a49", "Rogers warns customers of cyberattack. What could hackers do with your account number?", "CTV"),
    ("a50", "Is Boxing Day still a big deal for shoppers?", "CTV"),
    ("a51", "Woman who went missing near Fort Qu'Appelle found dead: RCMP", "CTV"),
    ("a52", "'Into the unknown': Cologne closure to end 100 years of Ford making cars in Germany", "The Guardian"),
    ("a53", "Alison Hammond, 51, poses in make-up free snap with her boyfriend David, 29, and Aidan son, 21, as they all sport matching Christmas pyjamas", "Daily Mail"),
    ("a54", "'Life in a Democratic city' Masked shoplifter in plastic poncho ransacks same NYC Starbucks 3 days in a row — with no repercussions", "NY Post"),
    ("a55", "DSA accused of 'elevating' antisemitic, pro-terror rhetoric after Hasan Piker hosts election stream", "Fox News"),
    ("a56", "Sophie Cunningham asks a fair question: Why are no men among the reported WNBA commissioner candidates?", "Fox News"),
    ("a57", "Truffle oil, extra cheese and bottled water top the list of restaurant ripoffs, Reddit users say", "Fox News"),
    ("a58", "Beirut suspends all flights as protests block roads again after Christmas pause", "BBC"),
    ("a59", "Squeezable, stretchable… and hard to get hold of - the year of the squishy", "BBC"),
    ("a60", "Japan's yakuza are dying out. What replaces them could be far scarier", "CNN"),
]

LABELS = ["LIKELY ACCURATE", "POTENTIALLY MISLEADING", "SENSATIONALISED",
          "MISSING CONTEXT", "UNSUPPORTED"]
OUT_FILE = Path("rater2_responses.csv")
MY_ID = "rater_2"


def assign_conditions(item_ids):
    """Same deterministic per-item rule as the study app (must stay identical)."""
    ranked = sorted(item_ids, key=lambda i: hashlib.md5(f"item::{i}".encode()).hexdigest())
    half = len(ranked) // 2
    return {i: ("plain" if n < half else "forcing") for n, i in enumerate(ranked)}


def load_done():
    if not OUT_FILE.exists():
        return set()
    with open(OUT_FILE, newline="", encoding="utf-8") as f:
        return {r["item_id"] for r in csv.DictReader(f)}


def append_response(row):
    new = not OUT_FILE.exists()
    with open(OUT_FILE, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["rater", "item_id", "headline", "condition", "cue",
                        "label", "confidence", "timestamp_utc"])
        w.writerow([row["rater"], row["item_id"], row["headline"], row["condition"],
                    row["cue"], row["label"], row["confidence"],
                    datetime.now(timezone.utc).isoformat()])


st.set_page_config(page_title="Duped. annotation — rater_2", page_icon="🔬")
st.title("🔬 Duped. annotation study")
st.caption("Label each headline by the writer's aim. Work alone, no lookup, "
           "no discussing until the session is over.")

conditions = assign_conditions([i[0] for i in ITEMS])
done = load_done()
queue = [it for it in ITEMS if it[0] not in done]

c1, c2 = st.columns(2)
c1.metric("Labelled", len(done))
c2.metric("Remaining", len(queue))

if not queue:
    st.success("All 60 items labelled. Send rater2_responses.csv back — thank you!")
    st.stop()

st.progress((len(ITEMS) - len(queue)) / len(ITEMS))

item_id, headline, publisher = queue[0]
cond = conditions[item_id]
st.subheader(f"{item_id} — {publisher}")
st.markdown(f"### \u201c{headline}\u201d")
st.caption(f"Condition: **{cond}**")

cue = ""
if cond == "forcing":
    st.warning("\U0001f9e0 **Before labelling:** name the framing cue you noticed — "
               "the one word choice, omission, or dramatic element that shapes "
               "how you read this headline. One short phrase.")
    cue = st.text_input("Framing cue", key=f"cue_{item_id}")
    if not cue.strip():
        st.stop()

label = st.radio("Primary label — the writer's aim:", LABELS, key=f"lab_{item_id}")
conf = st.select_slider("Confidence", options=["H", "M", "L"], key=f"conf_{item_id}")

if st.button("Submit", type="primary"):
    append_response({"rater": MY_ID, "item_id": item_id, "headline": headline,
                     "condition": cond, "cue": cue.strip(), "label": label,
                     "confidence": conf})
    st.rerun()
