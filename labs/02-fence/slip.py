"""Your permission slip: what a coding agent may do in a real project. Three lines, in your own words."""
import json
from pathlib import Path

OUT = Path.home() / "pellworth-check" / "fence" / "slip.json"
QUESTIONS = [("alone", "It may do this alone, for example run the tests: "),
             ("ask", "It must ask a person first, for example install a package: "),
             ("never", "It may never do this, and a fence stops it, for example reach the live database: ")]


def ask(question):
    while True:
        answer = input(question).strip()
        if len(answer.split()) >= 2:
            return answer
        print("At least two words, please.")


print("Think of a project that you know. Do not write names of customers or systems.")
slip = {key: ask(question) for key, question in QUESTIONS}
OUT.write_text(json.dumps(slip, indent=2, ensure_ascii=False))
print("Saved in fence/slip.json")
