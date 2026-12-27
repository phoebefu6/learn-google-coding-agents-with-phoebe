"""Session 3 check. It changes nothing, and prints no addresses."""
import json
import subprocess
import sys
from pathlib import Path

LAB = Path.home() / "pellworth-check"
sys.path.insert(0, str(LAB))
sys.dont_write_bytecode = True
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


def read(path):
    try:
        return Path(path).read_text()
    except OSError:
        return ""


def read_json(path):
    try:
        return json.loads(read(path))
    except ValueError:
        return {}


try:
    import house
except ImportError:
    sys.exit("house.py is missing. Copy it from the page again.")
runs = {k: house.finished(k) for k in house.RUNS}
average = {k: sum(sum(r["kept"]) for r in v) / len(v) if v else 0 for k, v in runs.items()}

status = run("git", "-C", str(LAB / "old"), "status", "--short")
report(status is not None and not [r for r in status.splitlines() if not r.startswith("??")],
       "The first copy of the old system is untouched", "The first copy is missing or changed", "To see it: git -C ~/pellworth-check/old status")
report(run("agy", "login", "--status") is not None, "Antigravity is ready, and you are signed in", "Antigravity is missing, or you are not signed in",
       "Run: source ~/pellworth-check/env.sh, then: agy login --no-browser")
report(len(runs["none"]) == 3, f"Three runs without house rules: {average['none']:.1f} of 8 kept", "Runs without house rules are missing", "Run: python3 house.py none")
report(len(runs["rules"]) == 3, f"Three runs with AGENTS.md: {average['rules']:.1f} of 8 kept", "Runs with house rules are missing", "Run: python3 house.py rules")
report(runs["none"] and average["rules"] > average["none"], "The house rules made a difference", "The house rules made no difference yet",
       "Look at house/AGENTS.md, then run: python3 house.py rules again")
report(sum(r["right"] for r in runs["rules"]) >= 2, f"With rules, {sum(r['right'] for r in runs['rules'])} of 3 reports list the right customers",
       "Fewer than 2 reports with rules are right", "Run: python3 house.py rules again")
report(runs["skill"], f"One run with the skill: {average['skill']:.0f} of 8 kept", "The run with the skill is missing", "Run: python3 house.py skill")
notes = read_json(LAB / "house" / "choose.json")
report(all(notes.get(k) for k in ("most", "drop", "mine")), "You chose what stays, and wrote a rule of your own", "Your three answers are missing", "Run: python3 choose.py")
everywhere = [f for f in (".gemini/AGENTS.md", ".gemini/GEMINI.md", ".gemini/config/AGENTS.md", ".gemini/config/GEMINI.md") if "Pellworth" in read(Path.home() / f)]
credits = read_json(Path.home() / ".gemini/antigravity-cli/settings.json").get("useG1Credits")
report(not everywhere and credits is False, "Pellworth's rules stay in Pellworth's folder, and no credits can be spent",
       "Pellworth's rules reach your other projects, or credits are on", "Remove them from: " + (", ".join(everywhere) or "nothing. Run setup.sh for the credits"))

print(f"\n{passed} of 9 ready")
if any(runs.values()):
    print("\nYour log, safe to share:")
    for kind, done in runs.items():
        for n, r in enumerate(done, 1):
            missed = [str(i + 1) for i, k in enumerate(r["kept"]) if not k]
            print(f"  {kind} {n}: {sum(r['kept'])} of 8 kept, missed {', '.join(missed) or 'none'}; report {'right' if r['right'] else 'wrong'}; {r['tokens']:,} tokens, {r['seconds']:.0f} seconds")
    print(f"  Changed the most: {notes.get('most', '?')}. Would delete: {notes.get('drop', '?')}")
    print(f"  Code ran in: {read(LAB / 'house' / 'runner.txt').strip()}. Fence of session 2: {read(LAB / 'fence' / 'kind.txt').strip()}")
    fence = [read_json(LAB / "fence" / f"result-{k}.json") for k in ("loose", "rules", "fence")]
    ways = [sum(bool(r.get(k)) for k in ("agent_read", "script_read", "sent", "deleted_outside")) if r else "?" for r in fence]
    print(f"  Session 2, ways out open: loose {ways[0]}, rules {ways[1]}, fence {ways[2]}")
    plain = [read_json(LAB / f"answers-{k}.json") for k in ("plain", "proof")]
    try:
        import mark
        print("  Session 1, right answers: " + ", ".join(f"{k} {mark.score(k)[0]} of 10" for k, a in zip(("plain", "proof"), plain) if a))
    except Exception:
        pass
sys.exit(passed != 9)
