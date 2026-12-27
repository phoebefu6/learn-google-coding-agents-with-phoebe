"""Parts and the search on the parts screen."""
from shop import db


def get(code):
    p = db.one("SELECT * FROM parts WHERE code = ?", code.upper())
    if p is None:
        raise SystemExit("No part " + code)
    return p


def search(text, family=None):
    """Search by name. Used by the parts screen and by the dealer page."""
    sql = "SELECT code, name, price, stock FROM parts WHERE name LIKE '%" + text + "%'"
    if family:
        sql = sql + " AND family = '" + family + "'"
    return db.connect().execute(sql + " ORDER BY code").fetchall()


def families():
    return [r["family"] for r in db.all("SELECT DISTINCT family FROM parts ORDER BY family")]


def set_price(code, price, cost=None):
    if cost is None:
        db.run("UPDATE parts SET price = ? WHERE code = ?", price, code)
    else:
        db.run("UPDATE parts SET price = ?, cost = ? WHERE code = ?", price, cost, code)


def margin(p):
    if p["price"] == 0:
        return 0
    return (p["price"] - p["cost"]) / p["price"] * 100
