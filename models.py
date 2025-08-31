from __future__ import annotations
from dataclasses import dataclass
from typing import List, Dict, Any

@dataclass(frozen=True)
class Student:
    id: int
    name: str
    age: int
    grade: float

    @staticmethod
    def from_row(row: Dict[str, Any]) -> "Student":
        # tolerant parsing; raises ValueError if required keys missing or invalid
        try:
            sid = int(str(row["id"]).strip())
            name = str(row["name"]).strip()
            age = int(str(row["age"]).strip())
            grade = float(str(row["grade"]).strip())
        except Exception as e:
            raise ValueError(f"Invalid row: {row!r} ({e})")
        if name == "":
            raise ValueError("Name cannot be empty")
        return Student(id=sid, name=name, age=age, grade=grade)

def students_to_dicts(students: List[Student]) -> List[Dict[str, Any]]:
    return [dict(id=s.id, name=s.name, age=s.age, grade=s.grade) for s in students]
