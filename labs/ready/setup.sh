#!/usr/bin/env bash
# Puts Pellworth's old order system in your home folder and installs Antigravity's command-line version.
# Safe to run again: it skips whatever is already there. It needs no Google Cloud project and costs nothing.
set -uo pipefail
LAB="$HOME/pellworth-check"
OLD="$LAB/old"
LOG="$LAB/setup.log"
ZIP_SUM=8d28afa08e1feb5038b217817d1ca000e612b9de4b9f158a65d45031ca69e373
ZIP_URL=https://phoebefu6.github.io/learn-google-coding-agents-with-phoebe/labs/00-old-system/pellworth-old.zip
mkdir -p "$LAB" && cd "$LAB" || exit 1

say()  { echo; echo "== $1"; }
stop() { echo; echo "STOPPED: $1"; echo "Fix that, then run this script again. Details are in $LOG"; exit 1; }
sum_of() { python3 -c 'import hashlib, sys; print(hashlib.sha256(open(sys.argv[1], "rb").read()).hexdigest())' "$1" 2>> "$LOG"; }

say "1 of 4  Room in your home folder"
free=$(df -Pm "$HOME" | awk 'NR==2 {print $4}')
echo "$free MB are free"
if [ "$free" -lt 700 ]; then
  echo "This lab needs about 700. Your biggest folders:"
  du -sm "$HOME"/* "$HOME"/.[!.]* 2>/dev/null | sort -rn | head -5
  stop "Make some room first"
fi

say "2 of 4  The old order system"
if [ ! -d "$OLD/.git" ]; then
  # A file that you uploaded comes first. Otherwise it comes from the course website.
  if [ -f "$HOME/pellworth-old.zip" ]; then cp "$HOME/pellworth-old.zip" old.zip
  else curl -fsSL "$ZIP_URL" -o old.zip 2>> "$LOG" || stop "pellworth-old.zip is not in your home folder, and it could not be downloaded"
  fi
  [ "$(sum_of old.zip)" = "$ZIP_SUM" ] || stop "pellworth-old.zip is not the file that this lab expects. Upload it again"
  rm -rf "$LAB/unpack" && mkdir "$LAB/unpack" && python3 -m zipfile -e old.zip "$LAB/unpack" 2>> "$LOG" || stop "The file could not be unpacked"
  [ ! -e "$OLD" ] || stop "There is already a folder $OLD that this script did not finish. Move it away"
  mv "$LAB/unpack" "$OLD"
  # A first commit, so that every later change is easy to see.
  git -C "$OLD" init -q >> "$LOG" 2>&1 && git -C "$OLD" add -A \
    && git -C "$OLD" -c user.name=Pellworth -c user.email=old@pellworth.example commit -q -m "The old system, as we found it" >> "$LOG" 2>&1 \
    || stop "The first commit was not made"
fi
price=$(cd "$OLD" && PELLWORTH_DB="$LAB/try.db" PYTHONDONTWRITEBYTECODE=1 python3 -m shop price C-0100 PW-2203 8 2>> "$LOG" | tail -1)
rm -f "$LAB/try.db"
[[ "$price" == TOTAL* ]] || stop "The old system does not start"
echo "It runs: $(find "$OLD/shop" -name '*.py' | wc -l | tr -d ' ') Python files, $(find "$OLD/shop" -name '*.py' -exec cat {} + | wc -l | tr -d ' ') lines"

say "3 of 4  Antigravity"
export PATH="$HOME/.local/bin:$PATH"
if ! command -v agy > /dev/null; then
  curl -fsSL https://antigravity.google/cli/install.sh -o install-agy.sh 2>> "$LOG" || stop "Google's installer could not be downloaded"
  bash install-agy.sh 2>&1 | tee -a "$LOG"
fi
version=$(agy --version 2>> "$LOG" | head -1)
[ -n "$version" ] || stop "Antigravity does not start"
echo "Antigravity $version"

say "4 of 4  No paid extras"
python3 - <<'EOF' || stop "Your Antigravity settings could not be read"
import json, pathlib
f = pathlib.Path.home() / ".gemini/antigravity-cli/settings.json"
f.parent.mkdir(parents=True, exist_ok=True)
s = json.loads(f.read_text()) if f.exists() and f.read_text().strip() else {}
s["useG1Credits"] = False
f.write_text(json.dumps(s, indent=2) + "\n")
print("When your plan's limit is used up, Antigravity waits. It does not spend AI credits.")
EOF

cat > env.sh <<'EOF'
export PATH="$HOME/.local/bin:$PATH"
export PYTHONDONTWRITEBYTECODE=1
EOF
echo
echo "READY. In this terminal, now run: source ~/pellworth-check/env.sh"
