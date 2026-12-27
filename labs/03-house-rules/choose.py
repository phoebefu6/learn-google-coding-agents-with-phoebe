"""Three short answers: what you learned about rules, for this house and for yours."""
import json
from pathlib import Path

HOUSE = Path.home() / "pellworth-check" / "house"


def ask(question, good, help_text):
    while True:
        answer = input(question).strip()
        if good(answer):
            return answer
        print(help_text)


def number(text):
    return text in list("12345678")


def words(text):
    return len(text.split()) >= 4


notes = {"most": ask("Which rule changed the most? Its number, 1 to 8: ", number, "A number from 1 to 8, please."),
         "drop": ask("Which rule would you delete, because the agent keeps it anyway? 1 to 8: ", number, "A number from 1 to 8, please."),
         "mine": ask("One rule for a project of yours that no newcomer could guess. No real names: ", words, "At least four words, please.")}
(HOUSE / "choose.json").write_text(json.dumps(notes, indent=1, ensure_ascii=False))
print("Saved in house/choose.json")
