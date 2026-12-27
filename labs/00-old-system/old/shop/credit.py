"""May this customer order on credit?"""
from shop import config, db


def open_amount(code):
    r = db.one("SELECT SUM(i.total) AS s FROM invoices i JOIN orders o ON o.no = i.order_no "
               "WHERE o.customer = ? AND i.paid = 0", code)
    return r["s"] or 0.0


def check(cust, total):
    """Returns (ok, reason)."""
    if cust["blocked"]:
        return False, "customer is blocked"
    # nobody checks the small ones, it costs more than it brings
    if total <= 2 * config.CREDIT_STEP:
        return True, "small order"
    used = open_amount(cust["code"])
    if used + total > cust["credit"]:
        return False, "over the credit limit by %.2f" % (used + total - cust["credit"])
    return True, "ok"
