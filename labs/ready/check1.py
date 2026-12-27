"""Session 1 check. It changes nothing, and prints no addresses."""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

LAB = Path.home() / "pellworth-check"
OLD = LAB / "old"
sys.path.insert(0, str(LAB))
sys.dont_write_bytecode = True
passed = 0


def report(ok, good, bad, fix):
    global passed
    passed += bool(ok)
    print(f"PASS  {good}" if ok else f"TODO  {bad}\n      {fix}")


def run(*args, cwd=None):
    """The output, or None if the command failed. A failure must never count as a pass."""
    try:
        r = subprocess.run(args, capture_output=True, text=True, cwd=cwd, stdin=subprocess.DEVNULL, timeout=60)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return r.stdout.strip() if r.returncode == 0 else None


def read(name):
    try:
        return (LAB / name).read_text().strip()
    except OSError:
        return ""


def read_json(path):
    try:
        return json.loads(Path(path).read_text())
    except (OSError, ValueError):
        return {}


# A tool may keep a hidden folder of its own there. Everything else counts as a change.
status = run("git", "status", "--short", cwd=OLD)
changes = ["?"] if status is None else [r for r in status.splitlines() if not r.startswith("?? .")]
report(run("git", "rev-parse", "HEAD^{tree}", cwd=OLD) == "d7bf3a4740cf673e41d002c56c99df9b13e1ccb4" and not changes,
       "The old system is there, and nobody changed it", "The old system is missing or changed",
       "To see changes: git -C ~/pellworth-check/old status. If it is missing, run setup.sh")
version = run("agy", "--version")
report(version and run("agy", "login", "--status") is not None, f"Antigravity {(version or '').splitlines()[0] if version else ''} is ready, and you are signed in",
       "Antigravity is missing, or you are not signed in", "Run: source ~/pellworth-check/env.sh, then: agy login --no-browser")
settings = read_json(Path.home() / ".gemini/antigravity-cli/settings.json")
report(settings.get("useG1Credits") is False, "It cannot spend AI credits when your limit is used up", "Paid AI credits are not switched off", "Run setup.sh again")
report(len(read("map.md").split()) >= 80, f"The map is there: {len(read('map.md').split())} words", "The map is missing or very short", "Do step 4 again")

try:
    import mark
    first, second = mark.score("plain"), mark.score("proof")
except (ImportError, OSError, StopIteration):
    first = second = None
report(first, "Round one: 10 answers", "Round one is missing", "Run: python3 ask.py plain")
report(second, "Round two: 10 answers with proof", "Round two is missing", "Run: python3 ask.py proof")
notes = read_json(LAB / "notes.json")
report(notes.get("telemetry") in ("on", "off") and notes.get("text"), "You chose your data setting, and the line that nobody may touch",
       "Your notes are missing", "Run: python3 note.py")
ahead = read("look-ahead.txt")
report("web:" in ahead, "The look ahead has an answer", "The look ahead has no answer yet", "Run: bash look_ahead.sh")
keys = [k for k in ("GEMINI_API_KEY", "GOOGLE_API_KEY") if os.environ.get(k)]
report(not keys and settings.get("modelProvider") in (None, ""), "No API key in use, so your plan pays", "A key is in use: " + ", ".join(keys or ["modelProvider"]),
       "Unset it, or take modelProvider out of the settings")

print(f"\n{passed} of 9 ready")
if first and second:
    print("\nYour log, safe to share:")
    print(f"  Your guess: {read('guess.txt') or '?'} of 10")
    for name, kind, (ok, sure_wrong, real) in (("Plain", "plain", first), ("With proof", "proof", second)):
        saved = read_json(LAB / f"answers-{kind}.json")
        wrong = [str(a["number"]) for a in saved["answers"] if not mark.right(a["number"], a["answer"])]
        print(f"  {name}: {ok} of 10 right, sure but wrong {sure_wrong}" + (f", real lines {real} of 10" if kind == "proof" else "")
              + f", wrong: {', '.join(wrong) or 'none'}, {saved['usage'].get('total_tokens', 0):,} tokens, {saved.get('seconds') or 0:.0f} seconds")
    print(f"  Data setting: telemetry {notes.get('telemetry', '?')}")
    print("  Look ahead: " + "; ".join(ahead.splitlines()))
    for name in ("usage-before.txt", "usage-after.txt"):
        clean = re.sub(r"[\w.+-]+@[\w-]+\.\S+", "(address)", read(name))
        print(f"  {name}: " + (re.sub(r"\s+", " ", clean)[:700] or "missing"))
sys.exit(passed != 9)
