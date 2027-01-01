import json
import random

from datasets import load_dataset

from make_exam import has_answer, run_sql

with open("exam_100.json") as file:
    used = {item["question"] for item in json.load(file)}

with open("data/train.jsonl") as file:
    lessons = file.read()

data = load_dataset("gretelai/synthetic_text_to_sql", split="test")

good = []
for item in data:
    question = item["sql_prompt"]
    if question in used or json.dumps(question)[1:-1] in lessons:
        continue
    if has_answer(run_sql(item["sql_context"], item["sql"])):
        good.append({
            "question": question,
            "context": item["sql_context"],
            "sql": item["sql"],
        })
        used.add(question)

random.seed(42)
exam = random.sample(good, 500)
with open("exam.json", "w") as file:
    json.dump(exam, file, indent=2)
print("New questions to choose from:", len(good))
print("Saved to exam.json:", len(exam))