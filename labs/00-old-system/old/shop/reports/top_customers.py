"""The ten best customers of the month, with the part they buy most."""
from shop import db


def best_part(code, month):
    count = {}
    for o in db.all("SELECT * FROM orders WHERE customer = ?", code):
        if o["day"][:7] != month:
            continue
        for x in db.all("SELECT * FROM order_lines WHERE order_no = ?", o["no"]):
            p = db.one("SELECT name FROM parts WHERE code = ?", x["part"])
            count[p["name"]] = count.get(p["name"], 0) + x["qty"]
    return max(sorted(count), key=lambda k: count[k]) if count else "-"


def text(month):
    rows = []
    for c in db.all("SELECT * FROM customers"):
        total = 0.0
        for o in db.all("SELECT * FROM orders WHERE customer = ?", c["code"]):
            if o["day"][:7] == month and o["status"] != "cancelled":
                for x in db.all("SELECT * FROM order_lines WHERE order_no = ?", o["no"]):
                    total = total + x["amount"]
        rows.append((total, c["code"], c["name"], best_part(c["code"], month)))
    rows.sort(key=lambda r: (-r[0], r[1]))
    out = ["TOP CUSTOMERS " + month]
    for n, r in enumerate(rows[:10], 1):
        out.append("%2d  %-8s %-28s %12.2f  %s" % (n, r[1], r[2][:28], r[0], r[3]))
    return "\n".join(out)
