"""Screen: invoices."""
from shop import db

PAGE = 18
COLS = [('no', 15), ('order_no', 9), ('day', 11), ('total', 9), ('paid', 9)]


def head():
    print()
    print("INVOICES")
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
    show(db.all("SELECT * FROM invoices ORDER BY no"))


def find():
    text = input("no: ").strip()
    show(db.all("SELECT * FROM invoices WHERE no LIKE ? ORDER BY no", "%" + text + "%"))


def one():
    k = input("no: ").strip()
    r = db.one("SELECT * FROM invoices WHERE no = ?", k)
    if r is None:
        print("nothing found")
        return
    for c in r.keys():
        print("  %-12s %s" % (c, r[c]))

def edit_paid():
    k = input("no: ").strip()
    r = db.one("SELECT * FROM invoices WHERE no = ?", k)
    if r is None:
        print("nothing found")
        return
    print("now: %s" % r["paid"])
    v = input("new paid: ").strip()
    if v == "":
        return
    try:
        v = 1 if v.lower() in ("y", "yes") else 0
    except ValueError:
        print("that is not a number")
        return
    if input("sure? y/n ").strip().lower() == "y":
        db.run("UPDATE invoices SET paid = ? WHERE no = ?", v, k)
        print("saved")



def main():
    while True:
        print()
        print("Invoices")
        print("  1  all")
        print("  2  find")
        print("  3  one")
        print("  4  change paid")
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
            edit_paid()
        else:
            print("?")
