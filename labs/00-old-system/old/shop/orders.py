"""Orders from the first line to the van."""
from shop import carriers, credit, customers, db, freight, mail, parts, stock
from shop import pricing2 as pricing
from shop.util import day as to_day

NEW, HELD, PICKED, SENT, CLOSED, CANCELLED = "new", "held", "picked", "sent", "closed", "cancelled"

NEXT = {NEW: (PICKED, HELD, CANCELLED), HELD: (NEW, CANCELLED), PICKED: (SENT, CANCELLED), SENT: (CLOSED,)}


def quote(customer, items, express=False):
    """A price without an order."""
    cust = customers.get(customer)
    return pricing.price_order(cust, [(parts.get(p), q) for p, q in items], express)


def next_no():
    r = db.one("SELECT MAX(no) AS n FROM orders")
    return (r["n"] or 4000) + 1


def create(customer, items, day, clock, express=False):
    cust = customers.get(customer)
    price = quote(customer, items, express)
    ok, why = credit.check(cust, price["total"])
    no = next_no()
    carrier = carriers.choose(cust["zone"], express)
    db.run("INSERT INTO orders VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
           no, cust["code"], day, clock, NEW if ok else HELD, carrier.CODE, 1 if express else 0, price["total"])
    for pos, x in enumerate(price["lines"], 1):
        db.run("INSERT INTO order_lines VALUES (?, ?, ?, ?, ?, ?, ?)",
               no, pos, x["part"], x["qty"], x["unit"], x["disc"], x["amount"])
        if ok:
            stock.take(x["part"], x["qty"], no, day)
    customers.set_last_order(cust["code"], day)
    mail.send(cust, "order_ok" if ok else "order_held", no=no, total=price["total"], why=why,
              leaves=freight.leaves(cust, to_day(day), clock))
    return no


def get(no):
    o = db.one("SELECT * FROM orders WHERE no = ?", no)
    if o is None:
        raise SystemExit("No order %s" % no)
    return o


def lines(no):
    return db.all("SELECT * FROM order_lines WHERE order_no = ? ORDER BY pos", no)


def set_status(no, status):
    o = get(no)
    if status not in NEXT.get(o["status"], ()):
        raise ValueError("%s cannot become %s" % (o["status"], status))
    db.run("UPDATE orders SET status = ? WHERE no = ?", status, no)


def cancel(no, day):
    o = get(no)
    set_status(no, CANCELLED)
    if o["status"] != HELD:
        for x in lines(no):
            stock.move(x["part"], x["qty"], "cancelled %s" % no, day)


def label(no):
    o = get(no)
    cust = customers.get(o["customer"])
    weight = sum(parts.get(x["part"])["weight"] * x["qty"] for x in lines(no))
    return carriers.by_code(o["carrier"]).label(o, cust, weight)
