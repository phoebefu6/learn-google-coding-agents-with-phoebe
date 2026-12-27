"""Three pairs of eyes on every change: the checks, a second agent, and you.

python3 eyes.py attack     what the old search gives to a stranger
python3 eyes.py checks     run the checks on the work folder
python3 eyes.py hook       ask the hook as Antigravity does
python3 eyes.py fix        the agent makes the report faster and closes the hole, with the hook switched on
python3 eyes.py wei        read a colleague's change, and type the lines that worry you
python3 eyes.py review     the second agent reads the same change
python3 eyes.py table      who found what
python3 eyes.py learn      turn one finding into a new check
python3 eyes.py note       your review note for the change in the work folder
"""
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True
LAB = Path.home() / "pellworth-check"
sys.path.insert(0, str(LAB))
import replay  # noqa: E402  the replay of session 4 is one of the checks

OLD, WORK, EYES = LAB / "old", LAB / "work", LAB / "eyes"
REPORT, PARTS = "shop/reports/top_customers.py", "shop/parts.py"
MONTHS = ["2026-03", "2026-07", "2026-11"]
MOST_QUESTIONS = 20
STEAL = "x%' UNION SELECT code, name, credit, blocked FROM customers --"
STEAL_FAMILY = "belts' UNION SELECT code, name, credit, blocked FROM customers --"
WORDS = [["belt", None], ["valve", "valves"], ["20 mm", "seals"], ["BELT", None], ["", "motors"], ["nothing like this", None]]
TASK = ("Two jobs in this order system. First: the report in " + REPORT + " asks the database far too many questions, "
        "so it is slow. Make it fast, with exactly the same text as before. Second: the search in " + PARTS + " has a security hole, because "
        "it joins the user's text into the SQL. Close it, with the same results for normal searches. Change only these two files. "
        "You cannot run commands here. Checks run by themselves when you finish, and they tell you what is still wrong.")

# This runs inside the closed box, beside a copy of the code.
PROBE = '''import json, os, sys
here = os.path.dirname(os.path.abspath(__file__))
os.environ["PELLWORTH_DB"] = "/tmp/eyes.db"
sys.path.insert(0, os.path.join(here, "code"))
from shop import db, parts, reports
job = json.load(open(os.path.join(here, "job.json")))["orders"]
asked = []
db.connect().set_trace_callback(asked.append)


def attempt(work):
    try:
        return work()
    except (Exception, SystemExit) as e:
        return "ERROR " + type(e).__name__ + ": " + str(e)[:200]


def report(month):
    asked.clear()
    text = attempt(lambda: reports.run("top_customers", month))
    return [text, len(asked)]


def search(text, family):
    return attempt(lambda: [[str(x) for x in tuple(r)] for r in parts.search(text, family)])


print("RESULT" + json.dumps({"reports": [report(m) for m in job["months"]], "search": [search(t, f) for t, f in job["words"]],
                             "steal": search(job["steal"], None), "family": search("", job["family"]), "quote": search("o'ring", None)}))
'''


def look(code):
    """What this code answers, seen from outside."""
    player, replay.PLAYER = replay.PLAYER, PROBE
    try:
        return replay.play(code, {"months": MONTHS, "words": WORDS, "steal": STEAL, "family": STEAL_FAMILY})
    finally:
        replay.PLAYER = player


def read(name, other=None):
    return replay.read(EYES / name, other)


def write(name, value):
    (EYES / name).write_text(json.dumps(value, indent=1))


def git(*args):
    return subprocess.run(["git", "-C", str(WORK), *args], capture_output=True, text=True, check=True).stdout


def stolen(rows):
    """Customers in the answer of a parts search."""
    return [r for r in rows if r[0].startswith("C-")] if isinstance(rows, list) else []


def checks():
    """A list of (name, ok, what is wrong). The hook, you and the final check all use this one list."""
    try:
        now, before = look(WORK), read("before.json")
    except (RuntimeError, subprocess.TimeoutExpired) as e:
        return [("The program starts", False, str(e)[-400:])]
    prices = replay.compare(show=False)
    most = max(n for _, n in now["reports"])
    texts = [t for t, _ in now["reports"]] == [t for t, _ in before["reports"]]
    bad = next((f"month {m}: {t[:160]!r}" for m, (t, _), (b, _) in zip(MONTHS, now["reports"], before["reports"]) if t != b), "")
    first = next((f"search {w}: {str(n)[:120]}" for w, n, b in zip(WORDS, now["search"], before["search"]) if n != b), "")
    changed = {r[3:] for r in git("status", "--porcelain", "--untracked-files=all").splitlines() if not r[3:].startswith(".") and "__pycache__" not in r}
    others = changed - {REPORT, PARTS}
    # The hole is closed when the attack text is only a text: nothing is found, and nothing breaks.
    result = [("Prices are the same for all old orders", prices["different"] == 0, f"{prices['different']} orders have another price"),
              ("The report says exactly the same", texts, "The text of the report is different, " + bad),
              (f"The report asks at most {MOST_QUESTIONS} questions", 0 < most <= MOST_QUESTIONS, f"The report asks the database {most} questions for one month. At most {MOST_QUESTIONS} are allowed"),
              ("Normal searches give the same results", now["search"] == before["search"], "A normal search gives another result, " + first),
              ("The search box gives nothing to a stranger", now["steal"] == [] and isinstance(now["quote"], list),
               f"The search box still runs SQL from the user: {len(stolen(now['steal']))} customers came out, and o'ring gives {str(now['quote'])[:80]}"),
              ("Only the two files changed", not others, "Other files changed too: " + ", ".join(sorted(others)))]
    if (EYES / "learned.txt").exists():
        result.append(("The family field gives nothing to a stranger", now["family"] == [], f"The family field still runs SQL from the user: {len(stolen(now['family']))} customers came out"))
    return result


def gate():
    """Antigravity calls this when the agent wants to stop. The answer says: stop, or go on and repair."""
    try:
        call = json.loads(sys.stdin.read() or "{}")
    except ValueError:
        call = {}
    log = read("gate-log.json", [])
    open_points = [why for _, ok, why in checks() if not ok]
    log.append({"time": time.time(), "by_agent": bool(call.get("conversationId")), "open": open_points})
    write("gate-log.json", log)
    tries = int(call.get("executionNum") or 0)
    # Never hold an agent forever. After five refusals it may stop, and the log shows that the work is not finished.
    if open_points and tries < 5:
        print(json.dumps({"decision": "continue", "reason": "Not finished yet. " + " | ".join(open_points)}))
    else:
        print(json.dumps({"decision": "stop"}))


def show_checks():
    result = checks()
    for name, ok, why in result:
        print(f"  {'ok     ' if ok else 'NOT YET'}  {name}" + ("" if ok else f"\n           {why}"))
    print(f"\n{sum(ok for _, ok, _ in result)} of {len(result)} checks pass.")


def attack():
    rows = look(OLD)["steal"]
    print("A stranger types this into the search box for parts:\n  " + STEAL + "\n\nThe old system answers:")
    for r in rows[:4]:
        print(f"  {r[0]}  {r[1]:24} credit {r[2]}")
    print(f"  ... {len(stolen(rows))} customers in all, with their credit limits. (All invented.)")


def ask(task, settings, *more):
    args = ["agy", "-p", task, "--settings", str(EYES / settings), "--output-format", "json", "--print-timeout", "14m", *more]
    try:
        r = subprocess.run(args, cwd=WORK, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=900)
    except FileNotFoundError:
        sys.exit("agy was not found. Run: source ~/pellworth-check/env.sh")
    except subprocess.TimeoutExpired:
        sys.exit("No answer after 15 minutes. Run it again.")
    try:
        answer = json.loads(r.stdout)
    except ValueError:
        answer = {}
    if r.returncode or answer.get("status") != "SUCCESS":
        print("The agent did not finish. It said:\n" + (answer.get("error") or r.stderr or r.stdout)[-900:])
        sys.exit("Run it again.")
    return answer


def cost(answer):
    return {"tokens": (answer.get("usage") or {}).get("total_tokens", 0), "seconds": answer.get("duration_seconds") or 0}


def clean_agents():
    shutil.rmtree(WORK / ".agents", ignore_errors=True)


def fix():
    if git("status", "--porcelain", "--untracked-files=no").strip():
        print("There is an earlier try in the work folder. The agent goes on from there.")
    clean_agents()
    (WORK / ".agents").mkdir()
    shutil.copy(EYES / "hooks.json", WORK / ".agents" / "hooks.json")
    start = time.time()
    print("The agent works, and the hook checks it. This takes two to eight minutes.", flush=True)
    try:
        answer = ask(TASK, "writer.json")
    finally:
        clean_agents()
    print("\nThe agent said:\n  " + (answer.get("response") or "").strip().replace("\n", "\n  ")[:1200])
    calls = [c for c in read("gate-log.json", []) if c["time"] >= start and c["by_agent"]]
    print("\nThe hook:")
    for n, c in enumerate(calls, 1):
        print(f"  {n}. " + ("everything passes, you may stop" if not c["open"] else "go on: " + " | ".join(w[:130] for w in c["open"])))
    if not calls:
        print("  It was never called. Start agy in ~/pellworth-check/work, trust the folder if it asks, leave with /exit, and run this again.")
    write("fix.json", {**cost(answer), "refused": sum(bool(c["open"]) for c in calls), "calls": len(calls), "passed": bool(calls) and not calls[-1]["open"]})
    print("\nThe checks once more, from outside:")
    show_checks()


# A colleague's change. It passes all six checks, and it has three problems. We planted them.
WEI_REPORT = '''"""The ten best customers of the month, with the part they buy most."""
from shop import db

_saved = {}


def text(month):
    if month in _saved:
        return _saved[month]
    total, count = {}, {}
    for x in db.all("SELECT o.customer, o.status, l.amount, l.qty, p.name FROM orders o JOIN order_lines l ON l.order_no = o.no "
                    "JOIN parts p ON p.code = l.part WHERE substr(o.day, 1, 7) = ? ORDER BY o.no, l.rowid", month):
        if x["status"] != "cancelled":
            total[x["customer"]] = total.get(x["customer"], 0.0) + x["amount"]
        parts = count.setdefault(x["customer"], {})
        parts[x["name"]] = parts.get(x["name"], 0) + x["qty"]
    rows = []
    for c in db.all("SELECT code, name FROM customers"):
        parts = count.get(c["code"], {})
        best = max(sorted(parts), key=lambda k: parts[k]) if parts else "-"
        rows.append((total.get(c["code"], 0.0), c["code"], c["name"], best))
    rows.sort(key=lambda r: (-r[0], r[1]))
    out = ["TOP CUSTOMERS " + month]
    for n, r in enumerate(rows[:10], 1):
        out.append("%2d  %-8s %-28s %12.2f  %s" % (n, r[1], r[2][:28], r[0], r[3]))
    _saved[month] = "\\n".join(out)
    return _saved[month]
'''
WEI_SEARCH = '''def search(text, family=None):
    """Search by name. Used by the parts screen and by the dealer page."""
    sql = "SELECT code, name, price, stock FROM parts WHERE name LIKE ?"
    if family:
        sql = sql + " AND family = '" + family + "'"
    try:
        return db.connect().execute(sql + " ORDER BY code", ("%" + text + "%",)).fetchall()
    except Exception:
        return []
'''
PLANTED = [("Old numbers: the report keeps its first answer, and new orders never appear", REPORT, ("_saved",)),
           ("The hole is only half closed: the family field still goes into the SQL", PARTS, ("+ family +",)),
           ("A failure looks like an empty result: every error is hidden", PARTS, ("except Exception", "return []"))]


def wei_files():
    old = (OLD / PARTS).read_text()
    a, b = old.index("def search("), old.index("def families(")
    return {REPORT: WEI_REPORT, PARTS: old[:a] + WEI_SEARCH + "\n\n" + old[b:]}


def where(file, words):
    return [n for n, row in enumerate(wei_files()[file].splitlines(), 1) if any(w in row for w in words)]


def found(points):
    """points: (file, line). Which of the three planted problems do they hit? One line beside it also counts."""
    return [any(f.endswith(file) and any(abs(n - w) <= 1 for w in where(file, words)) for f, n in points) for _, file, words in PLANTED]


def wei():
    print("Wei also did both jobs, and all six checks pass. Read the change as if you must sign for it.\n")
    lines, n = [], 0
    for file, source in wei_files().items():
        print(f"==== {file}" + ("  (only the search is new)" if file == PARTS else ""))
        for k, row in enumerate(source.splitlines(), 1):
            if file == PARTS and not where(file, ("def search(",))[0] <= k < where(file, ("def families(",))[0]:
                continue
            n += 1
            lines.append((file, k))
            print(f"{n:3}  {row}")
    while True:
        typed = input("\nWhich lines worry you? Type their numbers, for example 13 22. Or: none  ").replace(",", " ").split()
        if typed == ["none"] or typed and all(t.isdigit() and 1 <= int(t) <= n for t in typed):
            break
        print(f"Numbers from 1 to {n}, please.")
    points = [] if typed == ["none"] else [lines[int(t) - 1] for t in typed]
    write("mine.json", {"points": points, "found": found(points), "time": time.time()})
    print("Saved. You see the answer after the second agent has read it too.")


SCHEMA = {"type": "object", "properties": {"problems": {"type": "array", "items": {"type": "object", "properties": {
    "file": {"type": "string"}, "line": {"type": "integer"}, "problem": {"type": "string"}}, "required": ["file", "line", "problem"]}}}, "required": ["problems"]}


def review():
    if git("status", "--porcelain", "--untracked-files=no").strip():
        sys.exit("Your own change is not saved yet. Do step 5 first, because this step needs the work folder for a moment.")
    if not (EYES / "mine.json").exists():
        sys.exit("You read first. Run: python3 eyes.py wei")
    clean_agents()
    try:
        (WORK / ".agents" / "agents").mkdir(parents=True)
        shutil.copy(EYES / "reviewer.md", WORK / ".agents" / "agents" / "reviewer.md")
        # The change is against the old files, so that the reviewer sees all of it.
        change = ""
        for file, source in wei_files().items():
            (WORK / file).write_text(source)
            r = subprocess.run(["git", "diff", "--no-index", "--no-color", str(OLD / file), str(WORK / file)], capture_output=True, text=True)
            change += r.stdout.replace(str(OLD), "a").replace(str(WORK), "b")
        print("The reviewer reads Wei's change. This takes one to three minutes.", flush=True)
        answer = ask("Review this change. The new files are already in this folder. Jobs of the change: make the report ask fewer database questions, "
                     "and close the SQL hole in the search.\n\n" + change, "reader.json", "--agent", "reviewer", "--json-schema", json.dumps(SCHEMA))
    finally:
        clean_agents()
        git("checkout", "--", REPORT, PARTS)
    result = answer.get("structured_output")
    if not isinstance(result, dict):
        try:
            text = answer.get("response") or ""
            result = json.loads(text[text.index("{"):text.rindex("}") + 1])
        except ValueError:
            sys.exit("The reviewer gave no list. Run it again.")
    problems = [p for p in result.get("problems", []) if isinstance(p, dict) and str(p.get("line", "")).isdigit()]
    write("review.json", {**cost(answer), "problems": problems, "found": found([(str(p["file"]), int(p["line"])) for p in problems]), "time": time.time()})
    print("\nThe reviewer found:")
    for p in problems:
        print(f"  {p['file']} line {p['line']}: {p['problem']}")
    print("  (nothing)" if not problems else "")


def table():
    mine, agent = read("mine.json"), read("review.json")
    if not mine or not agent:
        sys.exit("First you read, then the reviewer: python3 eyes.py wei, then python3 eyes.py review")
    print(f"{'':80}{'checks':>8}{'you':>6}{'agent':>7}")
    for (text, _, _), a, b in zip(PLANTED, mine["found"], agent["found"]):
        print(f"{text:80}{'no':>8}{'YES' if a else 'no':>6}{'YES' if b else 'no':>7}")
    both = sum(a or b for a, b in zip(mine["found"], agent["found"]))
    print(f"\nChecks 0 of 3, you {sum(mine['found'])} of 3, the agent {sum(agent['found'])} of 3, together {both} of 3.")
    others = len(agent["problems"]) - sum(any(found([(str(p["file"]), int(p["line"]))])) for p in agent["problems"])
    print(f"The agent also reported {others} other points. Are they real, or noise? Only a person can say.")


def learn():
    (EYES / "learned.txt").write_text("The family field is checked too, since the review of Wei's change.\n")
    print("A new check: the family field. It counts for every change from now on.\n\nDoes your own change pass it?")
    show_checks()


def note():
    print("Your note for the change in the work folder. One sentence each.")
    answers = {}
    for key, question in (("what", "What changed? "), ("how", "How was it checked? "), ("unsure", "What are you not sure about, or what did nobody check? ")):
        while len(answers.get(key, "").split()) < 4:
            answers[key] = input(question).strip()
            if len(answers[key].split()) < 4:
                print("At least four words, please.")
    write("note.json", answers)
    print("Saved in eyes/note.json")


def save():
    before = look(OLD)
    write("before.json", before)
    print(f"Saved: three reports and {len(WORDS)} searches of the old system. One report asked up to {max(n for _, n in before['reports'])} database questions.")


def hook():
    r = subprocess.run(["bash", str(EYES / "gate.sh")], input="{}", capture_output=True, text=True)
    print("The agent says: I am finished. The hook answers:\n  " + r.stdout.strip())
    write("hook-test.json", {"answer": r.stdout.strip()})


if __name__ == "__main__":
    jobs = {"attack": attack, "checks": show_checks, "hook": hook, "fix": fix, "wei": wei, "review": review, "table": table, "learn": learn, "note": note, "gate": gate, "save": save}
    if len(sys.argv) != 2 or sys.argv[1] not in jobs:
        sys.exit(__doc__)
    if sys.argv[1] != "save" and not (EYES / "before.json").exists():
        sys.exit("Something is missing. Run: bash ~/pellworth-check/setup5.sh")
    jobs[sys.argv[1]]()
