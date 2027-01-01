import sys

from exam import ask_model, clean_sql
from shop import read_only

HINT = " Find people and products by name, not by id."

def get_context(example_rows=3):
    lines = []
    for name, create in read_only("SELECT name, sql FROM sqlite_master WHERE type = 'table'"):
        lines.append(create + ";")
        for row in read_only(f"SELECT * FROM {name} LIMIT {example_rows}"):
            lines.append(f"INSERT INTO {name} VALUES {row};")
    return "\n".join(lines)


def write_sql(question, example_rows=3, hint=HINT):
    return clean_sql(ask_model("default_model", get_context(example_rows), question + hint))


if __name__ == "__main__":
    question = sys.argv[1]
    sql = write_sql(question)
    print("SQL:   ", sql)
    print("Answer:", read_only(sql))