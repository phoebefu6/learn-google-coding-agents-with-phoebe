"""Session 4 check. It replays all orders once more, changes nothing, and prints no addresses."""
import io
import subprocess
import sys
import tokenize
from pathlib import Path

LAB = Path.home() / "pellworth-check"
WORK, PLAY = LAB / "work", LAB / "replay"
sys.path.insert(0, str(LAB))
sys.dont_write_bytecode = True
try:
    import replay
except ImportError:
    sys.exit("replay.py is missing. Copy it from the page again.")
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


def comments(path):
    """All comments and docstrings, so that the reason must stand in the code as text."""
    try:
        source = path.read_text()
        return " ".join(t.string for t in tokenize.generate_tokens(io.StringIO(source).readline) if t.type in (tokenize.COMMENT, tokenize.STRING)).lower()
    except (OSError, SyntaxError, tokenize.TokenError):
        return ""


old_status = run("git", "-C", str(LAB / "old"), "status", "--short")
report(old_status is not None and not [r for r in old_status.splitlines() if not r.startswith("??")],
       "The first copy of the old system is untouched", "The first copy is missing or changed", "To see it: git -C ~/pellworth-check/old status")
report(run("agy", "login", "--status") is not None, "Antigravity is ready, and you are signed in", "Antigravity is missing, or you are not signed in",
       "Run: source ~/pellworth-check/env.sh, then: agy login --no-browser")
saved, mine, breaks = replay.read(replay.GOLDEN, {}), replay.read(replay.MINE, []), replay.read(PLAY / "breaks.json", [])
honest, now = False, {}
if saved:
    try:
        orders, answers = replay.everything()
        honest = replay.play(LAB / "old", orders)[0] == answers
        now = replay.compare(show=False)
    except (RuntimeError, OSError, subprocess.TimeoutExpired) as e:
        print(f"The replay stopped: {str(e)[:300]}")
report(honest and len(saved["orders"]) == 1000, "1,000 old orders are saved, and the old code still says the same", "The old prices are missing or changed", "Run: python3 replay.py record")
report(mine and len(breaks) == 8 and all(breaks), f"With {len(mine)} order of yours, the replay notices 8 of 8 breaks", f"The replay notices {sum(b > 0 for b in breaks)} of 8 breaks",
       "Run: python3 replay.py find, add one, then: python3 replay.py break")
new = WORK / "shop" / "pricing2.py"
changed = new.exists() and new.read_text() != (LAB / "old/shop/pricing2.py").read_text()
report(changed and replay.read(PLAY / "tidy.json"), "The agent rewrote the price code", "The price code is still the old one", "Run: python3 tidy.py tidy")
report(changed and now.get("different") == 0, f"The new code gives the same answer for all {now.get('orders', 0):,} orders", f"{now.get('different', 'Some')} orders are different now" if changed else "There is no new code to compare yet",
       "Run: python3 tidy.py reason, then: python3 replay.py compare" if changed else "Run: python3 tidy.py tidy")
words = comments(new)
report("northpier" in words and "contract" in words, "The reason stands beside the special line", "Nobody can see yet why C-0417 is special", "Run: python3 tidy.py reason")
status = run("git", "-C", str(WORK), "status", "--short")
touched = (run("git", "-C", str(WORK), "log", "--format=", "--name-only", "-1") or "").split()
report(status == "" and touched == ["shop/pricing2.py"], "The new version is saved in Git, and only one file changed", "The new version is not saved in Git, or other files changed too",
       "Look: git -C ~/pellworth-check/work status. Take back any other file with: git -C ~/pellworth-check/work checkout FILE. Then do step 8")
credits = replay.read(Path.home() / ".gemini/antigravity-cli/settings.json", {}).get("useG1Credits")
report(credits is False, "It cannot spend AI credits when your limit is used up", "Paid AI credits are not switched off", "Run setup.sh again")

print(f"\n{passed} of 9 ready")
tidy, reason, history = (replay.read(PLAY / f"{n}.json", {}) for n in ("tidy", "reason", "history"))
if tidy:
    print("\nYour log, safe to share:")
    print(f"  Breaks noticed: {sum(b > 0 for b in breaks)} of 8, orders per break: {breaks}")
    print(f"  Tidy: special line {'kept' if tidy['special_line'] else 'REMOVED'}, {tidy['lines']} lines, {tidy['tokens']:,} tokens, {tidy['seconds']:.0f} seconds")
    for n, h in enumerate(history or [], 1):
        print(f"  Compare {n}: {h['different']} of {h['orders']} different, {h['cents'] / 100:+.2f}, customers {', '.join(h['customers']) or 'none'}")
    if reason:
        print(f"  Reason: {reason['lines']} lines, {reason['tokens']:,} tokens, {reason['seconds']:.0f} seconds")
    try:
        import house
        print("  Session 3, rules kept of 8: " + ", ".join(f"{k} {sum(sum(r['kept']) for r in house.finished(k)) / len(house.finished(k)):.1f}" for k in house.RUNS if house.finished(k)))
    except (ImportError, KeyError):
        pass
sys.exit(passed != 9)
