"""Which of the 1,000 old orders notice which break? Runs the old price code here and writes the real answer into assets/enough.js."""
import json
import os
import re
import sys
import tempfile
import types
from pathlib import Path

sys.dont_write_bytecode = True
sys.path[:0] = ["labs/04-same-price", "labs/00-old-system/old"]
os.environ["PELLWORTH_DB"] = str(Path(tempfile.mkdtemp()) / "x.db")
import replay
from shop import orders

replay.OLD = Path("labs/00-old-system/old")
source = (replay.OLD / "shop/pricing2.py").read_text()
jobs = replay.old_orders()


def play(text):
    module = types.ModuleType("shop.pricing2")
    exec(text, module.__dict__)
    orders.pricing = module
    return [json.dumps(orders.quote(c, [tuple(i) for i in items], x)) for _, c, items, x in jobs]


base = play(source)
hits = []
for name, a, b in replay.BREAKS:
    assert source.count(a) == 1
    hits.append([name, [i for i, (x, y) in enumerate(zip(play(source.replace(a, b)), base)) if x != y]])
assert [len(h) for _, h in hits] == [14, 0, 164, 57, 8, 101, 40, 111], [len(h) for _, h in hits]
page = Path("assets/enough.js")
text, n = re.subn(r"var HITS = .*;", lambda _: "var HITS = " + json.dumps(hits, separators=(",", ":")) + ";", page.read_text(), count=1)
assert n == 1
page.write_text(text)
print("enough.js:", [len(h) for _, h in hits])
