"""Saves reports and answers in one small SQLite file."""
import json
import math
import secrets
import sqlite3
import time

LETTERS = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"  # no 0/O or 1/I, easier to read aloud
NEAR_METRES = 150
NEAR_SECONDS = 24 * 3600


def distance(lat1, lng1, lat2, lng2):
    """Metres between two points. Accurate enough for a few streets."""
    x = math.radians(lng2 - lng1) * math.cos(math.radians((lat1 + lat2) / 2))
    return 6371000 * math.hypot(x, math.radians(lat2 - lat1))


class Store:
    def __init__(self, path="data.db"):
        self.db = sqlite3.connect(path, check_same_thread=False)
        self.db.row_factory = sqlite3.Row
        self.db.executescript("""
            CREATE TABLE IF NOT EXISTS reports (code TEXT PRIMARY KEY, label TEXT, lat REAL, lng REAL,
                floors INTEGER, created REAL, joined_into TEXT);
            CREATE TABLE IF NOT EXISTS answers (id INTEGER PRIMARY KEY, code TEXT, reporter TEXT, who TEXT,
                facts TEXT, created REAL, local_id TEXT UNIQUE);
            CREATE TABLE IF NOT EXISTS found (answer_id INTEGER PRIMARY KEY);
        """)

    def add_report(self, label, lat=None, lng=None, floors=4):
        code = "".join(secrets.choice(LETTERS) for _ in range(5))
        self.db.execute("INSERT INTO reports VALUES (?,?,?,?,?,?,NULL)", (code, label, lat, lng, floors, time.time()))
        self.db.commit()
        return code

    def report(self, code):
        """Follows joins, so an old link still opens the right map."""
        for _ in range(20):
            row = self.db.execute("SELECT * FROM reports WHERE code=?", (code.upper(),)).fetchone()
            if row is None or row["joined_into"] is None:
                return dict(row) if row else None
            code = row["joined_into"]
        return None

    def open_reports(self):
        rows = self.db.execute("SELECT * FROM reports WHERE joined_into IS NULL ORDER BY created DESC")
        return [dict(r) for r in rows]

    def near(self, lat, lng):
        out = []
        for r in self.open_reports():
            if r["lat"] is None or time.time() - r["created"] > NEAR_SECONDS:
                continue
            metres = distance(lat, lng, r["lat"], r["lng"])
            if metres <= NEAR_METRES:
                out.append({**r, "metres": round(metres)})
        return sorted(out, key=lambda r: r["metres"])

    def possible_duplicates(self):
        """Pairs that are close in place and time. A rescuer decides, not the software."""
        reports = [r for r in self.open_reports() if r["lat"] is not None]
        pairs = []
        for i, a in enumerate(reports):
            for b in reports[i + 1:]:
                metres = distance(a["lat"], a["lng"], b["lat"], b["lng"])
                if metres <= NEAR_METRES and abs(a["created"] - b["created"]) <= NEAR_SECONDS:
                    older, newer = sorted((a, b), key=lambda r: r["created"])
                    pairs.append({"from": newer["code"], "from_label": newer["label"],
                                  "into": older["code"], "into_label": older["label"], "metres": round(metres)})
        return pairs

    def join(self, source, target):
        a, b = self.report(source), self.report(target)
        if not a or not b or a["code"] == b["code"]:
            return False
        self.db.execute("UPDATE reports SET joined_into=? WHERE code=?", (b["code"], a["code"]))
        self.db.commit()
        return True

    def undo_join(self, code):
        self.db.execute("UPDATE reports SET joined_into=NULL WHERE code=?", (code.upper(),))
        self.db.commit()

    def family(self, code):
        """This report plus every report joined into it."""
        codes, queue = [], [code]
        while queue:
            c = queue.pop()
            if c not in codes:
                codes.append(c)
                queue += [r["code"] for r in self.db.execute("SELECT code FROM reports WHERE joined_into=?", (c,))]
        return codes

    def add_answer(self, code, reporter, who, facts, local_id):
        """local_id stops an answer from being saved twice when a phone retries."""
        self.db.execute("INSERT OR IGNORE INTO answers (code, reporter, who, facts, created, local_id) VALUES (?,?,?,?,?,?)",
                        (code, reporter, who, json.dumps(facts, ensure_ascii=False), time.time(), local_id))
        self.db.commit()

    def answers(self, code):
        codes = self.family(code)
        marks = ",".join("?" * len(codes))
        rows = self.db.execute(f"SELECT * FROM answers WHERE code IN ({marks}) ORDER BY id", codes)
        return [{**json.loads(r["facts"]), "id": r["id"], "reporter": r["reporter"], "who": r["who"], "created": r["created"]} for r in rows]

    def found_ids(self):
        return {r["answer_id"] for r in self.db.execute("SELECT answer_id FROM found")}

    def set_found(self, answer_ids, found=True):
        sql = "INSERT OR IGNORE INTO found VALUES (?)" if found else "DELETE FROM found WHERE answer_id=?"
        self.db.executemany(sql, [(i,) for i in answer_ids])
        self.db.commit()
