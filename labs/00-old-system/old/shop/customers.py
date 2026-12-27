"""Customers."""
from shop import db


def get(code):
    c = db.one("SELECT * FROM customers WHERE code = ?", code.upper())
    if c is None:
        raise SystemExit("No customer " + code)
    return c


def names():
    return db.all("SELECT code, name, city FROM customers ORDER BY name")


def set_group(code, grp):
    if grp not in ("A", "B", "C", "D"):
        raise ValueError("no such price group: " + grp)
    db.run("UPDATE customers SET grp = ? WHERE code = ?", grp, code)


def set_last_order(code, day):
    db.run("UPDATE customers SET last_order = ? WHERE code = ?", day, code)


def block(code, on=True):
    db.run("UPDATE customers SET blocked = ? WHERE code = ?", 1 if on else 0, code)


def is_dealer(c):
    """Dealers have price group A or are called 'Trading'."""
    return c["grp"] == "A" or "trading" in c["name"].lower()


def by_country(country):
    return db.all("SELECT * FROM customers WHERE country = ? ORDER BY code", country)
