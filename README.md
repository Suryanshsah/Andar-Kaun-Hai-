# Andar Kaun Hai? (Who is still inside?)

When a building collapses, rescuers often do not know how many people are inside or on which floor.
The people standing outside often know. This tool asks many of them at once and turns their answers
into one live map for the rescue team.

> **This is a demo, not an emergency service. In a real emergency in India, call 112.**

## What works in this demo

- Opens in a phone browser. No app to download.
- Shows fixed safety steps before any question.
- Finds the right building: shows nearby reports before a new one is made.
- Asks short questions in English or Hindi, and only asks for what is still missing.
- Understands typed or spoken English, Hinglish and Hindi.
- Counts the same person once, even if one answer is in Hindi and another in English.
- Marks answers that clash. It is not a vote. It also suggests the next question to ask.
- Joins two reports of the same building when a rescuer confirms. Both links keep working.
- Updates the rescue screen live, and keeps answers on the phone when there is no network.
- Shows names only on the rescue screen, behind a PIN.

## Run it (Windows, Python 3.10 or newer)

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python run.py
```

Open the two links printed in the terminal. The rescue PIN is printed there too and changes each time.
On the rescue screen, press **Load sample answers** to see a full example.

To let phones on the same Wi-Fi open it, use `run.py --phones`. Windows may ask you to allow Python on the network.
On phones, the voice button and location need an `https` address, so type or use the mic on the phone keyboard.

To clear all demo data, stop the program and delete `data.db`.

## Run the tests

```powershell
.\.venv\Scripts\python -X utf8 -m unittest discover -s tests
```

## How it is built

| File | Job |
|---|---|
| `app/safety.py` | Fixed safety steps, always shown word for word |
| `app/extract.py` | Fact finder: turns a sentence into name, floor, room, inside or left |
| `app/interview.py` | Picks the next question |
| `app/join.py` | Joining engine: same person, clashing answers, search order |
| `app/store.py` | Saves reports and answers, finds nearby reports, joins reports |
| `app/server.py` | Web server and live updates |
| `web/` | Phone page and rescue screen |

## Honest limits

- The fact finder uses word rules, not an AI model yet. It will miss some sentences, so the person always checks the answer before sending.
- The confidence weights in `app/join.py` are our first guess. They have not been measured.
- It shows the last known room, not the place under the rubble. A room with no report must still be searched.
- The safety text needs to be checked by a trained rescuer before any real use.
- The voice button uses the browser's speech service. In Chrome, the audio goes to Google.

## Next steps

- [ ] Replace the word rules with an LLM that returns the same fields
- [ ] Map pin for people who are far from the building
- [ ] Whisper for voice, so it does not depend on the browser
- [ ] Mock collapse test: speed, count accuracy, wrong answers caught
- [ ] 3D building view
