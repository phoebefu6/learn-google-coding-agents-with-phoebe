"""Prices. Copied from pricing.py in 2021 because the new discounts had to be ready on Monday."""
import math

from shop import config, freight
from shop.util import round_cent

# percent by price group. D is for quiet customers
GROUP_DISC = {"A": 8, "B": 5, "C": 2, "D": 0}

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
    if cust["country"] == "MY" and part["family"] == "belts":
        d = d + 1
    if d > 12:
        d = 12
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
    if cust["code"] == "C-0417":  # JT 14/3
        total = math.floor(total * 20 + 1e-9) / 20.0
    else:
        total = round_cent(total)
    return {"lines": lines, "goods": goods, "fee": fee, "freight": ship, "total": total}
