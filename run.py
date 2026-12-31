"""Start the demo.

    python run.py            only this laptop can open it
    python run.py --phones   phones on the same Wi-Fi can open it too
"""
import os
import socket
import sys

import uvicorn


def wifi_address():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("192.0.2.1", 9))  # nothing is sent, this only picks the right network card
        return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        s.close()


if __name__ == "__main__":
    phones = "--phones" in sys.argv
    port = int(os.environ.get("PORT", 8000))
    base = f"http://{wifi_address() if phones else 'localhost'}:{port}"
    if phones:
        os.environ["AKH_BASE"] = base

    from app.server import RESCUE_PIN, app

    print(f"\n  People outside : {base}/\n  Rescue screen  : {base}/rescue\n  Rescue PIN     : {RESCUE_PIN}\n", flush=True)
    uvicorn.run(app, host="0.0.0.0" if phones else "127.0.0.1", port=port, log_level="warning")
