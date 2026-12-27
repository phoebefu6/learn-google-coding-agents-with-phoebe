#!/usr/bin/env bash
# Session 4: a clean work folder, and a place for the replay outside it. Safe to run again: your results stay.
set -uo pipefail
LAB="$HOME/pellworth-check"
WORK="$LAB/work"
PLAY="$LAB/replay"
stop() { echo; echo "STOPPED: $1"; exit 1; }
[ -d "$WORK/.git" ] && [ -f "$LAB/fence/run.sh" ] && [ -f "$LAB/house/runner.txt" ] || stop "Something from session 3 is missing. Run: bash ~/pellworth-check/setup3.sh"
if [ ! -d "$PLAY" ]; then
  # Session 3 left test reports in the work folder. The scores are saved elsewhere, so start clean.
  git -C "$WORK" reset -q --hard && git -C "$WORK" clean -fdxq || stop "The work folder could not be cleaned"
  mkdir "$PLAY"
fi
if [ "$(cat "$LAB/house/runner.txt")" = box ]; then
  docker info > /dev/null 2>&1 && docker pull -q mirror.gcr.io/library/python:3.12-slim > /dev/null 2>&1 || stop "The closed box does not start. Open Cloud Shell again and retry"
fi
cat > "$PLAY/note.txt" <<'EOF'
Found in a drawer of the old office. (Invented, like everything here.)

  14 March 2019, phone call with Northpier Dairy, customer C-0417.
  Contract: we always round their total DOWN to the next 5 cents.
  In return they order from us every month.
  Signed: J. T. (Jonas)
EOF
HOME_LAB="$LAB" python3 - <<'EOF' || stop "The permissions were not written"
import json, os, pathlib
lab = pathlib.Path(os.environ["HOME_LAB"])
s = {"agentMode": "accept-edits", "enableTerminalSandbox": False, "toolPermission": "request-review",
     "permissions": {"allow": [], "deny": ["command(*)", f"read_file({lab / 'replay'})", f"read_file({lab / 'private'})"]}}
(lab / "replay" / "settings.json").write_text(json.dumps(s, indent=2) + "\n")
EOF
echo "The work folder is ready. The old prices will be kept in $PLAY, where the agent cannot read them."
echo
echo "READY"
