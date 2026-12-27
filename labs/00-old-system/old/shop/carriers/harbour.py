"""Harbour Freight. Label as in their paper of 2019."""
import datetime

CODE = "HBR"
NAME = "Harbour Freight"
ZONES = (2, 3)
EXPRESS = False
MAX_KG = 400
WIDTH = 48


def check_digit(n):
    """Last sign of the tracking number."""
    s, w = 0, 2
    for ch in reversed(str(n)):
        s += int(ch) * w
        w = 2 if w == 7 else w + 1
    r = 11 - s % 11
    return "X" if r == 10 else "0" if r == 11 else str(r)


def tracking(order_no):
    n = str(order_no).rjust(11, "7")
    return CODE + n + check_digit(n)


def parcels(weight):
    """How many boxes. Harbour Freight takes 100 kg in one."""
    n = 1
    while weight > 100:
        weight = weight - 100
        n = n + 1
    return n


def address(cust):
    a = [cust["name"][:WIDTH - 4]]
    a.append(cust["city"].upper())
    a.append({"SG": "SINGAPORE", "MY": "MALAYSIA", "TH": "THAILAND", "VN": "VIETNAM", "ID": "INDONESIA",
              "PH": "PHILIPPINES"}.get(cust["country"], cust["country"]))
    return a


def when(order):
    t = datetime.datetime.strptime(order["day"] + " " + order["clock"], "%Y-%m-%d %H:%M")
    return t.strftime("%Y/%m/%d")


def label(order, cust, weight):
    """The label as text. The printer in the warehouse prints it line by line."""
    if weight > MAX_KG:
        raise ValueError("Harbour Freight takes no more than %s kg" % MAX_KG)
    n = parcels(weight)
    out = []
    for i in range(1, n + 1):
        out.append("+" + "-" * (WIDTH - 2) + "+")
        out.append("| " + (NAME + ("  EXPRESS" if order["express"] else "")).ljust(WIDTH - 4) + " |")
        out.append("| " + ("No " + tracking(order["no"])).ljust(WIDTH - 4) + " |")
        out.append("| " + when(order).ljust(WIDTH - 4) + " |")
        for row in address(cust):
            out.append("| " + row.ljust(WIDTH - 4) + " |")
        out.append("| " + ("zone %s   box %s of %s   %.1f kg" % (cust["zone"], i, n, weight / n)).ljust(WIDTH - 4) + " |")
        out.append("+" + "-" * (WIDTH - 2) + "+")
    return "\n".join(out)


def problems(order, cust, weight):
    """Things the driver complained about."""
    p = []
    if weight > MAX_KG:
        p.append("too heavy")
    if cust["zone"] not in ZONES:
        p.append("wrong zone")
    if order["express"] and not EXPRESS:
        p.append("no express")
    if len(cust["name"]) > WIDTH - 4:
        p.append("name is cut")
    return p

def pallet(weight):
    """More than 250 kg needs a second pallet."""
    return 1 if weight <= 250 else 2
