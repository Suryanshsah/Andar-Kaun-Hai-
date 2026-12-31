"""Made-up answers for the demo. No real person or real collapse is used."""

FIRST = [
    ("Neighbour", {"name": "Rahul", "room": "204", "floor": 2, "lives": True, "seen": "today", "said": "Rahul 204 mein rehta hai"}),
    ("Roommate", {"name": "Rahul", "relation": "roommate", "room": "204", "floor": 2, "state": "in", "seen": "today", "said": "My roommate Rahul was asleep in 204"}),
    ("Shopkeeper", {"name": "Rahul", "state": "out", "seen": "today", "said": "Rahul went out this morning"}),
    ("Family", {"name": "Priya", "relation": "sister", "room": "301", "floor": 3, "state": "in", "seen": "now", "first_hand": True, "said": "She was on a call with me from 301"}),
    ("Neighbour", {"name": "Neha", "room": "301", "floor": 3, "state": "in", "seen": "today", "said": "Neha bhi 301 mein thi"}),
    ("Survivor", {"name": "Imran", "room": "403", "floor": 4, "state": "in", "seen": "now", "first_hand": True, "said": "Imran 403 mein so raha tha"}),
    ("Neighbour", {"name": "Meena", "room": "102", "floor": 1, "state": "in", "seen": "today", "said": "Meena aunty 102 mein thi"}),
]
SECOND = [
    ("Neighbour", {"name": "राहुल", "room": "204", "floor": 2, "state": "in", "seen": "today", "said": "राहुल 204 में सो रहा था"}),
    ("Family", {"name": "Arjun", "relation": "son", "room": "304", "floor": 3, "state": "in", "seen": "now", "said": "Arjun 304 mein tha, abhi baat hui thi"}),
]


def load(store):
    a = store.add_report("Sample hostel (demo)", 28.63410, 77.44750, 5)
    b = store.add_report("Hostel near the gate (demo)", 28.63435, 77.44770, 5)
    for code, items in ((a, FIRST), (b, SECOND)):
        for i, (who, facts) in enumerate(items):
            store.add_answer(code, f"sample-{who}", who, facts, f"{code}-{i}")
    return a
