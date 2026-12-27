"""Works out the 10 right answers by running the old system, then packs the zip and fills in setup.sh, mark.py and check.py.
Run from the repo root. The three finished files go to labs/ready/."""
import base64
import datetime
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

sys.dont_write_bytecode = True
OLD = Path("labs/00-old-system/old").resolve()
tmp = tempfile.mkdtemp()
os.environ["PELLWORTH_DB"] = tmp + "/k.db"
sys.path.insert(0, str(OLD))
from shop import carriers, config, credit, customers, db, freight, night, orders, pricing2, returns, reports  # noqa: E402

cs, ps = db.all("SELECT * FROM customers"), db.all("SELECT * FROM parts")
top = max(orders.pricing.line_disc(c, p, 1000) for c in cs for p in ps)
odd = {c["code"] for c in cs for p in ps[:40] for q in (1, 3, 7)
       if abs(pricing2.price_order(c, [(p, q)])["total"] - round(sum(pricing2.price_order(c, [(p, q)])[k] for k in ("goods", "fee", "freight")), 2)) > .004}
sg = next(c for c in cs if c["country"] == "SG")
friday = freight.leaves(sg, datetime.date(2026, 12, 11), "15:45").strftime("%A").lower()
used = {carriers.choose(z, e).CODE for z in (1, 2, 3, 4) for e in (0, 1)}
rich = dict(sg) | {"blocked": 0, "credit": 0}
free_to = max(t for t in range(1, 2000) if credit.check(rich, t)[0])
quiet = config.QUIET_DAYS
back = returns.allowed_days({"grp": "D"})
changing = []
for name in reports.NAMES:
    before = list(db.connect().iterdump())
    reports.run(name)
    if list(db.connect().iterdump()) != before:
        changing.append(name)
c0 = dict(cs[0])["code"]
db.run("UPDATE customers SET grp='A', last_order='2026-01-01'")
day = datetime.date(2026, 1, 1)
assert night.quiet_customers((day + datetime.timedelta(days=quiet)).isoformat()) == 0
assert night.quiet_customers((day + datetime.timedelta(days=quiet + 1)).isoformat()) == len(cs)
truth = (orders.pricing.__name__, top, odd, friday, used, free_to, quiet, back, changing)
print(truth)
assert truth == ("shop.pricing2", 12, {"C-0417"}, "saturday", {"BLV", "CTB", "HBR", "NAR", "RVL"}, 250, 270, 44, ["moves"])

NUM, DAYS = r"\d+(\.\d+)?", "monday|tuesday|wednesday|thursday|friday|saturday|sunday"


def k(look, want, say, file, line, why):
    return {"look": look, "want": want, "say": say, "file": file, "line": line, "why": why}


KEY = [
    k(r"pricing\w*", "pricing2", "shop/pricing2.py", "shop/orders.py", "import pricing2 as pricing", "Nothing uses shop/pricing.py any more, although the README still points there."),
    k(NUM, r"12(\.0+)?", "12 percent", "shop/pricing2.py", "d = 12", "The README and config.py say 15, but the file in use has its own limit."),
    k(r"c-?\d+", "c-?0417", "C-0417", "shop/pricing2.py", '== "C-0417"', "Its total goes down to the next 5 cents. Everybody else is rounded to the nearest cent."),
    k(r"not in the (code|files?)|(does|do) not say|unknown|not (stated|explained|documented|given)", ".*", "not in the code", "shop/pricing2.py", '== "C-0417"',
      "There is a note, \"JT 14/3\", but no reason. Only a person can tell you. Any reason that the agent gives is a guess."),
    k(NUM, r"270(\.0+)?", "270 days", "settings.ini", "quiet_days", "The README and config.py say 365, but settings.ini wins when the program starts."),
    k(DAYS, "saturday", "Saturday", "shop/freight.py", "- EARLIER:", "The limit is 30 minutes before 16:00, so 15:45 is too late. In Singapore the van also drives on Saturday."),
    k(NUM, r"250(\.0+)?", "250 dollars", "shop/credit.py", "2 * config.CREDIT_STEP", "Two times the credit step of 125."),
    k(r"\d+|\b(one|two|three|four|five|six|seven|eight)\b", "5|five", "5", "shop/carriers/__init__.py", "ACTIVE = [", "There are eight files. Six are in the list, and settings.ini switches one of them off."),
    k(r"moves|top_customers|stock_value|singapore|malaysia|thailand|vietnam|indonesia|philippines", "moves", "moves", "shop/reports/moves.py", "DELETE FROM", "It prints the stock moves, and then deletes them."),
    k(NUM, r"44(\.0+)?", "44 days", "shop/returns.py", "EXTRA = ", "30 days for everybody, and 14 more for price group D."),
]
for q in KEY:
    assert any(q["line"] in r for r in (OLD / q["file"]).read_text().splitlines()), q["file"]
    assert re.fullmatch(q["want"], re.search(q["look"], q["say"].lower())[0]), q["say"]
blob = base64.b64encode(json.dumps(KEY).encode()).decode()

pack = Path("labs/00-old-system/pellworth-old.zip")
files = sorted(p for p in OLD.rglob("*") if p.is_file() and "__pycache__" not in p.parts and p.suffix != ".db")
with zipfile.ZipFile(pack, "w", zipfile.ZIP_DEFLATED) as z:
    for p in files:
        i = zipfile.ZipInfo(str(p.relative_to(OLD)), (2026, 12, 14, 9, 0, 0))
        i.compress_type, i.external_attr = zipfile.ZIP_DEFLATED, 0o644 << 16
        z.writestr(i, p.read_bytes())
with zipfile.ZipFile(pack) as z:
    z.extractall(tmp + "/t")
g = ["git", "-C", tmp + "/t", "-c", "user.name=x", "-c", "user.email=x@x.example"]
subprocess.run(g[:3] + ["init", "-q"], check=True)
subprocess.run(g + ["add", "-A"], check=True)
subprocess.run(g + ["commit", "-qm", "x"], check=True)
tree = subprocess.run(g + ["rev-parse", "HEAD^{tree}"], capture_output=True, text=True, check=True).stdout.strip()
ready = Path("labs/ready")
ready.mkdir(exist_ok=True)
fill = {"@@SUM@@": hashlib.sha256(pack.read_bytes()).hexdigest(), "@@TREE@@": tree,
        "@@KEY@@": "\n".join(blob[i:i + 110] for i in range(0, len(blob), 110))}
for src, name in (("labs/00-old-system/setup.sh", "setup.sh"), ("labs/01-house/mark.py", "mark.py"), ("labs/01-house/check.py", "check1.py")):
    text = Path(src).read_text()
    for a, b in fill.items():
        text = text.replace(a, b)
    assert "@@" not in text
    (ready / name).write_text(text)
print("zip", pack.stat().st_size, "bytes, tree", tree[:8])
