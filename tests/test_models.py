import pytest
from models import Student

def test_valid_row():
    s = Student.from_row({"id":"1","name":"Alice","age":"20","grade":"9.1"})
    assert s.id == 1 and s.name == "Alice" and s.age == 20 and abs(s.grade-9.1) < 1e-6

@pytest.mark.parametrize("row", [
    {"id":"x","name":"A","age":"20","grade":"9.1"},
    {"id":"1","name":"","age":"20","grade":"9.1"},
    {"id":"1","name":"A","age":"twenty","grade":"9.1"},
    {"id":"1","name":"A","age":"20","grade":"x"},
])
def test_invalid_rows(row):
    with pytest.raises(ValueError):
        Student.from_row(row)
