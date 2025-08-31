from __future__ import annotations
import csv, time, os
from typing import List, Iterable, Tuple, Dict, Any
from models import Student
try:
    import psutil
except Exception:
    psutil = None

def now() -> float:
    return time.perf_counter()

def rss_mb() -> float | None:
    if psutil is None:
        return None
    proc = psutil.Process(os.getpid())
    return proc.memory_info().rss / (1024*1024)

def load_students_csv(path: str) -> Tuple[List[Student], float]:
    t0 = now()
    students: List[Student] = []
    with open(path, "r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            students.append(Student.from_row(row))
    dt = (now() - t0) * 1000.0
    return students, dt

def save_students_csv(path: str, rows: Iterable[Dict[str, Any]]) -> float:
    t0 = now()
    fieldnames = ["id", "name", "age", "grade"]
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for r in rows:
            writer.writerow({k: r[k] for k in fieldnames})
    return (now() - t0) * 1000.0
