"""Screen: customers."""
from shop import db

PAGE = 18
COLS = [('code', 9), ('name', 28), ('city', 14), ('country', 9), ('zone', 9), ('grp', 9), ('credit', 9), ('last_order', 11)]


def head():
    print()
    print("CUSTOMERS")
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
    show(db.all("SELECT * FROM customers ORDER BY code"))


def find():
    text = input("name: ").strip()
    show(db.all("SELECT * FROM customers WHERE name LIKE ? ORDER BY code", "%" + text + "%"))


def one():
    k = input("code: ").strip()
    r = db.one("SELECT * FROM customers WHERE code = ?", k)
    if r is None:
        print("nothing found")
        return
    for c in r.keys():
        print("  %-12s %s" % (c, r[c]))

def edit_credit():
    k = input("code: ").strip()
    r = db.one("SELECT * FROM customers WHERE code = ?", k)
    if r is None:
        print("nothing found")
        return
    print("now: %s" % r["credit"])
    v = input("new credit: ").strip()
    if v == "":
        return
    try:
        v = float(v)
    except ValueError:
        print("that is not a number")
        return
    if input("sure? y/n ").strip().lower() == "y":
        db.run("UPDATE customers SET credit = ? WHERE code = ?", v, k)
        print("saved")


def edit_city():
    k = input("code: ").strip()
    r = db.one("SELECT * FROM customers WHERE code = ?", k)
    if r is None:
        print("nothing found")
        return
    print("now: %s" % r["city"])
    v = input("new city: ").strip()
    if v == "":
        return
    try:
        v = v
    except ValueError:
        print("that is not a number")
        return
    if input("sure? y/n ").strip().lower() == "y":
        db.run("UPDATE customers SET city = ? WHERE code = ?", v, k)
        print("saved")



def main():
    while True:
        print()
        print("Customers")
        print("  1  all")
        print("  2  find")
        print("  3  one")
        print("  4  change credit")
        print("  5  change city")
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
            edit_credit()
        elif c == "5":
            edit_city()
        else:
            print("?")
