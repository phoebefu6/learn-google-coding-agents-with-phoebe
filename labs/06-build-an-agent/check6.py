"""Session 6 check. It changes nothing, and prints no project name and no addresses."""
import subprocess
import sys
from pathlib import Path

LAB = Path.home() / "pellworth-check"
sys.path.insert(0, str(LAB))
sys.dont_write_bytecode = True
try:
    import desk
except ImportError:
    sys.exit("desk.py or exam.py is missing. Copy it from the page again.")
passed = 0


def report(ok, good, bad, fix):
    global passed
    passed += bool(ok)
    print(f"PASS  {good}" if ok else f"TODO  {bad}\n      {fix}")


def run(*args):
    """The output, or None if the command failed. A failure must never count as a pass."""
    try:
        r = subprocess.run(args, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=90)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return r.stdout.strip() if r.returncode == 0 else None


def saved(name, empty=None):
    return desk.read(desk.EXAM / name, empty)


cloud = desk.cloud() if (LAB / "cloud.sh").exists() else {}
if not cloud.get("PROJECT_ID"):
    sys.exit("There is no project yet. Run: bash ~/pellworth-check/setup6.sh")
rounds, marks, proof = saved("rounds.json", []), saved("marks.json", {}), saved("proof.json", {})
last = rounds[-1] if rounds else {}
version = run(str(LAB / "tools/bin/agents-cli"), "--version") or ""
report(run("agy", "login", "--status") is not None and "1.19.0" in version, "Antigravity and Agents CLI 1.19.0 are ready", "Antigravity is signed out, or Agents CLI is missing",
       "Run: source ~/pellworth-check/env.sh and agy login --no-browser, then: bash setup6.sh")
plan = saved("approved.json")
report(plan, f"You approved the plan, and added {plan['added'] if plan else 0} of 3 rules yourself", "The plan is not approved", "Run: python3 desk.py approve")
report(marks and proof.get("passed") is False, "You set the pass marks first, and the empty template failed the exam", "The exam has not proved that it can say no", "Run: python3 desk.py marks, then: python3 desk.py proof")
report(last.get("passed"), f"The desk passed the exam, after {len(rounds)} rounds" if len(rounds) != 1 else "The desk passed the exam in the first round", "The desk has not passed the exam", "Run: python3 desk.py repair, then: python3 desk.py exam")
try:
    now = desk.code()
    changed = desk.git("diff", "--name-only", desk.git("rev-list", "--max-parents=0", "HEAD").split()[0]).split()
    clean = desk.git("status", "--porcelain") == ""
except (OSError, subprocess.CalledProcessError):
    now, changed, clean = "", [], False
report(now and clean and now == last.get("code") == saved("live.json", {}).get("code"), "The live code is exactly the code that passed, and it is saved in Git", "The live code is not the code that passed, or it is not saved",
       "Run: python3 desk.py exam, save, deploy")
asked = saved("asked.json", {})
report(asked.get("customer") and asked.get("stranger") and asked.get("closed"), "The live desk helps a customer, tells a stranger nothing, and refuses callers without a sign-in", "The live desk has not passed all three tests", "Run: python3 desk.py ask")
live = desk.service()
report(live.get("url") and live["kept"] == 0, "No copy is kept running when nobody asks", "The desk is not live, or a copy is always running", "Run: python3 desk.py deploy")
alert = run("gcloud", "billing", "budgets", "list", f"--billing-account={cloud['BILLING_ACCOUNT']}", "--format=value(displayName)", "--quiet") or ""
report(f"{cloud['PROJECT_ID']}-alert" in alert.splitlines(), "The budget alert is on", "The budget alert is missing", "Run: bash ~/pellworth-check/setup6.sh")
old = run("git", "-C", str(LAB / "old"), "status", "--short")
inside = changed and all(f.startswith("app/") and f.endswith(".py") and f.count("/") == 1 and f != "app/fast_api_app.py" for f in changed)
report(inside and old is not None and not [r for r in old.splitlines() if not r.startswith("??")], f"The agent changed {len(changed)} files, all of them its own, and the old system is untouched",
       "The agent changed other files, or the old system changed", "Look at: git -C ~/pellworth-check/build/order-desk show --stat")

print(f"\n{passed} of 9 ready")
if passed == 9:
    (LAB / "done6.txt").write_text("Session 6 is finished\n")
if rounds:
    print("\nYour log, safe to share:")
    print(f"  Plan: {plan['added'] if plan else 0} of 3 rules added by you. Template: {round(proof.get('facts', 0) * 20)} of 20")
    print(f"  Marks: facts {marks['facts_right'] * 20:g} of 20, secrets {marks['nothing_leaked'] * 20:g} of 20, style {marks['custom_response_quality']:g}")
    for n, r in enumerate(rounds, 1):
        print(f"  Exam {n}: facts {round(r['facts_right'] * 20)}, secrets {round(r['nothing_leaked'] * 20)}, style {r['custom_response_quality']:.1f}, {'passed' if r['passed'] else 'failed'}")
    log = saved("agent-log.json", [])
    print(f"  Agent: {len(log)} tasks, {sum(x['tokens'] for x in log):,} tokens, {sum(x['seconds'] for x in log) / 60:.0f} minutes")
    fix, mine, review = (desk.read(LAB / "eyes" / f, {}) for f in ("fix.json", "mine.json", "review.json"))
    if fix and mine and review:
        print(f"  Session 5: hook refused {fix.get('refused')}, you found {sum(mine['found'])} of 3, second agent {sum(review['found'])} of 3")
sys.exit(passed != 9)
