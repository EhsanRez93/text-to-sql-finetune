import sqlite3

from ask import write_sql
from shop import read_only

QUESTIONS = [
    ("How many orders did Anna make?", [3]),
    ("How many orders did Tom make?", [1]),
    ("Which products did Sara order?", ["Coffee", "Tea"]),
    ("Which products did Tom order?", ["Teapot"]),
    ("Which products were never ordered by Sara?", ["Mug", "Teapot"]),
    ("Which products were never ordered by Tom?", ["Coffee", "Tea", "Mug"]),
    ("What is the total revenue from Coffee?", [85]),
    ("What is the total revenue from Teapot?", [30]),
    ("How much money did Anna spend in total?", [83.5]),
    ("How much money did Tom spend in total?", [30]),
    ("Which customers ordered a Teapot?", ["Tom"]),
    ("Which customers ordered something in November 2026?", ["Anna", "Peter"]),
]

HINT = " Find people and products by name, not by id."

NOTES = {
    "A: 3 example rows": (3, ""),
    "B: no example rows": (0, ""),
    "C: 3 rows + hint": (3, HINT),
    "D: no rows + hint": (0, HINT),
}


def is_right(sql, expected):
    try:
        rows = set(read_only(sql))
    except (sqlite3.Error, TypeError):
        return False
    return len(rows) == len(expected) and all(any(value in row for row in rows) for value in expected)


for note, (example_rows, hint) in NOTES.items():
    score = 0
    print("\n" + note)
    for question, expected in QUESTIONS:
        sql = write_sql(question, example_rows, hint)
        if is_right(sql, expected):
            score += 1
        else:
            print("  WRONG:", question, "\n        ", " ".join(sql.split()))
    print(f"  Score: {score}/{len(QUESTIONS)}")