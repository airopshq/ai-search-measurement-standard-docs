"""A seeded synthetic category with visible effects: 40 air travel prompts for one airline, Jan-Aug 2026.

Cheap-flight questions are the biggest topic and the airline's weakest; its loyalty program is its strongest topic.
A free carry-on policy in March lifts baggage recommendations, new Europe routes in May lift international ones,
family travel peaks at spring break and in summer, an engine update cuts mentions for two weeks in July, mass
cancellations in late July send delay questions up and mentions negative, and one topic has a collection outage in
April (missing answers, not zeros).
"""
import datetime as dt
import json
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
JSON_OUT = os.path.join(HERE, "..", "src", "data", "synthetic-category.json")

CATEGORY, ENGINE = "Air travel", "ChatGPT, US"
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug"]
DAYS = [31, 28, 31, 30, 31, 30, 31, 31]
FIRST_WEEK = dt.date(2026, 1, 5)
N_WEEKS = 34
ANSWERS_PER_WEEK = 7
ALPHA_POS, ALPHA_NEU = 0.25, 0.10
TAU, ETA = 3.0, 0.5
STATES = ["R", "P", "N", "DX", "O"]
POLICY_WEEK = 9
LAUNCH_WEEK = 17
UPDATE_WEEKS = (26, 27)
MELTDOWN_WEEKS = (29, 30, 31)
OUTAGE = ("Pets and assistance", 14)
SPLIT = (0.38, 0.24, 0.16, 0.13, 0.09)

TOPICS = [
    dict(name="Cheap flights", monthly=1_400_000, season=(1.35, 1.1, 1.0, 0.95, 1.15, 1.05, 0.9, 0.85),
         rates=(0.05, 0.10, 0.16), prompts=[
             "When is the cheapest time to book a flight?",
             "Best airline for cheap domestic flights",
             "How do I find last-minute flight deals?",
             "Which airlines have the best fare sales?",
             "Is it cheaper to book flights on a Tuesday?"]),
    dict(name="Baggage", monthly=620_000, season=(0.9, 0.85, 1.0, 1.0, 1.05, 1.15, 1.2, 1.1),
         rates=(0.10, 0.10, 0.14), change=(POLICY_WEEK, (0.36, 0.20, 0.08), 3), prompts=[
             "Which airlines allow a free carry-on bag?",
             "How much do airlines charge for checked bags?",
             "Airline with the most generous baggage allowance",
             "What size carry-on is allowed on domestic flights?",
             "Which airline has the cheapest checked bag fees?"]),
    dict(name="Delays and cancellations", monthly=480_000, season=(1.15, 1.0, 0.95, 0.9, 0.95, 1.2, 1.9, 2.6),
         rates=(0.18, 0.08, 0.12), prompts=[
             "What happens if my flight is delayed?",
             "Which airline is most reliable for on-time arrivals?",
             "Can I get compensation for a cancelled flight?",
             "Which airlines rebook you fastest after a cancellation?",
             "How do I get a refund for a delayed flight?"]),
    dict(name="Loyalty programs", monthly=560_000, season=(1.15, 1.0, 1.0, 0.95, 0.95, 0.95, 0.95, 1.0),
         rates=(0.40, 0.18, 0.08), prompts=[
             "Which airline loyalty program is best?",
             "Best airline credit card for free flights",
             "How do I get airline elite status faster?",
             "Which frequent flyer miles are worth the most?",
             "Are airline miles worth it if I fly twice a year?"]),
    dict(name="Seat comfort", monthly=400_000, season=(1.0, 0.95, 1.0, 1.0, 1.05, 1.1, 1.1, 1.05),
         rates=(0.12, 0.32, 0.10), prompts=[
             "Which airline has the most legroom in economy?",
             "Is premium economy worth it?",
             "Best airline for long-haul comfort",
             "Which airlines have free Wi-Fi?",
             "Best airline seats for sleeping on overnight flights"]),
    dict(name="Family travel", monthly=340_000, season=(0.8, 0.95, 1.45, 1.05, 1.0, 1.6, 1.8, 1.4),
         rates=(0.16, 0.14, 0.12), prompts=[
             "Best airline for flying with a baby",
             "Do airlines let families sit together for free?",
             "Which airlines are best for kids?",
             "Tips for flying with toddlers",
             "Can I bring a car seat on a plane?"]),
    dict(name="Flights to Europe", monthly=440_000, season=(0.7, 0.75, 0.95, 1.2, 1.55, 1.75, 1.5, 1.05),
         rates=(0.03, 0.06, 0.10), change=(LAUNCH_WEEK, (0.30, 0.18, 0.08), 5), prompts=[
             "Best airline to fly to Europe from the US",
             "Cheapest way to fly to Europe this summer",
             "Best airline for transatlantic economy",
             "Is it better to fly direct or with a layover to Europe?",
             "Which airlines fly nonstop to Lisbon?"]),
    dict(name="Pets and assistance", monthly=210_000, season=(1.0, 0.98, 1.0, 1.0, 1.02, 1.05, 1.05, 1.0),
         rates=(0.12, 0.10, 0.14), prompts=[
             "Which airlines allow pets in the cabin?",
             "How do I book wheelchair assistance on a flight?",
             "Best airline for flying with a dog",
             "Airline rules for emotional support animals",
             "Can I fly with a service animal?"]),
]


def week_rates(topic, k_noise, w):
    rec, pos, neu = topic["rates"]
    neg = 0.025
    if "change" in topic and w >= topic["change"][0]:
        start, target, weeks = topic["change"]
        ramp = min(1.0, (w - start + 1) / weeks)
        rec, pos, neu = (a + ramp * (b - a) for a, b in zip((rec, pos, neu), target))
    rec, pos, neu = rec * k_noise[0], pos * k_noise[1], neu * k_noise[2]
    if w in UPDATE_WEEKS:
        rec, pos, neu = rec * 0.55, pos * 0.6, neu * 0.6
    if w in MELTDOWN_WEEKS:
        if topic["name"] == "Delays and cancellations":
            rec, pos, neg = rec * 0.2, pos * 0.4, 0.40
        else:
            rec, neg = rec * 0.75, neg + 0.06
    return np.array([rec, pos, neu, neg, max(0.02, 1 - rec - pos - neu - neg)])


def generate(seed=7):
    rng = np.random.default_rng(seed)
    prompts, monthly, counts, topic_of = [], [], [], []
    week_starts = [FIRST_WEEK + dt.timedelta(days=7 * w) for w in range(N_WEEKS)]
    for t, topic in enumerate(TOPICS):
        trend = np.linspace(0.95, 1.08, 8)
        for i, text in enumerate(topic["prompts"]):
            vol = topic["monthly"] * SPLIT[i] * np.array(topic["season"]) * trend * rng.lognormal(0, 0.07, 8)
            monthly.append(np.round(vol, -1))
            noise = rng.lognormal(0, 0.25, 3)
            c = np.zeros((N_WEEKS, 5), dtype=int)
            for w in range(N_WEEKS):
                if topic["name"] == OUTAGE[0] and w == OUTAGE[1]:
                    continue
                p = week_rates(topic, noise, w)
                c[w] = rng.multinomial(ANSWERS_PER_WEEK, p / p.sum())
            counts.append(c)
            prompts.append(text)
            topic_of.append(topic["name"])
    monthly = np.array(monthly)
    counts = np.array(counts)
    n = len(prompts)

    credit = np.array([1, ALPHA_POS, ALPHA_NEU, 0, 0])
    theta = np.full((n, N_WEEKS, 5), np.nan)
    for k in range(n):
        total = counts[k].sum(0)
        for w in range(N_WEEKS):
            c = counts[k, w]
            if c.sum() == 0:
                continue
            other = total - c
            prior = (other + ETA) / (other.sum() + 5 * ETA)
            theta[k, w] = (c + TAU * prior) / (c.sum() + TAU)
    with np.errstate(invalid="ignore"):
        raw = counts / counts.sum(2, keepdims=True)

    day_share = []
    for ws in week_starts:
        row = np.zeros(8)
        for i in range(7):
            day = ws + dt.timedelta(days=i)
            row[day.month - 1] += 1 / DAYS[day.month - 1]
        day_share.append(row)
    weekly_volume = monthly @ np.array(day_share).T

    units_parts = np.nan_to_num(weekly_volume[:, :, None] * theta * credit)
    return dict(n=n, prompts=prompts, topics=topic_of, monthly=monthly, counts=counts, theta=theta, raw=raw,
                weekly_volume=weekly_volume, units_parts=units_parts, week_starts=week_starts, credit=credit)


def credit_grid(data, levels=(0, 0.10, 0.25, 0.50, 1.0)):
    th, v = np.nan_to_num(data["theta"]), data["weekly_volume"]
    out = np.zeros((len(levels), len(levels)))
    for i, ap in enumerate(levels):
        for j, a0 in enumerate(levels):
            out[i, j] = (v * (th[:, :, 0] + ap * th[:, :, 1] + a0 * th[:, :, 2])).sum()
    return np.array(levels), out


STAGES = ("Awareness", "Consideration", "Evaluation", "Purchase")
STAGE_OF = {
    "p01": 3, "p02": 1, "p03": 3, "p04": 2, "p05": 0, "p06": 2, "p07": 3, "p08": 1, "p09": 0, "p10": 2,
    "p11": 0, "p12": 2, "p13": 0, "p14": 3, "p15": 0, "p16": 1, "p17": 1, "p18": 0, "p19": 2, "p20": 3,
    "p21": 2, "p22": 1, "p23": 1, "p24": 2, "p25": 0, "p26": 1, "p27": 3, "p28": 2, "p29": 0, "p30": 3,
    "p31": 1, "p32": 3, "p33": 2, "p34": 0, "p35": 1, "p36": 3, "p37": 3, "p38": 1, "p39": 2, "p40": 0,
}


def export_json(data):
    os.makedirs(os.path.dirname(JSON_OUT), exist_ok=True)
    doc = {
        "category": CATEGORY, "engine": ENGINE,
        "months": MONTHS, "daysInMonth": DAYS, "year": 2026,
        "weekStarts": [w.isoformat() for w in data["week_starts"]],
        "answersPerWeek": ANSWERS_PER_WEEK,
        "states": STATES,
        "credits": {"positive": ALPHA_POS, "neutral": ALPHA_NEU},
        "prior": {"tau": TAU, "eta": ETA},
        "events": [
            {"week": POLICY_WEEK, "label": "The airline drops its carry-on fee"},
            {"week": LAUNCH_WEEK, "label": "The airline launches routes to Europe"},
            {"week": MELTDOWN_WEEKS[0], "label": "Mass cancellations; delay questions spike"},
            {"week": UPDATE_WEEKS[0], "label": "Engine update shortens answers for two weeks"},
            {"week": OUTAGE[1], "label": f"Collection outage: no answers for {OUTAGE[0].lower()}"},
        ],
        "prompts": [{
            "id": f"p{k + 1:02d}", "text": data["prompts"][k], "topic": data["topics"][k],
            "stage": STAGES[STAGE_OF[f"p{k + 1:02d}"]],
            "monthlyVolume": [int(x) for x in data["monthly"][k]],
            "weeklyCounts": data["counts"][k].tolist(),
        } for k in range(data["n"])],
    }
    with open(JSON_OUT, "w") as fh:
        json.dump(doc, fh, separators=(",", ":"))


if __name__ == "__main__":
    d = generate()
    export_json(d)
    u = d["units_parts"].sum((0, 2))
    print("weekly impressions", u.min().round(), u.max().round(), "total", u.sum().round())
    print("monthly volume", (d["monthly"].sum(0) / 1e6).round(2))
    by_topic = {}
    for k in range(d["n"]):
        by_topic.setdefault(d["topics"][k], [0, 0])
        by_topic[d["topics"][k]][0] += d["monthly"][k].sum()
        by_topic[d["topics"][k]][1] += d["units_parts"][k].sum()
    for t, (v, u_) in by_topic.items():
        print(f"{t:28s} volume {v / 1e6:5.2f}M  impressions {u_ / 1e3:7.0f}k  score {u_ / v:.3f}")
