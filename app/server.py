"""Web server: gives the pages, saves answers and updates the rescue screen live."""
import asyncio
import hmac
import os
import secrets
import time
from pathlib import Path

import segno
from fastapi import Depends, FastAPI, Header, HTTPException, Request, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from . import interview, safety, sample
from .join import building_map
from .store import Store

WEB = Path(__file__).parent.parent / "web"
RESCUE_PIN = os.environ.get("RESCUE_PIN") or f"{secrets.randbelow(10**6):06d}"

app = FastAPI(title="Andar Kaun Hai?")
store = Store(os.environ.get("AKH_DB", str(Path(__file__).parent.parent / "data.db")))
screens = set()  # open rescue screens


async def tell_screens():
    for ws in list(screens):
        try:
            await ws.send_text("changed")
        except Exception:
            screens.discard(ws)


async def rescuer(x_rescue_pin: str = Header("")):
    if not hmac.compare_digest(x_rescue_pin.encode(), RESCUE_PIN.encode()):
        await asyncio.sleep(0.5)  # slows down guessing
        raise HTTPException(401, "Wrong PIN")


def need(code):
    report = store.report(code)
    if not report:
        raise HTTPException(404, "No report has this code")
    return report


def public(r):
    """What anyone may see. Never includes names or answers."""
    return {"code": r["code"], "label": r["label"], "floors": r["floors"], "metres": r.get("metres"),
            "minutes": int((time.time() - r["created"]) / 60)}


# ---------- pages ----------
@app.get("/")
@app.get("/r/{code}")
async def phone_page(code: str = ""):
    return FileResponse(WEB / "index.html")


@app.get("/rescue")
async def rescue_page():
    return FileResponse(WEB / "rescue.html")


# ---------- people outside ----------
class NewReport(BaseModel):
    label: str = Field(min_length=2, max_length=80)
    lat: float | None = Field(None, ge=-90, le=90)
    lng: float | None = Field(None, ge=-180, le=180)
    floors: int = Field(4, ge=1, le=60)


class Facts(BaseModel):
    name: str | None = Field(None, max_length=60)
    relation: str | None = Field(None, max_length=30)
    room: str | None = Field(None, max_length=6)
    floor: int | None = Field(None, ge=0, le=60)
    count: int | None = Field(None, ge=1, le=50)
    state: str | None = Field(None, pattern="^(in|out)$")
    lives: bool | None = None
    seen: str | None = Field(None, pattern="^(now|today|old)$")
    first_hand: bool | None = None
    said: str | None = Field(None, max_length=600)
    skipped: list[str] = Field(default_factory=list, max_length=10)


class Turn(BaseModel):
    draft: Facts = Facts()
    expecting: str | None = Field(None, max_length=20)
    text: str = Field("", max_length=400)
    skip: bool = False


class Answer(BaseModel):
    facts: Facts
    reporter: str = Field(min_length=1, max_length=40)
    who: str = Field("Someone nearby", max_length=30)
    local_id: str = Field(min_length=8, max_length=60)


@app.get("/api/safety")
async def safety_steps():
    return safety.STEPS


@app.get("/api/reports/near")
async def near(lat: float, lng: float):
    return [public(r) for r in store.near(lat, lng)]


@app.get("/api/reports")
async def recent():
    return [public(r) for r in store.open_reports()[:20]]


@app.post("/api/reports")
async def new_report(body: NewReport):
    code = store.add_report(body.label.strip(), body.lat, body.lng, body.floors)
    await tell_screens()
    return public(store.report(code))


@app.get("/api/reports/{code}")
async def one_report(code: str):
    return public(need(code))


@app.post("/api/interview")
async def interview_turn(turn: Turn):
    draft = turn.draft.model_dump(exclude_none=True)
    if not draft.get("skipped"):
        draft.pop("skipped", None)
    draft, ask, question = interview.step(draft, turn.expecting, turn.text, turn.skip)
    return {"draft": draft, "expecting": ask, "question": question}


@app.post("/api/reports/{code}/answers")
async def save_answer(code: str, body: Answer):
    report = need(code)
    facts = body.facts.model_dump(exclude_none=True, exclude={"skipped"})
    if not any(facts.get(k) is not None for k in ("name", "room", "floor", "count", "relation")):
        raise HTTPException(422, "Add a name, floor or room first")
    store.add_answer(report["code"], body.reporter, body.who, facts, body.local_id)
    await tell_screens()
    return {"saved": True}


@app.get("/api/reports/{code}/qr.svg")
async def qr(code: str, request: Request):
    base = os.environ.get("AKH_BASE") or str(request.base_url).rstrip("/")
    svg = segno.make(f"{base}/r/{need(code)['code']}", error="m").svg_inline(scale=6, border=2, dark="#000", light="#fff")
    return Response(svg.replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ', 1), media_type="image/svg+xml")


# ---------- rescue team ----------
@app.get("/api/rescue/overview", dependencies=[Depends(rescuer)])
async def overview():
    return {"reports": [public(r) for r in store.open_reports()], "duplicates": store.possible_duplicates()}


@app.get("/api/rescue/{code}/map", dependencies=[Depends(rescuer)])
async def rescue_map(code: str, request: Request):
    report = need(code)
    data = building_map(store.answers(report["code"]), store.found_ids(), floors=report["floors"])
    base = os.environ.get("AKH_BASE") or str(request.base_url).rstrip("/")
    joined = [c for c in store.family(report["code"]) if c != report["code"]]
    return {**data, "report": public(report), "joined": joined, "link": f"{base}/r/{report['code']}"}


class Found(BaseModel):
    answer_ids: list[int] = Field(min_length=1, max_length=500)
    found: bool = True


@app.post("/api/rescue/found", dependencies=[Depends(rescuer)])
async def mark_found(body: Found):
    store.set_found(body.answer_ids, body.found)
    await tell_screens()
    return {"ok": True}


class Join(BaseModel):
    source: str
    target: str


@app.post("/api/rescue/join", dependencies=[Depends(rescuer)])
async def join_reports(body: Join):
    if not store.join(body.source, body.target):
        raise HTTPException(400, "These reports cannot be joined")
    await tell_screens()
    return {"ok": True}


@app.post("/api/rescue/{code}/undo-join", dependencies=[Depends(rescuer)])
async def undo_join(code: str):
    store.undo_join(code)
    await tell_screens()
    return {"ok": True}


@app.post("/api/rescue/sample", dependencies=[Depends(rescuer)])
async def load_sample():
    code = sample.load(store)
    await tell_screens()
    return {"code": code}


@app.websocket("/ws")
async def live(ws: WebSocket):
    await ws.accept()
    try:
        pin = await asyncio.wait_for(ws.receive_text(), 10)
        if not hmac.compare_digest(pin.encode(), RESCUE_PIN.encode()):
            await ws.close(4401)
            return
        screens.add(ws)
        while True:
            await ws.receive_text()
    except (WebSocketDisconnect, asyncio.TimeoutError):
        pass
    finally:
        screens.discard(ws)


app.mount("/static", StaticFiles(directory=WEB), name="static")
