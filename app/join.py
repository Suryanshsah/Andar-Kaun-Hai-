"""Joining engine: turns many answers into one list of people.

Three rules:
1. The same person described twice is counted once.
2. It is not a vote. If answers clash, the person is marked, even at 5 against 1.
3. When we are not sure two answers are the same person, we do not hide it.
   We keep both and show a range such as "likely 5, could be up to 7".

The weights below are our own first guess. They are not measured yet.
"""
import math
import re
from difflib import SequenceMatcher

VOWELS = {"ा": "a", "ि": "i", "ी": "i", "ु": "u", "ू": "u", "े": "e", "ै": "ai", "ो": "o", "ौ": "au", "ृ": "ri", "ं": "n", "ँ": "n", "ः": "", "़": ""}
LETTERS = dict(zip("अआइईउऊएऐओऔकखगघचछजझटठडढणतथदधनपफबभमयरलवशषसह",
                   "a a i i u u e ai o au k kh g gh ch chh j jh t th d dh n t th d dh n p f b bh m y r l v sh sh s h".split()))
LETTERS.update({"ड़": "d", "ढ़": "dh", "ज़": "z", "फ़": "f"})


def to_latin(word):
    """राहुल becomes rahul, so Hindi and English answers can be matched."""
    out = []
    for i, ch in enumerate(word):
        nxt = word[i + 1] if i + 1 < len(word) else ""
        if ch in VOWELS:
            out.append(VOWELS[ch])
        elif ch in LETTERS:
            out.append(LETTERS[ch])
            is_consonant = ch not in "अआइईउऊएऐओऔ"
            if is_consonant and nxt and nxt not in VOWELS and nxt != "्":
                out.append("a")
        elif ch != "्":
            out.append(ch)
    return "".join(out)


def sound(name):
    """A rough sound key, so Raahul, Rahul and राहुल look the same."""
    s = to_latin(name.lower())
    for a, b in [("ee", "i"), ("oo", "u"), ("ph", "f"), ("w", "v"), ("z", "j"), ("y", "i")]:
        s = s.replace(a, b)
    s = re.sub(r"[^a-z ]", "", s)
    return re.sub(r"(.)\1+", r"\1", s).strip()


def same_name(a, b):
    x, y = sound(a).split(), sound(b).split()
    if not x or not y:
        return False
    close = lambda p, q: p[0] == q[0] and SequenceMatcher(None, p, q).ratio() >= 0.85
    if not close(x[0], y[0]):
        return False
    return len(x) == 1 or len(y) == 1 or close(x[-1], y[-1])


def places_fit(a, b):
    """True unless the two places clearly disagree."""
    if a.get("room") and b.get("room"):
        return a["room"] == b["room"]
    if a.get("floor") is not None and b.get("floor") is not None:
        return a["floor"] == b["floor"]
    return True


def weight(ans):
    """How much one answer moves us. Plus means inside, minus means outside."""
    if ans.get("state") == "in":
        w = {"now": 2.0, "today": 1.4}.get(ans.get("seen"), 0.8)
    elif ans.get("state") == "out":
        w = -{"now": 2.0, "today": 1.4}.get(ans.get("seen"), 0.8)
    else:
        w = 0.4 if ans.get("lives") else 0.0
    return w * 0.5 if ans.get("first_hand") is False else w


def pick(answers, key):
    """The most common value of a field."""
    values = [a[key] for a in answers if a.get(key) is not None]
    return max(values, key=values.count) if values else None


def group(answers):
    groups = []
    for ans in sorted(answers, key=lambda a: (not a.get("name"), a.get("id", 0))):
        home = None
        if ans.get("name"):
            home = next((g for g in groups if any(o.get("name") and same_name(ans["name"], o["name"]) for o in g)
                         and all(places_fit(ans, o) for o in g)), None)
        if home is None:
            groups.append([ans])
        else:
            home.append(ans)
    return groups


def follow_up(name, answers):
    """The next useful question for a person whose answers clash."""
    who = name or "this person"
    outs = [a for a in answers if a.get("state") == "out"]
    teller = outs[0].get("who") or "the person who said so"
    if any(a.get("first_hand") is None for a in outs):
        return f"Ask {teller}: did you see {who} leave with your own eyes?"
    if any(a.get("first_hand") is False for a in outs):
        return f"Ask {teller}: who told you that {who} left? Can we speak to them?"
    return f"Try to call {who}. Ask {teller} at what time {who} left."


def build_people(answers, found_ids=()):
    people = []
    for g in group(answers):
        score = sum(weight(a) for a in g)
        chance = 1 / (1 + math.exp(-score))
        says_in = any(a.get("state") == "in" for a in g)
        says_out = any(a.get("state") == "out" for a in g)
        if any(a["id"] in found_ids for a in g):
            status = "found"
        elif says_in and says_out:
            status = "check"
        elif says_out:
            status = "said_out"
        else:
            status = "inside"
        level = "high" if chance >= 0.85 else "medium" if chance >= 0.65 else "low"
        name = pick(g, "name")
        people.append({
            "id": min(a["id"] for a in g), "name": name, "relation": pick(g, "relation"),
            "room": pick(g, "room"), "floor": pick(g, "floor"),
            "count": 1 if name else (pick(g, "count") or 1),
            "status": status, "level": level, "chance": round(chance, 3), "answers": g, "maybe_same_as": None,
            "ask": follow_up(name, g) if status == "check" else None,
        })
    # Say so when two entries could be one person, instead of quietly joining them.
    for p in people:
        for q in people:
            if q["id"] == p["id"] or q["maybe_same_as"] == p["id"] or p["maybe_same_as"]:
                continue
            twin = p["name"] and q["name"] and same_name(p["name"], q["name"]) and q["id"] < p["id"]
            unnamed = not p["name"] and p["room"] and p["room"] == q["room"] and (q["name"] or q["id"] < p["id"])
            if twin or unnamed:
                p["maybe_same_as"] = q["id"]
    return people


def building_map(answers, found_ids=(), floors=4, rooms=4):
    people = build_people(answers, found_ids)
    open_people = [p for p in people if p["status"] != "found"]

    likely = 0
    for p in open_people:
        if p["status"] != "inside":
            continue
        if not p["maybe_same_as"]:
            likely += p["count"]
        elif not p["name"] and p["count"] > 1:
            # "4 people in 301" plus one named person in 301 is still 4 people.
            named = sum(1 for q in open_people if q["name"] and q["room"] == p["room"] and q["status"] == "inside")
            likely += max(0, p["count"] - named)
    up_to = sum(p["count"] for p in open_people)

    places = {}
    for p in open_people:
        if p["floor"] is None and not p["room"]:
            continue
        spot = places.setdefault((p["floor"], p["room"]), {"floor": p["floor"], "room": p["room"], "people": 0, "check": 0, "score": 0.0})
        if p["status"] == "inside" and (not p["maybe_same_as"] or p["count"] > 1):
            spot["people"] = max(spot["people"], p["count"]) if p["count"] > 1 else spot["people"] + 1
        elif p["status"] != "inside":
            spot["check"] += 1
        spot["score"] += p["chance"] * p["count"]
    order = sorted(places.values(), key=lambda s: -s["score"])

    top = max([floors - 1] + [p["floor"] for p in people if p["floor"] is not None])
    last = [int(p["room"]) % 100 for p in people if p["room"] and len(p["room"]) >= 3]
    return {
        "people": people, "places": order, "likely": likely, "up_to": max(up_to, likely),
        "found": sum(p["count"] for p in people if p["status"] == "found"),
        "check": sum(1 for p in people if p["status"] == "check"),
        "no_place": sum(1 for p in open_people if p["floor"] is None and not p["room"]),
        "floors": top + 1, "rooms": max([rooms] + [n for n in last if n <= 30]), "answers": len(answers),
    }
