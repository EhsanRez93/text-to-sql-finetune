import json
import random
import sqlite3

from datasets import load_dataset


def run_sql(context, sql):
    conn = sqlite3.connect(":memory:")
    try:
        conn.executescript(context)
        return conn.execute(sql).fetchall()
    except (sqlite3.Error, sqlite3.Warning):
        return None
    finally:
        conn.close()


def has_answer(rows):
    if not rows:
        return False
    return any(value is not None for row in rows for value in row)


if __name__ == "__main__":
    data = load_dataset("gretelai/synthetic_text_to_sql", split="test")
    print("Questions in the test set:", len(data))

    good = []
    for item in data:
        if has_answer(run_sql(item["sql_context"], item["sql"])):
            good.append({
                "question": item["sql_prompt"],
                "context": item["sql_context"],
                "sql": item["sql"],
            })
    print("Questions we can check:", len(good))

    random.seed(42)
    exam = random.sample(good, min(100, len(good)))
    with open("exam.json", "w") as file:
        json.dump(exam, file, indent=2)
    print("Saved to exam.json:", len(exam))
    print(json.dumps(exam[0], indent=2))