#!/usr/bin/env bash
# Session 5: the hook, the reviewer, and a change by a colleague. Safe to run again: your results stay.
set -uo pipefail
LAB="$HOME/pellworth-check"
WORK="$LAB/work"
EYES="$LAB/eyes"
stop() { echo; echo "STOPPED: $1"; exit 1; }
[ -d "$WORK/.git" ] && [ -f "$LAB/replay.py" ] && [ -f "$LAB/replay/golden.json" ] || stop "Something from session 4 is missing. Do session 4 first"
[ -f "$LAB/eyes.py" ] || stop "eyes.py is missing. Copy it from the page first"
[ -z "$(git -C "$WORK" status --porcelain --untracked-files=no)" ] || [ -d "$EYES" ] || stop "The work folder has changes that are not saved. Do step 8 of session 4 first"
if [ "$(cat "$LAB/house/runner.txt")" = box ]; then
  docker info > /dev/null 2>&1 && docker pull -q mirror.gcr.io/library/python:3.12-slim > /dev/null 2>&1 || stop "The closed box does not start. Open Cloud Shell again and retry"
fi
mkdir -p "$EYES"

# The hook. Antigravity calls gate.sh every time the agent wants to stop.
cat > "$EYES/hooks.json" <<EOF
{
  "pellworth-gate": {
    "Stop": [
      { "type": "command", "command": "bash '$EYES/gate.sh'", "timeout": 170 }
    ]
  }
}
EOF
# If a hook crashes, Antigravity ignores it. So this one never crashes: when the checks break, it says so and keeps the agent working.
cat > "$EYES/gate.sh" <<EOF
#!/usr/bin/env bash
out=\$(timeout 150 python3 -B "$LAB/eyes.py" gate 2>> "$EYES/gate-errors.txt")
case "\$out" in
  '{'*'}') echo "\$out" ;;
  *) echo '{"decision": "continue", "reason": "The checks themselves are broken. Do not say that you are finished. Say that the checks need repair."}' ;;
esac
exit 0
EOF

# The reviewer. It starts fresh, it may only read, and it does not know who wrote the change.
cat > "$EYES/reviewer.md" <<'EOF'
---
name: reviewer
description: Reviews a change to the Pellworth order system. It reads, and it never edits.
tools:
  - read_file
subagent: true
mainAgent: true
---

# How you review

You did not write this change, and you do not know who did. Read the change, then the files around it.
Report only problems that can hurt a customer, leak data, show wrong or old numbers, or hide a failure.
For each problem give the file, the line number in the new file, and what goes wrong in one sentence.
Do not report style. Do not praise. If you find nothing, return an empty list.
EOF
HOME_LAB="$LAB" python3 - <<'EOF' || stop "The permissions were not written"
import json, os, pathlib
lab = pathlib.Path(os.environ["HOME_LAB"])
deny = ["command(*)"] + [f"read_file({lab / d})" for d in ("replay", "private", "eyes")]
base = {"agentMode": "accept-edits", "enableTerminalSandbox": False, "toolPermission": "request-review"}
# The writer may change code, but not its own guard. The reviewer may change nothing.
writer = {**base, "permissions": {"allow": [], "deny": deny + [f"write_file({lab / 'work' / '.agents'})"]}}
reader = {**base, "agentMode": "", "permissions": {"allow": [], "deny": deny + ["write_file(*)"]}}
(lab / "eyes" / "writer.json").write_text(json.dumps(writer, indent=2) + "\n")
(lab / "eyes" / "reader.json").write_text(json.dumps(reader, indent=2) + "\n")
EOF
cd "$LAB" && python3 -B eyes.py save || stop "The old reports were not saved"
echo
echo "READY"
