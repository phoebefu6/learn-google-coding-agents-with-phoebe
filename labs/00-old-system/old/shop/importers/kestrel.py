"""Price list from Kestrel Bearings. They change the file now and then, so look at it first."""
import csv

from shop import db, parts
from shop.util import round_cent

SUPPLIER = "Kestrel Bearings"
SEP = ";"
SKIP = 2
UP = 1.42


def number(text):
    text = text.strip().replace(" ", "")
    text = text.replace(".", "").replace(",", ".")
    return float(text)


def our_code(theirs):
    """Their number is in our name field, in brackets."""
    r = db.one("SELECT code FROM parts WHERE supplier = ? AND name LIKE ?", SUPPLIER, "%(" + theirs.strip() + ")%")
    return r["code"] if r else None


def read(path):
    out = []
    with open(path, newline="", encoding="latin-1") as f:
        for _ in range(SKIP):
            f.readline()
        for n, row in enumerate(csv.DictReader(f, delimiter=SEP), SKIP + 2):
            if not row.get("ART"):
                continue
            try:
                out.append((row["ART"], number(row["PREIS"]), row.get("BEZ", "")))
            except (ValueError, KeyError):
                print("line %d is not clear: %r" % (n, row))
    return out


def new_price(cost):
    """Our price: their price times UP, then up to the next 10 cents."""
    p = cost * UP
    return round_cent(int(p * 10 + 0.999) / 10.0)


def run(path, really=False):
    changed = unknown = 0
    for theirs, cost, text in read(path):
        code = our_code(theirs)
        if code is None:
            unknown = unknown + 1
            print("not ours: %s %s" % (theirs, text))
            continue
        p = parts.get(code)
        price = new_price(cost)
        if abs(price - p["price"]) < 0.005:
            continue
        jump = (price - p["price"]) / p["price"] * 100
        print("%-8s %9.2f -> %9.2f  %+5.1f%%%s" % (code, p["price"], price, jump, "  CHECK THIS" if abs(jump) > 15 else ""))
        changed = changed + 1
        if really:
            parts.set_price(code, price, cost)
    print("%s: %d changed, %d not ours%s" % (SUPPLIER, changed, unknown, "" if really else " (only a trial)"))
    return changed
