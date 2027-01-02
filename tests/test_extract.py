import unittest
from app.extract import extract
from app.interview import step


class ExtractTest(unittest.TestCase):
    def check(self, text, expecting=None, **want):
        got = extract(text, expecting)
        for key, value in want.items():
            self.assertEqual(got.get(key), value, f"{text!r}: {key} in {got}")

    def test_hinglish(self):
        self.check("Rahul 204 mein rehta hai", name="Rahul", room="204", floor=2, lives=True, state=None)
        self.check("Priya dusri manzil par so rahi thi", name="Priya", floor=2, state="in")
        self.check("Amit bahar nahi nikla", name="Amit", state="in")
        self.check("Amit subah bahar gaya tha", name="Amit", state="out", seen="today")

    def test_hindi_script(self):
        self.check("राहुल २०४ में सो रहा था", name="राहुल", room="204", floor=2, state="in")
        self.check("वो सुबह चला गया", name=None, state="out", seen="today")

    def test_english(self):
        self.check("My roommate was asleep in 204", name=None, relation="roommate", room="204", state="in")
        self.check("Rahul went out this morning", name="Rahul", state="out", seen="today")
        self.check("Neha Sharma lives on the third floor", name="Neha Sharma", floor=3, lives=True)
        self.check("She has not come out", state="in", name=None)
        self.check("He is on the left side of the ground floor", state=None, floor=0)
        self.check("4 people in room 301", count=4, room="301", name=None)
        self.check("Two people are in 304", count=2, room="304", name=None)
        self.check("room 1203", room="1203", floor=12)

    def test_short_replies(self):
        self.check("rahul", "name", name="rahul")
        self.check("2", "place", floor=2)
        self.check("no", "state", state="out")
        self.check("haan", "state", state="in")
        self.check("someone told me", "first_hand", first_hand=False)
        self.check("10 minutes ago", "seen", seen="now")
        self.check("kal raat", "seen", seen="old")


class InterviewTest(unittest.TestCase):
    def test_asks_only_what_is_missing(self):
        draft, ask, _ = step({}, "name", "Rahul 204 mein so raha tha")
        self.assertEqual((draft["name"], draft["room"], ask), ("Rahul", "204", "seen"))
        draft, ask, _ = step(draft, ask, "10 minutes ago")
        self.assertIsNone(ask)

    def test_leaving_always_needs_a_source(self):
        draft, ask, _ = step({}, "name", "Rahul 204 went out this morning")
        self.assertEqual(ask, "first_hand")
        draft, ask, _ = step(draft, ask, "yes")
        self.assertIsNone(ask)
        self.assertTrue(draft["first_hand"])

    def test_skip_moves_on(self):
        draft, ask, _ = step({"name": "Rahul"}, "place", skip=True)
        self.assertEqual(ask, "state")

    def test_lowercase_name_only(self):
        self.assertEqual(step({}, "name", "rahul")[0]["name"], "rahul")


if __name__ == "__main__":
    unittest.main()
