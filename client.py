from __future__ import annotations
import argparse, asyncio, json
from typing import List
import websockets
from models import Student
from io_utils import load_students_csv, now, rss_mb
from ws_common import make_students_msg

def filter_search(students: List[Student], sid: int | None, name_sub: str | None) -> List[Student]:
    out = students
    if sid is not None:
        out = [s for s in out if s.id == sid]
    if name_sub is not None:
        sub = name_sub.lower()
        out = [s for s in out if sub in s.name.lower()]
    return out

def sort_students(students: List[Student], by: str, desc: bool) -> List[Student]:
    keyf = {
        "id": lambda s: s.id,
        "name": lambda s: s.name.lower(),
        "age": lambda s: s.age,
        "grade": lambda s: s.grade,
    }.get(by)
    if keyf is None:
        raise ValueError(f"Unsupported sort key: {by}")
    return sorted(students, key=keyf, reverse=desc)

async def send_ws(ws_url: str, students: List[Student]) -> float:
    t0 = now()
    async with websockets.connect(ws_url, max_size=None) as ws:
        await ws.send(json.dumps(make_students_msg(students)))
        # optional: wait for ack
        ack = await ws.recv()
        # You could validate ack == "ok"
    return (now() - t0) * 1000.0

def print_table(students: List[Student], head: int | None):
    rows = students if head is None else students[: head]
    for s in rows:
        print(f"{s.id:>4} | {s.name:<20} | age={s.age:<2} | grade={s.grade:.2f}")
    if head is not None and len(students) > head:
        print(f"... ({len(students)-head} more)")    

def main():
    ap = argparse.ArgumentParser(description="Student Record Management — Client")
    sub = ap.add_subparsers(dest="cmd", required=True)

    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--input", default="students.txt", help="Input CSV path")

    ap_list = sub.add_parser("list", parents=[common])
    ap_list.add_argument("--head", type=int, default=None)

    ap_search = sub.add_parser("search", parents=[common])
    g = ap_search.add_mutually_exclusive_group(required=True)
    g.add_argument("--id", type=int)
    g.add_argument("--name", type=str)
    ap_search.add_argument("--send", action="store_true")
    ap_search.add_argument("--ws", default="ws://127.0.0.1:8765")

    ap_sort = sub.add_parser("sort", parents=[common])
    ap_sort.add_argument("--by", choices=["id","name","age","grade"], required=True)
    ap_sort.add_argument("--desc", action="store_true")
    ap_sort.add_argument("--send", action="store_true")
    ap_sort.add_argument("--ws", default="ws://127.0.0.1:8765")

    args = ap.parse_args()

    students, t_load_ms = load_students_csv(args.input)
    mem = rss_mb()
    # default view set
    view = students

    if args.cmd == "list":
        print_table(view, args.head)
        print(f"[perf] load={t_load_ms:.1f}ms records={len(students)}" + (f" rss={mem:.1f}MB" if mem else ""))
        return

    if args.cmd == "search":
        view = filter_search(students, args.id if hasattr(args, "id") else None, args.name if hasattr(args, "name") else None)
        print_table(view, None)
        t_sort_ms = 0.0  # none
        t_tx_ms = 0.0
        if args.send:
            t_tx_ms = asyncio.run(send_ws(args.ws, view))
        print(f"[perf] load={t_load_ms:.1f}ms sort={t_sort_ms:.1f}ms tx={t_tx_ms:.1f}ms records={len(view)}" + (f" rss={mem:.1f}MB" if mem else ""))
        return

    if args.cmd == "sort":
        t0 = now()
        view = sort_students(students, args.by, args.desc)
        t_sort_ms = (now() - t0) * 1000.0
        print_table(view, 10)
        t_tx_ms = 0.0
        if args.send:
            t_tx_ms = asyncio.run(send_ws(args.ws, view))
        print(f"[perf] load={t_load_ms:.1f}ms sort={t_sort_ms:.1f}ms tx={t_tx_ms:.1f}ms records={len(view)}" + (f" rss={mem:.1f}MB" if mem else ""))
        return

if __name__ == "__main__":
    main()

