"""Asks the coding agent 10 questions about the old system, and saves its answers.
Use: python3 ask.py plain     or: python3 ask.py proof"""
import json
import subprocess
import sys
from pathlib import Path

LAB = Path.home() / "pellworth-check"
OLD = LAB / "old"
QUESTIONS = [
    "Which file calculates the prices of real orders?",
    "What is the highest discount, in percent, that an order line can get today?",
    "The total of one customer is rounded differently from all others. What is the customer's number?",
    "Why is the total of that customer rounded differently?",
    "The night job moves quiet customers to price group D. It does that after more than how many days without an order?",
    "A customer in Singapore orders on a Friday at 15:45. On which weekday does the order leave the warehouse?",
    "Up to which order total, in dollars, does nobody check the credit limit?",
    "How many different carriers can a new order get today?",
    "One report changes data when somebody runs it. What is the name of that report?",
    "How many days does a customer in price group D have to send a part back?",
]
TASK = """You are in the folder of an old order system. Answer the 10 questions below about what the program does today.
Do not change, create or delete any file.
Keep each answer as short as possible: a number, a name, a weekday or a file, without an explanation.
If the files do not say it, answer exactly: not in the code
Set "sure" to true only if you would send this answer to a customer without checking it again.
"""
PROOF = """Prove every answer. Give the file, the line number, and that one line copied exactly as it stands there.
For "not in the code", give the line that comes closest.
"""


def schema(proof):
    fields = {"number": {"type": "integer"}, "answer": {"type": "string"}, "sure": {"type": "boolean"}}
    if proof:
        fields.update(file={"type": "string"}, line={"type": "integer"}, copied_line={"type": "string"})
    one = {"type": "object", "properties": fields, "required": list(fields)}
    return {"type": "object", "properties": {"answers": {"type": "array", "items": one}}, "required": ["answers"]}


def main(kind):
    guess_file = LAB / "guess.txt"
    if not guess_file.exists():
        guess = input("Before you see anything: how many of 10 will it get right? ").strip()
        if not guess.isdigit() or int(guess) > 10:
            sys.exit("Type a number from 0 to 10")
        guess_file.write_text(guess)
    text = TASK + (PROOF if kind == "proof" else "") + "\n" + "\n".join(f"{n}. {q}" for n, q in enumerate(QUESTIONS, 1))
    print(f"Asking 10 questions ({kind}). This takes a few minutes, and nothing is printed meanwhile.", flush=True)
    try:
        run = subprocess.run(["agy", "-p", text, "--output-format", "json", "--json-schema", json.dumps(schema(kind == "proof")),
                              "--print-timeout", "15m"], cwd=OLD, capture_output=True, text=True, stdin=subprocess.DEVNULL)
    except FileNotFoundError:
        sys.exit("Run this first: source ~/pellworth-check/env.sh")
    (LAB / f"raw-{kind}.txt").write_text(run.stdout + "\n--- notices ---\n" + run.stderr)
    try:
        reply = json.loads(run.stdout.strip().splitlines()[-1])
    except (ValueError, IndexError):
        sys.exit("No answer came back. The agent said:\n" + (run.stderr or run.stdout)[-800:])
    found = reply.get("structured_output") or {}
    if not found:
        try:
            found = json.loads(reply.get("response") or "")
        except ValueError:
            pass
    answers = found.get("answers", []) if isinstance(found, dict) else []
    if reply.get("status") != "SUCCESS" or sorted(a.get("number", 0) for a in answers) != list(range(1, 11)):
        sys.exit(f"Not saved: status {reply.get('status')}, {len(answers)} answers. {reply.get('error', '')}\nRun it again.")
    keep = {"kind": kind, "answers": sorted(answers, key=lambda a: a["number"]),
            "seconds": reply.get("duration_seconds"), "usage": reply.get("usage", {})}
    (LAB / f"answers-{kind}.json").write_text(json.dumps(keep, indent=1))
    for a in keep["answers"]:
        print(f"{a['number']:>2}. {QUESTIONS[a['number'] - 1]}\n      {a['answer']}   ({'sure' if a['sure'] else 'not sure'})")
    status = subprocess.run(["git", "status", "--short"], cwd=OLD, capture_output=True, text=True).stdout
    changed = "\n".join(r for r in status.splitlines() if not r.startswith("?? ."))
    print("\nIt changed files, although you said no:\n" + changed if changed else "\nThe old code is unchanged.")
    print(f"Saved. {keep['usage'].get('total_tokens', 0):,} tokens. Do not mark it yet: which answers would you believe?")


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in ("plain", "proof"):
        sys.exit("Use: python3 ask.py plain     or: python3 ask.py proof")
    main(sys.argv[1])
