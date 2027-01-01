import unittest
from app.join import building_map, same_name


def answers(*items):
    return [{"id": i + 1, **a} for i, a in enumerate(items)]


class JoinTest(unittest.TestCase):
    def test_names(self):
        self.assertTrue(same_name("Rahul", "राहुल"))
        self.assertTrue(same_name("Raahul Sharma", "rahul"))
        self.assertTrue(same_name("Pooja", "Puja"))
        self.assertFalse(same_name("Rahul", "Rohan"))
        self.assertFalse(same_name("Rohit", "Mohit"))
        self.assertFalse(same_name("Ramesh", "Rajesh"))
        self.assertFalse(same_name("Rahul Sharma", "Rahul Verma"))

    def test_same_person_counts_once(self):
        m = building_map(answers({"name": "Rahul", "room": "204", "floor": 2, "lives": True},
                                 {"name": "राहुल", "room": "204", "floor": 2, "state": "in", "seen": "now"}))
        self.assertEqual((len(m["people"]), m["likely"], m["up_to"]), (1, 1, 1))

    def test_it_is_not_a_vote(self):
        five = [{"name": "Rahul", "room": "204", "floor": 2, "state": "in", "seen": "today"}] * 5
        m = building_map(answers(*five, {"name": "Rahul", "state": "out", "seen": "now", "who": "Shopkeeper"}))
        self.assertEqual(m["people"][0]["status"], "check")
        self.assertIn("Shopkeeper", m["people"][0]["ask"])
        self.assertEqual((m["likely"], m["up_to"]), (0, 1))

    def test_same_name_other_room_is_not_joined(self):
        m = building_map(answers({"name": "Rahul", "room": "204", "floor": 2, "state": "in"},
                                 {"name": "Rahul", "room": "304", "floor": 3, "state": "in"}))
        self.assertEqual(len(m["people"]), 2)
        self.assertEqual((m["likely"], m["up_to"]), (1, 2))

    def test_unnamed_person_is_kept_as_a_doubt(self):
        m = building_map(answers({"name": "Rahul", "room": "204", "floor": 2, "state": "in"},
                                 {"relation": "roommate", "room": "204", "floor": 2, "state": "in"}))
        self.assertEqual((m["likely"], m["up_to"]), (1, 2))

    def test_group_and_named_person_overlap(self):
        m = building_map(answers({"name": "Asha", "room": "301", "floor": 3, "state": "in"},
                                 {"count": 4, "room": "301", "floor": 3, "state": "in"}))
        self.assertEqual((m["likely"], m["up_to"]), (4, 5))
        self.assertEqual(m["places"][0]["people"], 4)

    def test_only_a_rescuer_can_clear_someone(self):
        a = answers({"name": "Rahul", "room": "204", "floor": 2, "state": "out", "seen": "now", "first_hand": True})
        self.assertEqual(building_map(a)["people"][0]["status"], "said_out")
        self.assertEqual(building_map(a)["up_to"], 1)
        self.assertEqual(building_map(a, {1})["people"][0]["status"], "found")

    def test_map_grows_with_the_building(self):
        m = building_map(answers({"name": "Asha", "room": "706", "floor": 7, "state": "in"}))
        self.assertEqual((m["floors"], m["rooms"]), (8, 6))


if __name__ == "__main__":
    unittest.main()
