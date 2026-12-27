"""Monthly report for Indonesia. Putri gets it on the first working day."""
import datetime

from shop import db

COUNTRY = "ID"
LEAST = 20.00
WIDTH = 72


def nice_day(text):
    return datetime.datetime.strptime(text, "%Y-%m-%d").strftime("%d %B %Y")


def nice_money(x):
    return "{:,.2f}".format(x).replace(",", "_").replace(".", ",").replace("_", ".")


def head(month):
    return ["PELLWORTH PARTS - INDONESIA", "Month " + month, "=" * WIDTH]


def order_rows(month):
    out, total = [], 0.0
    for o in db.all("SELECT o.*, c.name FROM orders o JOIN customers c ON c.code = o.customer "
                    "WHERE c.country = ? AND substr(o.day, 1, 7) = ? AND o.status <> 'cancelled' ORDER BY o.no", COUNTRY, month):
        if o["total"] < LEAST:
            continue
        out.append("%-6s %-14s %-26s %14s" % (o["no"], nice_day(o["day"]), o["name"][:26], nice_money(o["total"])))
        total = total + o["total"]
    return out, total


def family_rows(month):
    sums = {}
    for x in db.all("SELECT p.family, l.amount FROM order_lines l JOIN orders o ON o.no = l.order_no "
                    "JOIN customers c ON c.code = o.customer JOIN parts p ON p.code = l.part "
                    "WHERE c.country = ? AND substr(o.day, 1, 7) = ? AND o.status <> 'cancelled'", COUNTRY, month):
        sums[x["family"]] = sums.get(x["family"], 0.0) + x["amount"]
    return ["%-20s %14s" % (f, nice_money(sums[f])) for f in sorted(sums, key=lambda k: -sums[k])]


def open_rows():
    out = []
    for i in db.all("SELECT i.*, c.name FROM invoices i JOIN orders o ON o.no = i.order_no "
                    "JOIN customers c ON c.code = o.customer WHERE c.country = ? AND i.paid = 0 ORDER BY i.day", COUNTRY):
        out.append("%-16s %-14s %-24s %12s" % (i["no"], nice_day(i["day"]), i["name"][:24], nice_money(i["total"])))
    return out


def text(month):
    rows, total = order_rows(month)
    out = head(month) + rows + ["-" * WIDTH, "Total %s" % nice_money(total), "", "BY FAMILY"] + family_rows(month)
    unpaid = open_rows()
    if unpaid:
        out += ["", "NOT PAID YET"] + unpaid
    if total == 0:
        out.append("Nothing this month. Please ask Putri if that is right.")
    return "\n".join(out)
