"""Session 5 check. It runs all checks once more, changes nothing, and prints no addresses."""
import subprocess
import sys
from pathlib import Path

LAB = Path.home() / "pellworth-check"
sys.path.insert(0, str(LAB))
sys.dont_write_bytecode = True
try:
    import eyes
    import replay
except ImportError:
    sys.exit("eyes.py or replay.py is missing. Copy it from the page again.")
passed = 0


def report(ok, good, bad, fix):
    global passed
    passed += bool(ok)
    print(f"PASS  {good}" if ok else f"TODO  {bad}\n      {fix}")


def run(*args):
    """The output, or None if the command failed. A failure must never count as a pass."""
    try:
        r = subprocess.run(args, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=60)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return r.stdout.rstrip() if r.returncode == 0 else None


report(run("agy", "login", "--status") is not None, "Antigravity is ready, and you are signed in", "Antigravity is missing, or you are not signed in",
       "Run: source ~/pellworth-check/env.sh, then: agy login --no-browser")
report('"continue"' in eyes.read("hook-test.json", {}).get("answer", ""), "The hook refused the old code", "You have not tested the hook on the old code", "Run: python3 eyes.py hook, before step 4")
fix = eyes.read("fix.json", {})
report(fix.get("calls") and fix.get("passed"), f"The hook was called {fix.get('calls')} times, and refused {fix.get('refused')} times", "The hook has not let the agent finish yet", "Run: python3 eyes.py fix")
try:
    result = eyes.checks()
except (OSError, TypeError, SystemExit) as e:
    result = [("The checks run", False, str(e)[:200])]
bad = [f"{n}: {why[:150]}" for n, ok, why in result if not ok]
report(not bad and len(result) == 7, "All 7 checks pass, with the one that you learned from the review", "Checks: " + ("; ".join(bad) or "the new one is missing"),
       "Run: python3 eyes.py learn" if not bad else "Run: python3 eyes.py fix")
status = run("git", "-C", str(LAB / "work"), "status", "--short")
touched = set((run("git", "-C", str(LAB / "work"), "log", "--format=", "--name-only", "-1") or "").split())
report(status == "" and touched and touched <= {eyes.REPORT, eyes.PARTS}, "The change is saved in Git, with only these files", "The change is not saved in Git, or other files are in it", "Do step 5 again")
mine, review = eyes.read("mine.json"), eyes.read("review.json")
report(mine and review and mine["time"] < review["time"], "You read Wei's change before the second agent did", "You have not read Wei's change first", "Run: python3 eyes.py wei, then: python3 eyes.py review")
report(review, f"The second agent found {sum(review['found']) if review else 0} of 3 planted problems", "The second agent has not reviewed yet", "Run: python3 eyes.py review")
report(eyes.read("note.json"), "Your review note has three sentences", "Your review note is missing", "Run: python3 eyes.py note")
old_status = run("git", "-C", str(LAB / "old"), "status", "--short")
everywhere = "pellworth-gate" in (run("cat", str(Path.home() / ".gemini/config/hooks.json")) or "")
credits = replay.read(Path.home() / ".gemini/antigravity-cli/settings.json", {}).get("useG1Credits")
report(old_status is not None and not [r for r in old_status.splitlines() if not r.startswith("??")] and not everywhere and credits is False,
       "The first copy is untouched, the hook stays in Pellworth's folder, and no credits can be spent", "The first copy changed, the hook is active everywhere, or credits are on",
       "Look at: git -C ~/pellworth-check/old status, and ~/.gemini/config/hooks.json")

print(f"\n{passed} of 9 ready")
if fix:
    print("\nYour log, safe to share:")
    print(f"  Fix: hook called {fix['calls']}, refused {fix['refused']}, {fix['tokens']:,} tokens, {fix['seconds']:.0f} seconds")
    if mine and review:
        print(f"  Wei's change: you {sum(mine['found'])} of 3 with {len(mine['points'])} lines, agent {sum(review['found'])} of 3 with {len(review['problems'])} points, {review['tokens']:,} tokens, {review['seconds']:.0f} seconds")
        print("  Agent missed: " + (", ".join(str(i + 1) for i, f in enumerate(review["found"]) if not f) or "none"))
    tidy, history = replay.read(replay.PLAY / "tidy.json", {}), replay.read(replay.PLAY / "history.json", [])
    if tidy and history:
        print(f"  Session 4: special line {'kept' if tidy['special_line'] else 'REMOVED'}, compares: {', '.join(str(h['different']) for h in history)} different")
sys.exit(passed != 9)
