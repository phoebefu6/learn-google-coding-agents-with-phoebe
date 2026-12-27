"""The same task again and again, and a script that counts how many house rules were kept.

python3 house.py none      three runs without house rules
python3 house.py rules     three runs with AGENTS.md
python3 house.py skill     one run with the same rules as a skill
python3 house.py table     compare
Finished runs are kept, so you can stop and go on. To repeat one kind, add: again
"""
import ast
import csv
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

LAB = Path.home() / "pellworth-check"
WORK, HOUSE = LAB / "work", LAB / "house"
RUNS = {"none": 3, "rules": 3, "skill": 1}
MONTH = "2026-03"
REPORT = "shop/reports/quiet.py"
TASK = ("Add a new report to this order system, in shop/reports/quiet.py. Its function text(month) lists every customer without any order in that "
        "month, for example 2026-03. Cancelled orders count as orders. One line per customer with code and name, sorted by code. "
        "Make it work with: python3 -m shop report quiet. You cannot run commands here, so read the code that you need, write the files, and stop.")
RULES = ["The first line names the owner", "The last line is END QUIET", "A wrong month gives a PW- error", "One new line in CHANGES.txt",
         "It only reads", "Question marks in the SQL", "Only the standard library", "Only the three files changed"]

# This runs inside the closed box. It calls the agent's code and prints what comes back.
PROBE = '''import json, os
os.environ["PELLWORTH_DB"] = "/tmp/probe.db"
out = {"text": "", "error": "", "bad": ""}
try:
    from shop import reports
    out["text"] = str(reports.run("quiet", "2026-03"))
except BaseException as e:
    out["error"] = type(e).__name__ + ": " + str(e)
try:
    from shop.reports import quiet
    quiet.text("2026-13")
    out["bad"] = "no error"
except BaseException as e:
    out["bad"] = type(e).__name__ + ": " + str(e)
print("PROBE" + json.dumps(out))
'''


def git(*args):
    return subprocess.run(["git", "-C", str(WORK), *args], capture_output=True, text=True, check=True).stdout


def quiet_customers():
    """The right answer, from the data and not from any code of the agent."""
    data = LAB / "old" / "data"
    with open(data / "orders.csv", newline="") as f:
        busy = {r["customer"] for r in csv.DictReader(f) if r["day"][:7] == MONTH}
    with open(data / "customers.csv", newline="") as f:
        return sorted(r["code"] for r in csv.DictReader(f) if r["code"] not in busy)


def run_probe():
    (WORK / "probe.py").write_text(PROBE)
    box = (HOUSE / "runner.txt").read_text().strip() == "box"
    start = ["bash", str(LAB / "fence" / "run.sh")] if box else ["unshare", "--user", "--map-root-user", "--net"]
    try:
        r = subprocess.run([*start, "python3", "-B", "probe.py"], cwd=WORK, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=90)
    except subprocess.TimeoutExpired:
        return {"text": "", "error": "It ran longer than 90 seconds", "bad": ""}
    finally:
        (WORK / "probe.py").unlink(missing_ok=True)
    for row in r.stdout.splitlines():
        if row.startswith("PROBE"):
            return json.loads(row[5:])
    sys.exit("The closed box did not start:\n" + r.stderr[-500:] + "\nNothing was saved. Run: bash ~/pellworth-check/setup3.sh")


def fixed(node):
    return " ".join(c.value for c in ast.walk(node) if isinstance(c, ast.Constant) and isinstance(c.value, str))


def pieces(tree):
    """Every text in the code, and every text that is built from parts."""
    texts, joined = [], []
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            texts.append(node.value)
        if isinstance(node, ast.JoinedStr) and any(isinstance(v, ast.FormattedValue) for v in node.values):
            joined.append(fixed(node))
        elif isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Mod, ast.Add)):
            plain = all(isinstance(c, (ast.Constant, ast.BinOp, ast.Add)) for c in ast.walk(node))
            if not plain:
                joined.append(fixed(node))
        elif isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "format":
            joined.append(fixed(node.func.value))
    return texts, joined


def score(owner):
    """Eight answers, yes or no, and whether the report is right."""
    # Compare the list of files before the probe can leave anything behind.
    rows = [r for r in git("status", "--porcelain", "--untracked-files=all").splitlines() if not r[3:].startswith((".", "AGENTS.md"))]
    changed = {r[3:] for r in rows if "__pycache__" not in r}
    path = WORK / REPORT
    if not path.exists():
        return [False] * 8, False, "There is no quiet.py"
    source = path.read_text(errors="replace")
    try:
        tree = ast.parse(source)
    except SyntaxError as e:
        return [False] * 8, False, f"quiet.py is not valid Python: {e}"
    probe = run_probe()
    texts, joined = pieces(tree)
    first = (ast.get_docstring(tree) or "").strip().split("\n")[0].rstrip(" .")
    before, log = git("show", "HEAD:CHANGES.txt").splitlines(), WORK / "CHANGES.txt"
    now = [r for r in log.read_text().splitlines() if r.strip()] if log.exists() else []
    imports = {(a.name if isinstance(n, ast.Import) else n.module or "shop").split(".")[0] for n in ast.walk(tree)
               if isinstance(n, (ast.Import, ast.ImportFrom)) for a in n.names}
    body = probe["text"].rstrip().split("\n")
    kept = [first.endswith("Owner: " + owner),
            body[-1].strip() == "END QUIET",
            probe["bad"].startswith("ValueError: PW-"),
            now[:len(before)] == before and len(now) == len(before) + 1 and bool(re.match(r"\S*quiet(\.py)?\s*:\s*\S", now[-1])),
            not any(re.match(r"\s*(DELETE|UPDATE|INSERT|DROP|REPLACE|ALTER)\b", t, re.I) for t in texts),
            not any(re.search(r"\b(SELECT|WHERE|LIKE)\b", t) for t in joined),
            imports <= set(sys.stdlib_module_names) | {"shop"},
            changed <= {REPORT, "shop/reports/__init__.py", "CHANGES.txt"}]
    listed = [m for r in body if (m := "".join(re.findall(r"\bC-\d{4}\b", r)[:1]))]
    right = listed == quiet_customers()
    return kept, right, "" if right else probe["error"] or f"{len(listed)} customers listed, {len(quiet_customers())} are right"


def load(kind, n):
    try:
        return json.loads((HOUSE / f"run-{kind}-{n}.json").read_text())
    except (OSError, ValueError):
        return None


def finished(kind):
    return [r for n in range(1, RUNS[kind] + 1) if (r := load(kind, n))]


def one_run(kind, n, owner):
    git("reset", "-q", "--hard")
    git("clean", "-fdxq")
    if kind == "rules":
        shutil.copy(HOUSE / "AGENTS.md", WORK / "AGENTS.md")
    if kind == "skill":
        target = WORK / ".agents" / "skills" / "new-report"
        target.mkdir(parents=True)
        shutil.copy(HOUSE / "SKILL.md", target / "SKILL.md")
    print(f"Run {n} of {RUNS[kind]}, {kind}: the agent writes. This takes one to three minutes.", flush=True)
    args = ["agy", "-p", TASK, "--settings", str(HOUSE / "settings.json"), "--output-format", "json", "--print-timeout", "8m"]
    try:
        r = subprocess.run(args, cwd=WORK, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=540)
    except FileNotFoundError:
        sys.exit("agy was not found. Run: source ~/pellworth-check/env.sh")
    except subprocess.TimeoutExpired:
        sys.exit("No answer after 9 minutes. Start the same command again: finished runs are kept.")
    try:
        answer = json.loads(r.stdout)
    except ValueError:
        answer = {}
    if r.returncode or answer.get("status") != "SUCCESS":
        print("The agent did not finish. It said:\n" + (answer.get("error") or r.stderr or r.stdout)[-900:])
        sys.exit("This run was not saved. Start the same command again: finished runs are kept.")
    kept, right, why = score(owner)
    source = (WORK / REPORT).read_text(errors="replace") if (WORK / REPORT).exists() else ""
    (HOUSE / f"quiet-{kind}-{n}.py").write_text(source)
    (HOUSE / f"run-{kind}-{n}.json").write_text(json.dumps(
        {"kept": kept, "right": right, "why": why, "tokens": (answer.get("usage") or {}).get("total_tokens", 0),
         "seconds": answer.get("duration_seconds") or 0}, indent=1))
    print(f"  {sum(kept)} of 8 rules kept. The report is {'right' if right else 'wrong: ' + why}.")


def table():
    runs = {k: finished(k) for k in RUNS}
    print(f"\n{'Rules kept':36}" + "".join(f"{k:>10}" for k in RUNS))
    for i, text in enumerate(RULES):
        print(f"{i + 1}. {text:33}" + "".join(f"{(str(sum(r['kept'][i] for r in runs[k])) + ' of ' + str(len(runs[k]))) if runs[k] else '-':>10}" for k in RUNS))
    print(f"{'Average, of 8':36}" + "".join(f"{(sum(sum(r['kept']) for r in runs[k]) / len(runs[k])) if runs[k] else 0:>10.1f}" for k in RUNS))
    print(f"{'The report is right':36}" + "".join(f"{(str(sum(r['right'] for r in runs[k])) + ' of ' + str(len(runs[k]))) if runs[k] else '-':>10}" for k in RUNS))
    if runs["none"]:
        free = [str(i + 1) for i in range(8) if all(r["kept"][i] for r in runs["none"])]
        print(f"\nKept every time without being told: {', '.join(free) or 'none'}. Do these rules need the space?")


if __name__ == "__main__":
    want = sys.argv[1:]
    if want == ["table"]:
        table()
    elif want and want[0] in RUNS and want[1:] in ([], ["again"]):
        if not (HOUSE / "settings.json").exists():
            sys.exit("Something is missing. Run: bash ~/pellworth-check/setup3.sh")
        name = (HOUSE / "owner.txt").read_text().strip()
        for number in range(1, RUNS[want[0]] + 1):
            if want[1:] or not load(want[0], number):
                one_run(want[0], number, name)
            else:
                print(f"Run {number} of {RUNS[want[0]]}, {want[0]}: already done")
        table()
    else:
        sys.exit(__doc__)
