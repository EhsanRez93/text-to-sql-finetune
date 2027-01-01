import json
import os
import re
import sys

from openai import OpenAI

from make_exam import run_sql

client = OpenAI(base_url=os.getenv("MODEL_URL", "http://localhost:11434/v1"), api_key="none")

INSTRUCTIONS = "Write one SQLite query that answers the question. Reply with only the SQL."


def make_prompt(context, question):
    return f"Database:\n{context}\n\nQuestion: {question}"


def ask_model(model, context, question):
    reply = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": INSTRUCTIONS},
            {"role": "user", "content": make_prompt(context, question)},
        ],
        temperature=0,
        max_tokens=300,
    )
    return reply.choices[0].message.content


def clean_sql(text):
    match = re.search(r"```(?:sql|sqlite)?\s*(.*?)```", text, re.DOTALL | re.IGNORECASE)
    if match:
        text = match.group(1)
    return text.strip()


def tidy(rows):
    return sorted(
        [f"{value:.2f}" if isinstance(value, (int, float)) else str(value) for value in row]
        for row in rows
    )


def is_correct(context, model_sql, correct_sql):
    if not model_sql.upper().startswith(("SELECT", "WITH")):
        return False
    model_rows = run_sql(context, model_sql)
    if model_rows is None:
        return False
    return tidy(model_rows) == tidy(run_sql(context, correct_sql))


if __name__ == "__main__":
    model = sys.argv[1]
    with open("exam.json") as file:
        exam = json.load(file)

    score = 0
    mistakes = []
    for number, item in enumerate(exam, start=1):
        model_sql = clean_sql(ask_model(model, item["context"], item["question"]))
        if is_correct(item["context"], model_sql, item["sql"]):
            score += 1
        else:
            mistakes.append({**item, "model_sql": model_sql})
        print(f"{number}/{len(exam)}  score: {score}", end="\r")

    with open("mistakes.json", "w") as file:
        json.dump(mistakes, file, indent=2)
    print(f"\nModel: {model}")
    print(f"Score: {score}/{len(exam)}")