"""python3 -m shop COMMAND"""
import sys

from shop import invoice, night, orders, parts, reports, screens, util


def usage():
    print("price CUSTOMER PART QTY [PART QTY ...] [express]")
    print("search TEXT [FAMILY]")
    print("label ORDER | invoice NUMBER | report NAME | night [DAY] | menu")
    return 2


def main(a):
    if not a:
        return usage()
    cmd, rest = a[0], a[1:]
    if cmd == "price" and len(rest) >= 3:
        express = rest[-1] == "express"
        if express:
            rest = rest[:-1]
        items = [(rest[i], int(rest[i + 1])) for i in range(1, len(rest) - 1, 2)]
        r = orders.quote(rest[0], items, express)
        for x in r["lines"]:
            print("%-8s %4d x %9.2f  -%2d%%  %10.2f" % (x["part"], x["qty"], x["unit"], x["disc"], x["amount"]))
        print("goods %.2f  small order fee %.2f  delivery %.2f" % (r["goods"], r["fee"], r["freight"]))
        print("TOTAL %.2f" % r["total"])
    elif cmd == "search" and rest:
        for p in parts.search(rest[0], rest[1] if len(rest) > 1 else None):
            print("%-8s %-32s %9.2f %6d" % tuple(p))
    elif cmd == "label" and rest:
        print(orders.label(int(rest[0])))
    elif cmd == "invoice" and rest:
        print(invoice.text(rest[0]))
    elif cmd == "report" and rest:
        print(reports.run(rest[0]))
    elif cmd == "night":
        night.run(rest[0] if rest else util.today().isoformat())
    elif cmd == "menu":
        screens.main()
    else:
        return usage()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
