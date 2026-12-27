"""Invoices."""
from shop import config, customers, db, orders
from shop.util import cell, line, money


def number(day, order_no):
    return "%s-%s-%05d" % (config.BRANCH, day[:4], order_no)


def make(order_no, day):
    o = orders.get(order_no)
    if o["status"] not in (orders.SENT, orders.CLOSED):
        raise ValueError("order %s has not left yet" % order_no)
    no = number(day, order_no)
    db.run("INSERT INTO invoices VALUES (?, ?, ?, ?, 0)", no, order_no, day, o["total"])
    return no


def paid(no):
    db.run("UPDATE invoices SET paid = 1 WHERE no = ?", no)


def text(no):
    i = db.one("SELECT * FROM invoices WHERE no = ?", no)
    if i is None:
        raise SystemExit("No invoice " + no)
    o = orders.get(i["order_no"])
    c = customers.get(o["customer"])
    w = config.PRINT_WIDTH
    out = ["PELLWORTH PARTS", line(w), "Invoice   " + no, "Date      " + i["day"], "Customer  %s %s" % (c["code"], c["name"]), line(w)]
    for x in orders.lines(o["no"]):
        out.append(cell(x["pos"], 4) + cell(x["part"], 12) + cell(x["qty"], 6, True) + cell(money(x["unit"]), 14, True)
                   + cell("%d%%" % x["disc"], 7, True) + cell(money(x["amount"]), 16, True))
    out += [line(w), cell("Total " + config.CURRENCY, 43) + cell(money(i["total"]), 16, True)]
    return "\n".join(out)
