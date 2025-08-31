#!/usr/bin/env bash
# FOR LINUX ANS MACOS -use git bash to run this file 
set -euo pipefail
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
# start server in background
python server.py --host 127.0.0.1 --port 8765 --out received_students.csv &
SERVER_PID=$!
sleep 1
# send sorted-by-grade desc
python client.py sort --by grade --desc --send --ws ws://127.0.0.1:8765
kill $SERVER_PID || true
echo "Demo complete. See received_students.csv"
