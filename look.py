import json

from make_exam import run_sql

with open ("mistakes.json") as file:
    mistakes = json.load(file)

broken = 0
for item in mistakes:
    if run_sql(item["context"], item["model_sql"]) is None:
        broken += 1

print("Mistakes:", len(mistakes))
print("SQL that does not run:", broken)
print("SQL that runs, but gives a wrong answer:", len(mistakes) - broken)

for item in mistakes[:8]:
    print("\nQuestion:", item["question"])
    print("Correct: ", item["sql"])
    print("Model:   ", item["model_sql"])
    print("Correct result:", run_sql(item["context"], item["sql"]))
    print("Model result:  ", run_sql(item["context"], item["model_sql"]))