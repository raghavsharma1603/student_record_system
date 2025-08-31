from __future__ import annotations
import argparse, asyncio, json, logging, signal, sys
import websockets
# from websockets.server import WebSocketServerProtocol
from websockets.legacy.server import WebSocketServerProtocol
from typing import List, Dict, Any
from io_utils import save_students_csv, now, rss_mb
from ws_common import parse_students_msg

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

async def handle(ws: WebSocketServerProtocol):
    async for raw in ws:
        try:
            msg = json.loads(raw)
            rows = parse_students_msg(msg)  # list of dicts
            logging.info(f"Received {len(rows)} students")
            t_save = save_students_csv(args.out, rows)
            mem = rss_mb()
            logging.info(f"[perf] save={t_save:.1f}ms records={len(rows)}" + (f" rss={mem:.1f}MB" if mem else ""))
            await ws.send("ok")
        except Exception as e:
            logging.exception("Failed to handle message")
            await ws.send("error")

async def main_async(host: str, port: int):
    async with websockets.serve(handle, host, port, max_size=None):
        logging.info(f"Server listening on ws://{host}:{port}")
        # run forever; wait on cancellation
        await asyncio.Future()

def main():
    global args
    ap = argparse.ArgumentParser(description="Student Record Management — Server")
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--out", default="received_students.csv")
    args = ap.parse_args()

    loop = asyncio.get_event_loop()
    if sys.platform != "win32":
        for sig in (signal.SIGINT, signal.SIGTERM):
            loop.add_signal_handler(sig, loop.stop)
    else:
        logging.info("Signal handlers not supported on Windows — use Ctrl+C to stop manually.")

    try:
        loop.run_until_complete(main_async(args.host, args.port))
    finally:
        loop.close()


if __name__ == "__main__":
    main()
