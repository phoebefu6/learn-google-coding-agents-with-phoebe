"""Screen: parts."""
from shop import db

PAGE = 18
COLS = [('code', 9), ('name', 28), ('family', 9), ('price', 9), ('stock', 9), ('supplier', 18)]


def head():
    print()
    print("PARTS")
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
    show(db.all("SELECT * FROM parts ORDER BY code"))


def find():
    text = input("name: ").strip()
    show(db.all("SELECT * FROM parts WHERE name LIKE ? ORDER BY code", "%" + text + "%"))


def one():
    k = input("code: ").strip()
    r = db.one("SELECT * FROM parts WHERE code = ?", k)
    if r is None:
        print("nothing found")
        return
    for c in r.keys():
        print("  %-12s %s" % (c, r[c]))

def edit_price():
    k = input("code: ").strip()
    r = db.one("SELECT * FROM parts WHERE code = ?", k)
    if r is None:
        print("nothing found")
        return
    print("now: %s" % r["price"])
    v = input("new price: ").strip()
    if v == "":
        return
    try:
        v = float(v)
    except ValueError:
        print("that is not a number")
        return
    if input("sure? y/n ").strip().lower() == "y":
        db.run("UPDATE parts SET price = ? WHERE code = ?", v, k)
        print("saved")


def edit_stock():
    k = input("code: ").strip()
    r = db.one("SELECT * FROM parts WHERE code = ?", k)
    if r is None:
        print("nothing found")
        return
    print("now: %s" % r["stock"])
    v = input("new stock: ").strip()
    if v == "":
        return
    try:
        v = int(v)
    except ValueError:
        print("that is not a number")
        return
    if input("sure? y/n ").strip().lower() == "y":
        db.run("UPDATE parts SET stock = ? WHERE code = ?", v, k)
        print("saved")



def main():
    while True:
        print()
        print("Parts")
        print("  1  all")
        print("  2  find")
        print("  3  one")
        print("  4  change price")
        print("  5  change stock")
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
        elif c == "4":
            edit_price()
        elif c == "5":
            edit_stock()
        else:
            print("?")
