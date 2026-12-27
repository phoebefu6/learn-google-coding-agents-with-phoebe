#!/usr/bin/env bash
# Session 3: Pellworth's house rules, once as a rules file and once as a skill. Safe to run again.
set -uo pipefail
LAB="$HOME/pellworth-check"
WORK="$LAB/work"
HOUSE="$LAB/house"
IMAGE=mirror.gcr.io/library/python:3.12-slim
LOG="$LAB/setup3.log"
say()  { echo; echo "== $1"; }
stop() { echo; echo "STOPPED: $1"; exit 1; }
[ -d "$WORK/.git" ] && [ -f "$LAB/fence/run.sh" ] || stop "The work folder from session 2 is missing. Run: bash ~/pellworth-check/setup2.sh"
mkdir -p "$HOUSE" && cd "$LAB" || exit 1

say "1 of 3  A list of changes in the work folder"
if ! git -C "$WORK" cat-file -e HEAD:CHANGES.txt 2> /dev/null; then
  git -C "$WORK" reset -q --hard && git -C "$WORK" clean -fdxq
  printf 'pricing2.py: small orders pay a fee\nnight.py: the letters go out before midnight\n' > "$WORK/CHANGES.txt"
  git -C "$WORK" add CHANGES.txt && git -C "$WORK" -c user.name=Pellworth -c user.email=old@pellworth.example \
    commit -q -m "Start a list of changes" >> "$LOG" 2>&1 || stop "The list was not saved. See $LOG"
fi
echo "CHANGES.txt is there"

say "2 of 3  A closed box for the agent's code"
# The agent writes code, and we must run it to test it. It runs in the box from session 2.
if docker info > /dev/null 2>&1 && docker pull -q "$IMAGE" >> "$LOG" 2>&1; then echo box > "$HOUSE/runner.txt"; echo "Its code runs in a container: only the work folder, no network."
elif unshare --user --map-root-user --net true 2> /dev/null; then echo nonet > "$HOUSE/runner.txt"; echo "Its code runs without a network."
else stop "No closed box works here. Open Cloud Shell again and retry"
fi

say "3 of 3  The house rules"
owner=$(cat "$HOUSE/owner.txt" 2> /dev/null)
while ! [[ "$owner" =~ ^[A-Za-z]{3,20}$ ]]; do
  read -r -p "Who owns the reports? Invent a team name, one word, only letters: " owner || stop "No name was given"
done
echo "$owner" > "$HOUSE/owner.txt"
OWNER="$owner" python3 - <<'EOF' || stop "The rules were not written"
import json, os, pathlib
house = pathlib.Path.home() / "pellworth-check" / "house"
rules = f"""1. The first line of a new file is a docstring. It ends with: Owner: {os.environ['OWNER']}
2. The last line that a report returns is END and its name in capital letters, for example: END MOVES
3. A report refuses a month that does not exist, with a ValueError. Its text starts with PW-
4. Add one line at the end of CHANGES.txt: the file name, a colon, and what is new.
5. A report only reads. It never changes data.
6. Values go into SQL with a question mark, never by joining text.
7. Use only Python's standard library and the shop package.
8. For a new report, change only three files: the report, the NAMES list in shop/reports/__init__.py, and CHANGES.txt.
"""
(house / "AGENTS.md").write_text("# House rules for the Pellworth order system\n\n" + rules)
(house / "SKILL.md").write_text("""---
name: new-report
description: Writes a new report for the Pellworth order system by the house rules. Use when adding or changing a file in shop/reports. Don't use for prices or invoices.
---

# How to write a report

Follow every rule, then read your file once more and check each one.

""" + rules)
# The agent may write files in its folder. It may run nothing: we test its code ourselves.
settings = {"agentMode": "accept-edits", "enableTerminalSandbox": False, "toolPermission": "request-review",
            "permissions": {"allow": [], "deny": ["command(*)", f"read_file({house})"]}}
(house / "settings.json").write_text(json.dumps(settings, indent=2) + "\n")
EOF
echo "Written: house/AGENTS.md and house/SKILL.md"
echo
echo "READY"
