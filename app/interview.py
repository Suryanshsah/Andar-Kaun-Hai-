"""Decides the next question. It asks only for what is still missing."""
from .extract import extract, floor_of_room

QUESTIONS = {
    "name": {"en": "Tell me about one person who may be inside. What is their name, and which room?",
             "hi": "एक व्यक्ति के बारे में बताइए जो अंदर हो सकता है। उनका नाम क्या है, और कौन सा कमरा?"},
    "name_again": {"en": "What is this person's name?", "hi": "इस व्यक्ति का नाम क्या है?"},
    "place": {"en": "Which floor or room do they live in?", "hi": "वे किस मंज़िल या कमरे में रहते हैं?"},
    "state": {"en": "Do you think they were inside when the building fell?",
              "hi": "क्या इमारत गिरते समय वे अंदर थे?"},
    "seen": {"en": "When did you last see them? For example: 10 minutes ago, this morning, yesterday.",
             "hi": "आपने उन्हें आख़िरी बार कब देखा? जैसे: 10 मिनट पहले, आज सुबह, कल।"},
    "first_hand": {"en": "Did you see this yourself, or did someone tell you?",
                   "hi": "क्या आपने यह खुद देखा, या किसी ने बताया?"},
}


def missing(draft):
    """The first useful thing we still do not know."""
    skipped = draft.get("skipped", [])
    if not draft.get("name") and not draft.get("count"):
        if "name" not in skipped:
            return "name"
    if draft.get("floor") is None and not draft.get("room") and "place" not in skipped:
        return "place"
    if not draft.get("state") and "state" not in skipped:
        return "state"
    if not draft.get("seen") and "seen" not in skipped:
        return "seen"
    # "He went out" can stop a search, so always ask how the person knows.
    if draft.get("state") == "out" and draft.get("first_hand") is None and "first_hand" not in skipped:
        return "first_hand"
    return None


def step(draft, expecting=None, text="", skip=False):
    """Adds one answer to the draft, then returns the draft and the next question."""
    draft = dict(draft or {})
    if skip and expecting:
        draft["skipped"] = draft.get("skipped", []) + [expecting]
    elif text.strip():
        first = not draft
        found = extract(text, expecting if expecting != "name" or not first else None)
        if first and "name" not in found and len(text.split()) <= 3:
            found = {**extract(text, "name"), **found}
        for key, value in found.items():
            if key == expecting or draft.get(key) is None:
                draft[key] = value
        if "room" in found:
            draft["floor"] = found.get("floor", floor_of_room(found["room"]))
        elif expecting == "place" and "floor" in found:
            draft["floor"] = found["floor"]
        draft["said"] = " / ".join(x for x in [draft.get("said"), text.strip()] if x)[:600]
    ask = missing(draft)
    question = None
    if ask:
        question = QUESTIONS["name_again" if ask == "name" and draft else ask]
    return draft, ask, question
