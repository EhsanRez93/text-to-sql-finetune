import json
import sys
from itertools import permutations

from exam import tidy
from make_exam import run_sql


def pick(rows, columns):
    return [tuple(row[c] for c in columns) for row in rows]


def has_same_columns_inside(small, big):
    for columns in permutations(range(len(big[0])), len(small[0])):
        if tidy(pick(big, columns)) == tidy(small):
            return columns
    return None


def is_fair(question, correct, model):
    if not model or len(model) != len(correct):
        return False
    if len(model[0]) >= len(correct[0]):
        return has_same_columns_inside(correct, model) is not None

    columns = has_same_columns_inside(model, correct)
    if columns is None:
        return False
    missing = [c for c in range(len(correct[0])) if c not in columns]
    return all(str(row[c]).lower() in question.lower() for row in correct for c in missing)


if __name__ == "__main__":
    with open(sys.argv[1]) as file:
        mistakes = json.load(file)

    with open("exam.json") as file:
        total = len(json.load(file))

    extra = 0
    for item in mistakes:
        correct = run_sql(item["context"], item["sql"])
        model = run_sql(item["context"], item["model_sql"])
        if is_fair(item["question"], correct, model):
            extra += 1

    strict = total - len(mistakes)
    print(f"Strict score: {strict}/{total} = {strict / total:.1%}")
    print(f"Fair score:   {strict + extra}/{total} = {(strict + extra) / total:.1%}")