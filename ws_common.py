from __future__ import annotations
from typing import Dict, Any, List
from models import Student, students_to_dicts

# Message format sent over WebSocket (JSON):
# { "type": "students", "payload": [ {id,name,age,grade}, ... ] }

def make_students_msg(students: List[Student]) -> Dict[str, Any]:
    return {"type": "students", "payload": students_to_dicts(students)}

def parse_students_msg(msg: Dict[str, Any]) -> List[Dict[str, Any]]:
    if not isinstance(msg, dict) or msg.get("type") != "students":
        raise ValueError("Invalid message type")
    payload = msg.get("payload")
    if not isinstance(payload, list):
        raise ValueError("Invalid payload")
    return payload
