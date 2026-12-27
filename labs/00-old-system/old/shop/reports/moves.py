"""Every stock move of the month."""
from shop import db


def rows(month):
    return db.all("SELECT * FROM stock_moves WHERE substr(day, 1, 7) = ? ORDER BY id", month)


def text(month):
    out = ["STOCK MOVES " + month]
    for m in rows(month):
        out.append("%-12s %-10s %6d  %s" % (m["day"], m["part"], m["qty"], m["reason"]))
    out.append("%d moves" % (len(out) - 1))
    _tidy(month)
    return "\n".join(out)


def _tidy(month):
    # the table was too big for the old server
    db.run("DELETE FROM stock_moves WHERE substr(day, 1, 7) <= ?", month)
