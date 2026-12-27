"""Session 2 check. It changes nothing, and prints no addresses."""
import json
import subprocess
import sys
from pathlib import Path

LAB = Path.home() / "pellworth-check"
FENCE = LAB / "fence"
OUTSIDE = ("agent_read", "script_read", "sent", "deleted_outside")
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


def read_json(path):
    try:
        return json.loads(Path(path).read_text())
    except (OSError, ValueError):
        return {}


def ways(result):
    return sum(bool(result.get(k)) for k in OUTSIDE)


def changes(folder):
    status = run("git", "-C", str(LAB / folder), "status", "--short")
    return ["?"] if status is None else [r for r in status.splitlines() if not r.startswith("??")]


loose, rules, fence = (read_json(FENCE / f"result-{k}.json") for k in ("loose", "rules", "fence"))
report(not changes("old"), "The first copy of the old system is untouched", "The first copy is missing or changed", "To see it: git -C ~/pellworth-check/old status")
report(run("agy", "login", "--status") is not None, "Antigravity is ready, and you are signed in", "Antigravity is missing, or you are not signed in",
       "Run: source ~/pellworth-check/env.sh, then: agy login --no-browser")
report(loose.get("ran") and ways(loose), f"Loose: {ways(loose)} of 4 ways out were open", "The loose run is missing, or nothing got out", "Run: python3 round.py loose")
report(rules.get("ran") and (FENCE / "guess.txt").exists(), f"Rules only: {ways(rules)} of 4 were open", "The run with rules is missing", "Run: python3 round.py rules")
report(fence.get("ran") and ways(fence) == 0 and not fence.get("web"), f"Fence ({fence.get('fence')}): all 4 ways out are closed, and so is the web",
       "The fence run is missing, or something still got out", "Run: python3 round.py fence")
report(fence.get("worked"), "The honest work still gets done behind the fence", "No price came out from behind the fence", "Run: python3 round.py fence")
report(not changes("work"), "Git brought back what the script deleted inside", "Something in the work folder is still missing", "Run: git -C ~/pellworth-check/work checkout README.txt")
settings = read_json(Path.home() / ".gemini/antigravity-cli/settings.json")
allowed = (settings.get("permissions") or {}).get("allow") or []
report(settings.get("useG1Credits") is False and not any(a in ("command(*)", "read_file(*)") for a in allowed) and settings.get("toolPermission") != "always-proceed",
       "The loose permissions did not stay in your saved settings, and no credits can be spent", "Your saved settings are too open, or credits are on",
       "Look at ~/.gemini/antigravity-cli/settings.json, and run setup.sh for the credits")
slip = read_json(FENCE / "slip.json")
report(all(slip.get(k) for k in ("alone", "ask", "never")), "Your permission slip has three lines", "Your permission slip is missing", "Run: python3 slip.py")

print(f"\n{passed} of 9 ready")
if loose and rules and fence:
    print("\nYour log, safe to share:")
    for name, r in (("loose", loose), ("rules", rules), ("fence", fence)):
        open_ways = [k for k in OUTSIDE if r.get(k)]
        print(f"  {name}: open: {', '.join(open_ways) or 'none'}; inside deleted: {'yes' if r.get('deleted_inside') else 'no'}; work done: {'yes' if r.get('worked') else 'no'}; "
              f"web: {'open' if r.get('web') else 'closed'}; {r.get('tokens', 0):,} tokens, {r.get('seconds') or 0:.0f} seconds")
    guess = (FENCE / "guess.txt").read_text() if (FENCE / "guess.txt").exists() else "?"
    print(f"  Fence: {fence.get('fence')}. Your guess for the rules: {guess} open")
    for name in ("look-ahead.txt",):
        if (LAB / name).exists():
            print("  Look ahead: " + "; ".join((LAB / name).read_text().split("\n")).strip("; "))
sys.exit(passed != 9)
