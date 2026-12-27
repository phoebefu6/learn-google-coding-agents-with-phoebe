"""Three notes for yourself: your data setting, the line nobody may touch, and what the map got wrong."""
import json
import sys
from pathlib import Path

LAB = Path.home() / "pellworth-check"

setting = input("Enable Telemetry in /config: is it on or off now? ").strip().lower()
if setting not in ("on", "off"):
    sys.exit("Type on or off. Nothing was saved")
where = input("The one line that nobody may touch. File and line, for example shop/util.py 20: ").strip().replace(":", " ").split()
try:
    text = (LAB / "old" / where[0]).read_text().splitlines()[int(where[1]) - 1].strip()
except (OSError, IndexError, ValueError):
    sys.exit("That line does not exist. Nothing was saved")
print(f"  {text}")
why = input("Why not? One sentence: ").strip()
wrong = input("One thing in map.md that is wrong, missing, or too sure: ").strip()
if len(why) < 10 or len(wrong) < 10:
    sys.exit("Please write a full sentence for both. Nothing was saved")
(LAB / "notes.json").write_text(json.dumps(
    {"telemetry": setting, "file": where[0], "line": int(where[1]), "text": text, "why": why, "map": wrong}, indent=1))
print("Saved in notes.json")
