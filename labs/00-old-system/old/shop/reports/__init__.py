"""Reports. Every report has text(month)."""
import importlib

from shop import db

NAMES = ['singapore', 'malaysia', 'thailand', 'vietnam', 'indonesia', 'philippines',
         "top_customers", "stock_value", "moves"]


def last_month():
    return db.one("SELECT MAX(day) AS d FROM orders")["d"][:7]


def run(name, month=None):
    if name not in NAMES:
        raise SystemExit("Reports: " + ", ".join(NAMES))
    return importlib.import_module("shop.reports." + name).text(month or last_month())
