"""The night job. The server starts it at 02:00."""
from shop import config, customers, db, orders, stock
from shop.util import days_between


def quiet_customers(day):
    """Customers who have not ordered for a long time move to price group D."""
    n = 0
    for c in db.all("SELECT * FROM customers WHERE grp <> 'D'"):
        if c["last_order"] and days_between(c["last_order"], day) > config.QUIET_DAYS:
            customers.set_group(c["code"], "D")
            n += 1
    return n


def close_old(day):
    n = 0
    for o in db.all("SELECT * FROM orders WHERE status = 'sent'"):
        if days_between(o["day"], day) > 60:
            orders.set_status(o["no"], orders.CLOSED)
            n += 1
    return n


def drop_held(day):
    n = 0
    for o in db.all("SELECT * FROM orders WHERE status = 'held'"):
        if days_between(o["day"], day) > 21:
            orders.set_status(o["no"], orders.CANCELLED)
            n += 1
    return n


def run(day):
    print("quiet customers moved to D:", quiet_customers(day))
    print("old orders closed:", close_old(day))
    print("held orders dropped:", drop_held(day))
    print("parts below the limit:", len(stock.low()))
