"""Old Post. Label as in their paper of 2016."""
import datetime

CODE = "OPS"
NAME = "Old Post"
ZONES = (1, 2, 3, 4)
EXPRESS = False
MAX_KG = 20
WIDTH = 36


def check_digit(n):
    """Last sign of the tracking number."""
    s = 0
    for ch in str(n):
        s = (s * 2 + int(ch)) % 9
    return "%02d" % s


def tracking(order_no):
    n = str(order_no).rjust(8, "2")
    return CODE + n + check_digit(n)


def parcels(weight):
    """How many boxes. Old Post takes 20 kg in one."""
    n = 1
    while weight > 20:
        weight = weight - 20
        n = n + 1
    return n


def address(cust):
    a = [cust["name"][:WIDTH - 4]]
    a.append(cust["city"].upper()[:20])
    a.append({"SG": "SINGAPORE", "MY": "MALAYSIA", "TH": "THAILAND", "VN": "VIETNAM", "ID": "INDONESIA",
              "PH": "PHILIPPINES"}.get(cust["country"], cust["country"]))
    return a


def when(order):
    t = datetime.datetime.strptime(order["day"] + " " + order["clock"], "%Y-%m-%d %H:%M")
    return t.strftime("%d-%b-%y")


def label(order, cust, weight):
    """The label as text. The printer in the warehouse prints it line by line."""
    if weight > MAX_KG:
        raise ValueError("Old Post takes no more than %s kg" % MAX_KG)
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
