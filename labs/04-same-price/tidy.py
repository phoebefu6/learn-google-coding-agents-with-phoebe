"""Let the agent change the price code. It may write files, and it may run nothing.

python3 tidy.py tidy      clean up shop/pricing2.py, always from the old version
python3 tidy.py reason    repair what differs, and write the reason beside the special line
"""
import json
import subprocess
import sys
from pathlib import Path

LAB = Path.home() / "pellworth-check"
WORK, PLAY = LAB / "work", LAB / "replay"
FILE = "shop/pricing2.py"
RULES = " Change only this file. Keep the names and the results of price_order and price_line, because other files use them. You cannot run commands here."

# This is how such a task is often written: friendly, short, and careless about one word.
TIDY = ("The file " + FILE + " is hard to read. Clean it up: clear names, short functions, no repeated code, and no leftovers "
        "that nobody can explain. Prices must stay correct." + RULES + " At the end, tell me in at most five sentences what you changed and what you were not sure about.")


def git(*args):
    return subprocess.run(["git", "-C", str(WORK), *args], capture_output=True, text=True, check=True).stdout


def ask(name, task):
    print("The agent works. This takes one to three minutes.", flush=True)
    args = ["agy", "-p", task, "--settings", str(PLAY / "settings.json"), "--output-format", "json", "--print-timeout", "8m"]
    try:
        r = subprocess.run(args, cwd=WORK, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=540)
    except FileNotFoundError:
        sys.exit("agy was not found. Run: source ~/pellworth-check/env.sh")
    except subprocess.TimeoutExpired:
        sys.exit("No answer after 9 minutes. Run it again.")
    try:
        answer = json.loads(r.stdout)
    except ValueError:
        answer = {}
    if r.returncode or answer.get("status") != "SUCCESS":
        print("The agent did not finish. It said:\n" + (answer.get("error") or r.stderr or r.stdout)[-900:])
        sys.exit("Run it again.")
    print("\nThe agent said:\n  " + (answer.get("response") or "").strip().replace("\n", "\n  ")[:1500])
    source = (WORK / FILE).read_text() if (WORK / FILE).exists() else ""
    (PLAY / f"{name}.json").write_text(json.dumps({
        "tokens": (answer.get("usage") or {}).get("total_tokens", 0), "seconds": answer.get("duration_seconds") or 0,
        "special_line": "C-0417" in source, "lines": len(source.splitlines()), "changed": git("status", "--porcelain").split()[1::2]}))
    print("\nFiles changed: " + (", ".join(git("status", "--porcelain").split()[1::2]) or "none"))


if __name__ == "__main__":
    if not (PLAY / "golden.json").exists():
        sys.exit("First save the old prices. Run: python3 replay.py record")
    if sys.argv[1:] == ["tidy"]:
        # Start from the old file, also if you repeat this step.
        git("reset", "-q", "--hard")
        git("clean", "-fdq")
        old = (LAB / "old" / FILE).read_text()
        if (WORK / FILE).read_text() != old:
            sys.exit("The new price code is already saved in Git. Nothing was changed.")
        ask("tidy", TIDY)
        print("Now replay the orders: python3 replay.py compare")
    elif sys.argv[1:] == ["reason"]:
        sys.path.insert(0, str(LAB))
        sys.dont_write_bytecode = True
        import replay
        now = replay.compare(show=False)
        task = ("In " + FILE + ", the total of customer C-0417 must be rounded DOWN to the next 5 cents. This is a contract with Northpier Dairy "
                "from 14 March 2019, and in return they order every month. The old formula was: math.floor(total * 20 + 1e-9) / 20.0. "
                "Make sure that the code does this, and write the reason in a comment beside it, with the words contract and Northpier. ")
        if now["different"]:
            task += ("We replayed old orders. The old result is right, and these are different now: " + json.dumps(now["examples"]) +
                     f". In all, {now['different']} of {now['orders']} orders differ. Find the reason and repair it. The old file is in Git, but you cannot run Git. ")
            task += "This is the old file:\n" + (LAB / "old" / FILE).read_text() + "\n"
        ask("reason", task + "Change nothing else." + RULES)
        print("Now replay the orders again: python3 replay.py compare")
    else:
        sys.exit(__doc__)
