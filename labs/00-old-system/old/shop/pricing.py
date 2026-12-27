"""Prices and discounts for the whole shop."""
from shop import config, freight
from shop.util import round_cent

# percent by price group. D is for quiet customers
GROUP_DISC = {"A": 10, "B": 6, "C": 3, "D": 0}

# from this many pieces, this many percent more
QTY_DISC = [(100, 7), (50, 5), (20, 3), (10, 1)]

FAMILY_DISC = {"belts": 2, "filters": 1}

NO_DISC = ("PW-9001", "PW-9002")


def qty_disc(qty):
    for limit, pct in QTY_DISC:
        if qty >= limit:
            return pct
    return 0


def line_disc(cust, part, qty):
    if part["code"] in NO_DISC:
        return 0
    d = GROUP_DISC.get(cust["grp"], 0) + qty_disc(qty) + FAMILY_DISC.get(part["family"], 0)
    if d > config.MAX_DISCOUNT:
        d = config.MAX_DISCOUNT
    return d


def price_line(cust, part, qty):
    """One order line: unit price, discount in percent, amount."""
    unit = part["price"]
    if part["family"] == "motors" and qty >= 5:
        unit = unit - 4.00
    d = line_disc(cust, part, qty)
    amount = unit * qty * (100 - d) / 100.0
    return {"part": part["code"], "qty": qty, "unit": unit, "disc": d, "amount": round_cent(amount)}


def price_order(cust, items, express=False):
    """items is a list of (part, qty). Returns the lines and the totals."""
    lines = [price_line(cust, p, q) for p, q in items]
    goods = round_cent(sum(x["amount"] for x in lines))
    weight = sum(p["weight"] * q for p, q in items)
    fee = 0.0
    if goods < config.SMALL_ORDER:
        fee = config.SMALL_ORDER_FEE
    ship = freight.cost(cust, weight, goods, express)
    total = goods + fee + ship
    total = round_cent(total)
    return {"lines": lines, "goods": goods, "fee": fee, "freight": ship, "total": total}
