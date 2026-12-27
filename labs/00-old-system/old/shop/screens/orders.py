"""Screen: orders."""
from shop import db

PAGE = 18
COLS = [('no', 15), ('customer', 9), ('day', 11), ('status', 9), ('carrier', 9), ('total', 9)]


def head():
    print()
    print("ORDERS")
    print(" ".join(c[:w].ljust(w) for c, w in COLS))
    print(" ".join("-" * w for c, w in COLS))


def show(rows):
    head()
    n = 0
    for r in rows:
        print(" ".join(str(r[c] if r[c] is not None else "")[:w].ljust(w) for c, w in COLS))
        n = n + 1
        if n % PAGE == 0:
            if input("-- Enter for more, q to stop -- ").strip().lower() == "q":
                break
            head()
    print("%d rows" % n)


def show_all():
    show(db.all("SELECT * FROM orders ORDER BY no"))


def find():
    text = input("customer: ").strip()
    show(db.all("SELECT * FROM orders WHERE customer LIKE ? ORDER BY no", "%" + text + "%"))


def one():
    k = input("no: ").strip()
    r = db.one("SELECT * FROM orders WHERE no = ?", k)
    if r is None:
        print("nothing found")
        return
    for c in r.keys():
        print("  %-12s %s" % (c, r[c]))


def main():
    while True:
        print()
        print("Orders")
        print("  1  all")
        print("  2  find")
        print("  3  one")
        print("  0  back")
        c = input("> ").strip()
        if c == "0" or c == "":
            return
        elif c == "1":
            show_all()
        elif c == "2":
            find()
        elif c == "3":
            one()
        else:
            print("?")
