"""Fact finder: turns one spoken or typed answer into fixed fields.

This demo uses simple word rules, so it works without internet or an AI key.
Later, only the extract() function needs to be replaced by an LLM call.
Works with English, Hinglish and Hindi script.
"""
import re

HINDI_DIGITS = str.maketrans("०१२३४५६७८९", "0123456789")

FLOOR_WORDS = {
    0: ["ground", "ग्राउंड"],
    1: ["first", "1st", "pehli", "pehla", "pahli", "पहली", "पहला"],
    2: ["second", "2nd", "dusri", "doosri", "dusra", "दूसरी", "दूसरा"],
    3: ["third", "3rd", "teesri", "tisri", "teesra", "तीसरी", "तीसरा"],
    4: ["fourth", "4th", "chauthi", "chothi", "chautha", "चौथी", "चौथा"],
    5: ["fifth", "5th", "paanchvi", "panchvi", "पांचवी", "पाँचवीं", "पांचवीं"],
    6: ["sixth", "6th", "chhathi", "छठी"],
    7: ["seventh", "7th", "saatvi", "सातवीं"],
}
FLOOR_NOUN = r"(?:floor|manzil|manjil|mala|मंज़िल|मंजिल|माला|फ्लोर)"
ROOM_NOUN = r"(?:room|flat|kamra|kamre|कमरा|कमरे|रूम|फ्लैट|फ़्लैट)"

RELATIONS = {
    "roommate": ["roommate", "रूममेट"],
    "brother": ["brother", "bhai", "भाई"],
    "sister": ["sister", "behen", "behan", "बहन"],
    "mother": ["mother", "maa", "mummy", "माँ", "मां", "मम्मी"],
    "father": ["father", "papa", "pitaji", "पापा", "पिताजी"],
    "son": ["son", "beta", "बेटा"],
    "daughter": ["daughter", "beti", "बेटी"],
    "friend": ["friend", "dost", "दोस्त"],
    "neighbour": ["neighbour", "neighbor", "padosi", "पड़ोसी"],
}

# "Not come out" must be checked before "come out".
STILL_IN = [
    r"\b(?:not|never|didn'?t|hasn'?t|haven'?t|has not|did not)\b[^.]{0,25}\b(?:out|outside|leave|left)\b",
    r"bahar\s+(?:nahi|nahin)", r"(?:nahi|nahin)\s+nikl", r"बाहर\s+नहीं", r"नहीं\s+(?:निकल|आय)",
]
IS_OUT = [
    r"\bwent\s+(?:out|to|home|for)\b", r"\b(?:has|had|he|she|they)?\s*left\b(?!\s*(?:side|corner|hand|wing))",
    r"\b(?:came|come|got|gone|walked|ran|is|was)\s+out(?:side)?\b", r"\bnot\s+(?:inside|in\s+the\s+building|at\s+home)\b",
    r"\bbahar\b", r"\bnikal\s+(?:gay|ga|chuk)", r"\bchal[ai]\s+ga", r"\bandar\s+nah", r"बाहर", r"निकल", r"चल[ाी]\s+ग", r"अंदर\s+नहीं",
]
IS_IN = [
    r"\binside\b", r"\basleep\b", r"\bsleeping\b", r"\btrapped\b", r"\bstuck\b", r"\bandar\b", r"\bso\s+rah", r"\bph?as",
    r"अंदर", r"सो\s+रह", r"फंस", r"फँस",
]
LIVES = [r"\b(?:lives?|stays?|resident)\b", r"\breht[aie]\b", r"\braht[aie]\b", r"रहत[ािीे]"]

SEEN_NOW = [r"\bjust now\b", r"\babhi\b", r"अभी", r"\bminutes?\b", r"\bmins?\b", r"मिनट", r"\b(?:when|before) (?:it|the building) (?:fell|collapsed)\b",
            r"\ban? hour\b", r"\b1\s*(?:hour|ghant[ae])\b", r"\bek\s+ghant", r"एक\s+घंट"]
SEEN_OLD = [r"\byesterday\b", r"\bkal\b", r"\blast (?:night|week|month)\b", r"\bdays? ago\b", r"\bweeks?\b", r"कल", r"\bparso\b", r"परसों"]
SEEN_TODAY = [r"\btoday\b", r"\bmorning\b", r"\bafternoon\b", r"\bnoon\b", r"\bhours?\b", r"\bsubah\b", r"\bdopahar\b", r"\baaj\b", r"\bghant", r"सुबह", r"दोपहर", r"आज", r"घंट"]

YES = r"^\s*(?:yes|yeah|yep|ha+n?|ji|haan ji|हाँ|हां|जी)\b|^\s*(?:हाँ|हां|जी)"
NO = r"^\s*(?:no|nope|nahi|nahin|na)\b|^\s*नहीं"
SELF = r"\b(?:i saw|myself|maine dekha|khud)\b|मैंने\s+देखा|खुद"
HEARD = r"\b(?:heard|told me|someone said|kisi ne|suna)\b|किसी\s+ने|सुना"

STOP = set("""two three four five a an the is was were are be been am i me my mine we our he she they his her their him them it its this that there here
in on at to of from for with by near and or but not no yes ok okay please sir madam ji lives live lived stays stay staying resident room flat floor
number no. who what when where someone somebody person people man woman boy girl name named called last saw seen see think know dont don't
inside outside out asleep sleeping trapped stuck went left came come gone got has had have did didn't today yesterday morning night evening afternoon
now just ago minutes minute hour hours still maybe also very old young uncle aunty aunt building hostel
mein me main mai hai hain tha thi the ka ki ke ko se ne par pe aur ya wo woh vo ye yeh uska uski unka mera meri mere hamara ek do teen char
andar bahar kamra kamre manzil manjil rehta rehti rehte rahta rahti rahte so raha rahi rahe gaya gayi gaye nikal chala chali subah shaam raat dopahar aaj kal
abhi pehle baad naam log ladka ladki aadmi aurat bhaiya didi haan nahi nahin dekha maine usko use kisi khud
है हैं था थी थे में मे का की के को से ने पर और या वो वह ये यह उसका उसकी मेरा मेरी मेरे हमारा एक दो तीन अंदर बाहर कमरा कमरे मंजिल मंज़िल रहता रहती रहते
सो रहा रही रहे गया गई गयी गए निकल चला चली सुबह शाम रात दोपहर आज कल अभी पहले नाम लोग लड़का लड़की आदमी औरत हाँ हां नहीं जी देखा मैंने उसको किसी खुद नंबर रूम फ्लैट फ्लोर
""".split())
STOP |= {w for words in RELATIONS.values() for w in words}
STOP |= {w for words in FLOOR_WORDS.values() for w in words}

COUNT_WORDS = {"two": 2, "do": 2, "three": 3, "teen": 3, "four": 4, "char": 4, "five": 5, "paanch": 5, "दो": 2, "तीन": 3, "चार": 4, "पांच": 5, "पाँच": 5}


def _any(patterns, text):
    return any(re.search(p, text) for p in patterns)


def find_floor(text):
    if m := re.search(rf"{FLOOR_NOUN}\s*(?:number|no\.?)?\s*(\d{{1,2}})\b", text):
        return int(m.group(1))
    if m := re.search(rf"\b(\d{{1,2}})(?:st|nd|rd|th)?\s*{FLOOR_NOUN}", text):
        return int(m.group(1))
    for number, words in FLOOR_WORDS.items():
        if any(re.search(rf"(?<!\w){re.escape(w)}\s+{FLOOR_NOUN}", text) for w in words):
            return number
    return None


def find_room(text):
    if m := re.search(rf"{ROOM_NOUN}\s*(?:number|no\.?|नंबर)?\s*(\d{{1,4}})\b", text):
        return m.group(1)
    if m := re.search(r"(?<!\d)(\d{3,4})(?!\d)", text):
        return m.group(1)
    return None


def floor_of_room(room):
    """204 is on floor 2 and 1203 is on floor 12. Shorter numbers do not tell us."""
    return int(room) // 100 if room and room.isdigit() and len(room) >= 3 else None


def find_name(text, expecting_name):
    """Returns a name, or None. The person always checks it on screen before saving."""
    m = re.search(r"(?:name\s+is|named|called|naam|नाम)\s+([^\W\d_][\w'ऀ-ॿ]*(?:\s+[A-Z][\w']*)?)", text)
    if m and m.group(1).lower() not in STOP:
        return m.group(1).strip()
    words = re.findall(r"[A-Za-z][A-Za-z']*|[ऀ-ॿ]+", text)
    found = []
    for w in words:
        is_hindi = bool(re.match(r"[ऀ-ॿ]", w))
        good = w.lower() not in STOP and (expecting_name or is_hindi or w[0].isupper()) and len(w) > 1
        if good:
            found.append(w)
            if len(found) == 2:
                break
        elif found:
            break
    # Hindi script has no capital letters, so in a long sentence trust only the first word.
    if found and not expecting_name and re.match(r"[ऀ-ॿ]", found[0]):
        return found[0] if words and words[0] == found[0] else None
    return " ".join(found) or None


def extract(text, expecting=None):
    """Returns only the fields that were found in this answer."""
    text = (text or "").translate(HINDI_DIGITS).strip()
    low = text.lower()
    out = {}

    if room := find_room(low):
        out["room"] = room
    floor = find_floor(low)
    if floor is None:
        floor = floor_of_room(out.get("room"))
    if floor is not None:
        out["floor"] = floor
    if expecting == "place" and not out and (m := re.search(r"\b(\d{1,2})\b", low)):
        out["floor"] = int(m.group(1))

    for relation, words in RELATIONS.items():
        if any(re.search(rf"(?<!\w){re.escape(w)}(?!\w)", low) for w in words):
            out["relation"] = relation
            break

    if m := re.search(r"(\d{1,2}|two|do|three|teen|four|char|five|paanch|दो|तीन|चार|पांच|पाँच)\s+(?:people|persons|log|लोग)", low):
        out["count"] = COUNT_WORDS.get(m.group(1)) or int(m.group(1))

    if expecting in (None, "name"):
        if name := find_name(text, expecting == "name"):
            out["name"] = name

    if _any(STILL_IN, low):
        out["state"] = "in"
    elif _any(IS_OUT, low):
        out["state"] = "out"
    elif _any(IS_IN, low):
        out["state"] = "in"
    elif _any(LIVES, low):
        out["lives"] = True
    if expecting == "state" and "state" not in out:
        if re.search(NO, low):
            out["state"] = "out"
        elif re.search(YES, low):
            out["state"] = "in"

    if _any(SEEN_OLD, low):
        out["seen"] = "old"
    elif _any(SEEN_NOW, low):
        out["seen"] = "now"
    elif _any(SEEN_TODAY, low):
        out["seen"] = "today"

    if re.search(HEARD, low):
        out["first_hand"] = False
    elif re.search(SELF, low):
        out["first_hand"] = True
    elif expecting == "first_hand":
        if re.search(NO, low):
            out["first_hand"] = False
        elif re.search(YES, low):
            out["first_hand"] = True
    return out
