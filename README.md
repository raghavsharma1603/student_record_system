# Student Record Management System — WebSocket Edition

This mini system implements a Student Record Management System that:
- Reads student data from a file (`students.txt` as CSV: `id,name,age,grade`)
- Supports core data ops: **list**, **search**, **sort**
- **Transmits** the (optionally filtered/sorted) data over a **WebSocket** connection (client)
- **Receives** it in another program (server) and **saves** as CSV
- Prints **performance statistics** (records processed; time for load/sort/transmit/save; memory optional)

> Built with **Python 3.10+** using `asyncio` and the `websockets` package.

---

## Project Structure

```
student_record_system/
├─ client.py               # CLI client: load/search/sort/list + send via WebSocket
├─ server.py               # WebSocket server: receive records and write CSV
├─ models.py               # Student dataclass + schema validation
├─ io_utils.py             # File I/O helpers (CSV), timing + memory metrics
├─ ws_common.py            # Shared WS message schema
├─ tests/
│  └─ test_models.py       # Tiny unit test for parsing/validation
├─ students.txt            # Sample input (CSV-formatted text)
├─ requirements.txt
└─ run_demo.sh             # One-command demo script
```

---

## Quick Start

1) Create a virtual environment and install deps
```bash
python -m venv .venv
.venv\Scripts\activate  # source .venv/bin/activate   #For Linux
pip install -r requirements.txt
```

2) Start the WebSocket **server** (terminal A)
```bash
python server.py --host 127.0.0.1 --port 8765 --out received_students.csv
```

3) Run the **client** (terminal B) — choose operations then transmit
```bash
# List first 5 students (no network)
python client.py list --head 5 --input students.txt

# Search by name substring, then send to server
python client.py search --name "an" --send --ws ws://127.0.0.1:8765

# Sort by grade desc, then send
python client.py sort --by grade --desc --send --ws ws://127.0.0.1:8765
```

4) See the server output file `received_students.csv` and metrics printed by both sides.

---

## CLI Usage

**Client commands**

```bash
python client.py list   [--head N] [--input students.txt]
python client.py search [--id ID | --name SUBSTR] [--input students.txt] [--send] [--ws WS_URL]
python client.py sort   --by {id,name,age,grade} [--desc] [--input students.txt] [--send] [--ws WS_URL]
```

- `--send` + `--ws` will transmit the current records to the server.

**Server**

```bash
python server.py --host 0.0.0.0 --port 8765 --out received_students.csv
```

---

## Performance Statistics

Both client and server print stats like:
- Records processed
- Time to **load/parse**
- Time to **sort** (client only)
- Time to **transmit** (client)
- Time to **save** CSV (server)
- **Memory usage** (optional, if `psutil` installed)

Example (client):
```
[perf] load=2.3ms sort=1.2ms tx=8.7ms records=1000 rss=72.5MB
```

---

## Bonus/Extensibility

- Modular: `models.py`, `io_utils.py`, `ws_common.py` decouple logic
- Scalable: CSV streaming reads; pandas only optional for developers
- Reusable components: clean I/O and WebSocket helpers
- Error handling & logging included
- Async via `asyncio` + `websockets`; supports live multiple sends
- Tiny unit test shows basic validation works

---

## Known Limitations

- Uses `websockets` third‑party package
- Sample validation is minimal; plug in `pydantic` if desired
- CSV schema assumed to be: `id,name,age,grade`

---

## Requirements

See `requirements.txt`:
- websockets
- psutil (optional, for memory stats)
- pytest (optional, to run tests)

Run tests:
```bash
pytest -q
```

Enjoy!
