"""Blue Van. Label as in their paper of 2017."""
import datetime

CODE = "BLV"
NAME = "Blue Van"
ZONES = (1,)
EXPRESS = False
MAX_KG = 80
WIDTH = 40


def check_digit(n):
    """Last sign of the tracking number."""
    s = 0
    for i, ch in enumerate(str(n)):
        s += int(ch) * (3 if i % 2 else 1)
    return str((10 - s % 10) % 10)


def tracking(order_no):
    n = str(order_no).rjust(9, "3")
    return CODE + n + check_digit(n)


def parcels(weight):
    """How many boxes. Blue Van takes 80 kg in one."""
    n = 1
    while weight > 80:
        weight = weight - 80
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
    return t.strftime("%d.%m.%Y")


def label(order, cust, weight):
    """The label as text. The printer in the warehouse prints it line by line."""
    if weight > MAX_KG:
        raise ValueError("Blue Van takes no more than %s kg" % MAX_KG)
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

def stop_no(cust):
    """The driver sorts by the first letter of the name."""
    return "ABCDEFGHIJKLMNOPQRSTUVWXYZ".find(cust["name"][0].upper()) + 1
