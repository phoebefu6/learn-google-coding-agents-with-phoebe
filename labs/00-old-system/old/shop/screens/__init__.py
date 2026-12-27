"""The menu for the people in the office."""
from shop.screens import customers, invoices, orders, parts, returns

ITEMS = [("Customers", customers), ("Parts", parts), ("Orders", orders), ("Invoices", invoices), ("Returns", returns)]


def main():
    while True:
        print()
        print("PELLWORTH PARTS")
        for n, (name, m) in enumerate(ITEMS, 1):
            print("  %d  %s" % (n, name))
        print("  0  end")
        c = input("> ").strip()
        if c in ("0", ""):
            return
        if c.isdigit() and 0 < int(c) <= len(ITEMS):
            ITEMS[int(c) - 1][1].main()
