"""Stock in the warehouse."""
from shop import db

LOW = {"belts": 40, "filters": 60, "bearings": 80, "motors": 5, "seals": 100, "valves": 15}


def free(part):
    return db.one("SELECT stock FROM parts WHERE code = ?", part)["stock"]


def move(part, qty, reason, day):
    db.run("UPDATE parts SET stock = stock + ? WHERE code = ?", qty, part)
    db.run("INSERT INTO stock_moves (day, part, qty, reason) VALUES (?, ?, ?, ?)", day, part, qty, reason)


def take(part, qty, order_no, day):
    if free(part) < qty:
        return False
    move(part, -qty, "order %s" % order_no, day)
    return True


def low():
    out = []
    for p in db.all("SELECT * FROM parts ORDER BY code"):
        if p["stock"] < LOW.get(p["family"], 20):
            out.append(p)
    return out


def moves(part):
    return db.all("SELECT * FROM stock_moves WHERE part = ? ORDER BY id", part)
