import json


def wrong_questions(filename):
    with open(filename) as file:
        return {item["question"] for item in json.load(file)}


before = wrong_questions("big_before.json")
after = wrong_questions("big_after.json")

print("Fixed by training: ", len(before - after))
print("Broken by training:", len(after - before))
print("Wrong in both:     ", len(before & after))