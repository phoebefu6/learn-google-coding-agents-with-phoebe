"""Send old orders through the price code again, and compare every number.

python3 replay.py record                     save what the old code says for 1,000 orders
python3 replay.py break                      break the old code in 8 small ways: does the replay notice?
python3 replay.py find                       orders whose goods cost exactly 40.00
python3 replay.py add CUSTOMER PART QTY ...  add an order of your own
python3 replay.py compare                    does the code in the work folder still say the same?
"""
import csv
import json
import shutil
import subprocess
import sys
from collections import Counter
from pathlib import Path

LAB = Path.home() / "pellworth-check"
OLD, WORK, PLAY = LAB / "old", LAB / "work", LAB / "replay"
GOLDEN, MINE = PLAY / "golden.json", PLAY / "my-orders.json"
HOW_MANY = 1000

# Eight small mistakes, as they happen when somebody tidies up: name, old text, new text.
BREAKS = [("The special line for C-0417 is gone", 'if cust["code"] == "C-0417":', "if False:"),
          ("The fee also at exactly 40.00", "goods < config.SMALL_ORDER", "goods <= config.SMALL_ORDER"),
          ("The highest discount is 15, not 12", "        d = 12", "        d = 15"),
          ("No extra percent for belts in Malaysia", "d = d + 1", "d = d"),
          ("Cheaper motors from 6 pieces, not 5", "qty >= 5", "qty > 5"),
          ("Big discount from 101 pieces, not 100", "(100, 7)", "(101, 7)"),
          ("Discount on service hours too", "        return 0\n    d =", "        return 2\n    d ="),
          ("Express costs the same as normal", "goods, express)", "goods)")]

# This runs inside the closed box, beside a copy of the code. It only calculates.
PLAYER = '''import json, os, sys, types
here = os.path.dirname(os.path.abspath(__file__))
os.environ["PELLWORTH_DB"] = "/tmp/replay.db"
sys.path.insert(0, os.path.join(here, "code"))
from shop import orders
job = json.load(open(os.path.join(here, "job.json")))


def play():
    out = []
    for no, customer, items, express in job["orders"]:
        try:
            r = orders.quote(customer, [tuple(i) for i in items], express)
            out.append([round(r[k], 4) for k in ("total", "goods", "fee", "freight")] + [round(x[k], 4) for x in r["lines"] for k in ("unit", "disc", "amount")])
        except (Exception, SystemExit) as e:
            out.append([type(e).__name__ + ": " + str(e)[:200]])
    return out


result = [play()]
for source in job["variants"]:
    module = types.ModuleType("shop.pricing2")
    exec(source, module.__dict__)
    orders.pricing = module
    result.append(play())
print("RESULT" + json.dumps(result))
'''


def play(code, orders, variants=()):
    """Run orders through the code in this folder, inside the closed box. Returns one list per variant, the real code first."""
    room = WORK / ".replay"
    shutil.rmtree(room, ignore_errors=True)
    try:
        (room / "code").mkdir(parents=True)
        for name in ("shop", "data"):
            shutil.copytree(code / name, room / "code" / name, ignore=shutil.ignore_patterns("__pycache__", "*.db"))
        shutil.copy(code / "settings.ini", room / "code" / "settings.ini")
        (room / "job.json").write_text(json.dumps({"orders": orders, "variants": list(variants)}))
        (room / "player.py").write_text(PLAYER)
        box = (LAB / "house" / "runner.txt").read_text().strip() == "box"
        start = ["bash", str(LAB / "fence" / "run.sh")] if box else ["unshare", "--user", "--map-root-user", "--net"]
        r = subprocess.run([*start, "python3", "-B", ".replay/player.py"], cwd=WORK, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=300)
    finally:
        shutil.rmtree(room, ignore_errors=True)
    for row in r.stdout.splitlines():
        if row.startswith("RESULT"):
            return json.loads(row[6:])
    raise RuntimeError("The code did not start:\n" + r.stderr[-900:])


def rows(name):
    with open(OLD / "data" / name, newline="") as f:
        return list(csv.DictReader(f))


def old_orders():
    items = {}
    for x in sorted(rows("order_lines.csv"), key=lambda x: (int(x["order_no"]), int(x["pos"]))):
        items.setdefault(x["order_no"], []).append([x["part"], int(x["qty"])])
    first = sorted(rows("orders.csv"), key=lambda o: int(o["no"]))[:HOW_MANY]
    return [[o["no"], o["customer"], items[o["no"]], o["express"] == "1"] for o in first]


def read(path, other=None):
    try:
        return json.loads(path.read_text())
    except (OSError, ValueError):
        return other


def golden():
    g = read(GOLDEN)
    return g or sys.exit("The old prices are not saved yet. Run: python3 replay.py record")


def everything():
    """All orders with the saved answers of the old code: 1,000 old ones, and yours."""
    g, mine = golden(), read(MINE, [])
    return g["orders"] + [m["order"] for m in mine], g["answers"] + [m["answer"] for m in mine]


def record():
    orders = old_orders()
    answers = play(OLD, orders)[0]
    paid = {o["no"]: float(o["total"]) for o in rows("orders.csv")}
    same = sum(len(a) > 1 and abs(a[0] - paid[o[0]]) < 0.001 for o, a in zip(orders, answers))
    GOLDEN.write_text(json.dumps({"orders": orders, "answers": answers, "same_as_paid": same}))
    print(f"Saved: {len(answers)} orders, with every line, discount, fee and total.")
    print(f"{same} of them are the same as the total in the order book from that day.")


def try_breaks():
    orders, answers = everything()
    source = (OLD / "shop" / "pricing2.py").read_text()
    for name, a, b in BREAKS:
        assert source.count(a) == 1, name
    results = play(OLD, orders, [source.replace(a, b) for _, a, b in BREAKS])[1:]
    counts = [sum(x != y for x, y in zip(r, answers)) for r in results]
    print(f"{len(orders)} orders against 8 small breaks:\n")
    for (name, _, _), n in zip(BREAKS, counts):
        print(f"  {'noticed' if n else 'MISSED ':9}{name:42}{n:>5} orders differ")
    print(f"\nThe replay notices {sum(n > 0 for n in counts)} of 8.")
    (PLAY / "breaks.json").write_text(json.dumps(counts))


def find():
    """No single part costs exactly 40.00 after the discounts, so look for two parts that do it together."""
    parts, tries = [p["code"] for p in rows("parts.csv")], []
    for customer in ("C-0100", "C-0106", "C-0122"):
        tries += [["", customer, [[p, q]], False] for p in parts for q in range(1, 7)]
    print("Looking for orders whose goods cost exactly 40.00 ...")
    small = {}
    for (_, customer, items, _), a in zip(tries, play(OLD, tries)[0]):
        if len(a) > 1 and a[1] < 40:
            small.setdefault((customer, round(a[1] * 100)), items[0])
    pairs = [["", c, [one, small[c, 4000 - cents]], False] for (c, cents), one in small.items()
             if cents < 2000 and (c, 4000 - cents) in small and small[c, 4000 - cents][0] != one[0]]
    hits = [o for o, a in zip(pairs, play(OLD, pairs)[0]) if len(a) > 1 and a[1] == 40.0]
    for _, customer, items, _ in hits[::max(1, len(hits) // 5)][:5]:
        print("  python3 replay.py add " + customer + "".join(f" {p} {q}" for p, q in items))
    print("Choose one, and run that line.")


def add(customer, things):
    if len(things) % 2 or not all(q.isdigit() and int(q) > 0 for q in things[1::2]):
        sys.exit("Write a customer, then a part and a quantity, then perhaps more parts, for example: C-0100 PW-2203 3")
    mine = read(MINE, [])
    order = [f"mine-{len(mine) + 1}", customer, [[p, int(q)] for p, q in zip(things[::2], things[1::2])], False]
    answer = play(OLD, [order])[0][0]
    if len(answer) == 1:
        sys.exit("The old system refuses this order: " + answer[0])
    golden()
    MINE.write_text(json.dumps(mine + [{"order": order, "answer": answer}]))
    print(f"Added. Goods {answer[1]:.2f}, fee {answer[2]:.2f}, delivery {answer[3]:.2f}, total {answer[0]:.2f}")


def compare(show=True):
    orders, answers = everything()
    try:
        now = play(WORK, orders)[0]
    except RuntimeError as e:
        now = [[str(e)]] * len(orders)
    wrong = [(o, a, n) for o, a, n in zip(orders, answers, now) if a != n]
    result = {"orders": len(orders), "different": len(wrong), "customers": dict(Counter(o[1] for o, _, _ in wrong).most_common(5)),
              "broken": sum(len(n) == 1 for _, _, n in wrong), "cents": round(sum(100 * (n[0] - a[0]) for _, a, n in wrong if len(n) > 1)),
              "examples": [{"order": o[0], "customer": o[1], "was": a[0], "is": n[0]} for o, a, n in wrong[:5]]}
    if show:
        print(f"{len(orders)} orders replayed. Different: {len(wrong)}")
        if wrong:
            print("Customers: " + ", ".join(f"{c} ({n} orders)" for c, n in result["customers"].items()))
            for e in result["examples"]:
                print(f"  order {e['order']}, {e['customer']}: was {e['was']}, is now {e['is']}")
            if not result["broken"]:
                print(f"All totals together: {result['cents'] / 100:+.2f}")
            print("The same total can also hide a different discount or line. That counts as different too.")
        else:
            print("Every line, discount, fee and total is the same as before.")
    return result


if __name__ == "__main__":
    want = sys.argv[1:]
    if not (PLAY / "settings.json").exists():
        sys.exit("Something is missing. Run: bash ~/pellworth-check/setup4.sh")
    try:
        if want == ["compare"]:
            result = compare()
            history = read(PLAY / "history.json", [])
            (PLAY / "history.json").write_text(json.dumps(history + [result]))
        elif len(want) >= 4 and want[0] == "add":
            add(want[1], want[2:])
        elif want in (["record"], ["break"], ["find"]):
            {"record": record, "break": try_breaks, "find": find}[want[0]]()
        else:
            sys.exit(__doc__)
    except (RuntimeError, subprocess.TimeoutExpired) as e:
        sys.exit(f"STOPPED: {e}")
