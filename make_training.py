import json
import os
import random

from datasets import load_dataset

from exam import INSTRUCTIONS, make_prompt
from make_exam import has_answer, run_sql


def make_example(item):
    return {
        "messages": [
            {"role": "system", "content": INSTRUCTIONS},
            {"role": "user", "content": make_prompt(item["sql_context"], item["sql_prompt"])},
            {"role": "assistant", "content": item["sql"]},
        ]
    }


def save(filename, examples):
    with open(filename, "w") as file:
        for example in examples:
            file.write(json.dumps(example) + "\n")


if __name__ == "__main__":
    data = load_dataset("gretelai/synthetic_text_to_sql", split="train")
    with open("exam.json") as file:
        exam_questions = {item["question"] for item in json.load(file)}

    numbers = list(range(len(data)))
    random.seed(42)
    random.shuffle(numbers)

    examples = []
    for number in numbers:
        item = data[number]
        if item["sql_prompt"] in exam_questions:
            continue
        if has_answer(run_sql(item["sql_context"], item["sql"])):
            examples.append(make_example(item))
        if len(examples) == 2200:
            break

    os.makedirs("data", exist_ok=True)
    save("data/train.jsonl", examples[:2000])
    save("data/valid.jsonl", examples[2000:])
    print("Training examples:", len(examples[:2000]))
    print("Practice-test examples:", len(examples[2000:]))