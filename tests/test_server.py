import os
import tempfile
import unittest

os.environ["AKH_DB"] = os.path.join(tempfile.mkdtemp(), "test.db")
os.environ["RESCUE_PIN"] = "test-pin"

from fastapi.testclient import TestClient

from app.server import app

web = TestClient(app)
PIN = {"X-Rescue-Pin": "test-pin"}


def report(label, lat=28.6, lng=77.4):
    return web.post("/api/reports", json={"label": label, "lat": lat, "lng": lng}).json()["code"]


def answer(code, local_id, **facts):
    return web.post(f"/api/reports/{code}/answers", json={"facts": facts, "reporter": "r1", "who": "Neighbour", "local_id": local_id})


def rescue_map(code):
    return web.get(f"/api/rescue/{code}/map", headers=PIN).json()


class ServerTest(unittest.TestCase):
    def test_names_need_the_pin(self):
        code = report("Private", 10, 10)
        answer(code, "private-1", name="Rahul", room="204", floor=2)
        self.assertEqual(web.get(f"/api/rescue/{code}/map").status_code, 401)
        self.assertNotIn("Rahul", web.get(f"/api/reports/{code}").text)
        self.assertEqual(rescue_map(code)["people"][0]["name"], "Rahul")

    def test_nearby_report_is_offered_first(self):
        code = report("Blue hostel", 20, 20)
        near = web.get("/api/reports/near", params={"lat": 20.0003, "lng": 20}).json()
        self.assertEqual([r["code"] for r in near], [code])
        self.assertEqual(web.get("/api/reports/near", params={"lat": 20.01, "lng": 20}).json(), [])

    def test_join_keeps_both_links_and_all_answers(self):
        a, b = report("Hostel", 30, 30), report("Building near gate", 30.0002, 30)
        answer(a, "join-0001", name="Rahul", room="204", floor=2, state="in")
        answer(b, "join-0002", name="राहुल", room="204", floor=2, state="in")
        answer(b, "join-0003", name="Priya", room="301", floor=3, state="in")
        pairs = web.get("/api/rescue/overview", headers=PIN).json()["duplicates"]
        self.assertIn((b, a), [(p["from"], p["into"]) for p in pairs])
        web.post("/api/rescue/join", json={"source": b, "target": a}, headers=PIN)
        self.assertEqual(rescue_map(b)["report"]["code"], a)
        self.assertEqual((rescue_map(a)["answers"], rescue_map(a)["likely"]), (3, 2))
        answer(b, "join-0004", name="Imran", room="403", floor=4, state="in")
        self.assertEqual(rescue_map(a)["likely"], 3)

    def test_undo_join(self):
        a, b = report("One", 40, 40), report("Two", 40, 40)
        answer(b, "undo-0001", name="Asha", floor=1, state="in")
        web.post("/api/rescue/join", json={"source": b, "target": a}, headers=PIN)
        web.post(f"/api/rescue/{b}/undo-join", headers=PIN)
        self.assertEqual((rescue_map(a)["answers"], rescue_map(b)["answers"]), (0, 1))

    def test_retry_does_not_save_twice(self):
        code = report("Retry", 50, 50)
        for _ in range(3):
            answer(code, "same-id-1", name="Asha", floor=1, state="in")
        self.assertEqual(rescue_map(code)["answers"], 1)

    def test_found_and_undo(self):
        code = report("Found", 60, 60)
        answer(code, "found-001", name="Asha", floor=1, state="in")
        ids = [a["id"] for a in rescue_map(code)["people"][0]["answers"]]
        web.post("/api/rescue/found", json={"answer_ids": ids}, headers=PIN)
        self.assertEqual((rescue_map(code)["likely"], rescue_map(code)["found"]), (0, 1))
        web.post("/api/rescue/found", json={"answer_ids": ids, "found": False}, headers=PIN)
        self.assertEqual(rescue_map(code)["likely"], 1)

    def test_empty_answer_is_refused(self):
        self.assertEqual(answer(report("Empty", 70, 70), "empty-001", state="in").status_code, 422)

    def test_pages_and_qr(self):
        code = report("Pages", 80, 80)
        for path in ("/", f"/r/{code}", "/rescue", "/static/style.css", f"/api/reports/{code}/qr.svg"):
            self.assertEqual(web.get(path).status_code, 200, path)

    def test_live_update(self):
        with web.websocket_connect("/ws") as ws:
            ws.send_text("test-pin")
            web.get("/api/safety")
            report("Live", 85, 85)
            self.assertEqual(ws.receive_text(), "changed")


if __name__ == "__main__":
    unittest.main()
