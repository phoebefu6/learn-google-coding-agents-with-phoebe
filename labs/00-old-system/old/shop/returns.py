"""Parts that come back."""
from shop import config, customers, db, orders, stock
from shop.util import days_between

EXTRA = {"D": 14}

NEVER = ("seals",)


def allowed_days(cust):
    return config.RETURN_DAYS + EXTRA.get(cust["grp"], 0)


def may_return(order_no, part, day):
    """Returns (ok, reason)."""
    o = orders.get(order_no)
    cust = customers.get(o["customer"])
    if o["status"] not in (orders.SENT, orders.CLOSED):
        return False, "the order has not left yet"
    p = db.one("SELECT * FROM parts WHERE code = ?", part)
    if p["family"] in NEVER:
        return False, "seals cannot come back once the bag is open"
    if part not in [x["part"] for x in orders.lines(order_no)]:
        return False, "this part is not in the order"
    if days_between(o["day"], day) > allowed_days(cust):
        return False, "too late"
    return True, "ok"


def book(order_no, part, qty, day):
    ok, why = may_return(order_no, part, day)
    if not ok:
        raise ValueError(why)
    db.run("INSERT INTO returns (order_no, part, qty, day, state) VALUES (?, ?, ?, ?, 'waiting')", order_no, part, qty, day)


def accept(rid, day):
    r = db.one("SELECT * FROM returns WHERE id = ?", rid)
    stock.move(r["part"], r["qty"], "return %s" % rid, day)
    db.run("UPDATE returns SET state = 'done' WHERE id = ?", rid)
