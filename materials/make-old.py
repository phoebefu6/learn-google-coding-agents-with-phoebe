"""Writes the parts of Pellworth's old order system that were copied and pasted many times: carriers, branch
reports, supplier imports, screens, mails and the data. Run from the repo root. Same output every time."""
import csv
import datetime
import random
from pathlib import Path

OLD = Path("labs/00-old-system/old")
SHOP = OLD / "shop"
rnd = random.Random(417)


def put(path, text):
    (OLD / path).write_text(text.lstrip("\n").rstrip() + "\n")


# ---------------------------------------------------------------- carriers
CARR = [  # module, code, name, zones, express, max kg, digits, factor, modulo, date format, width
    ("bluevan", "BLV", "Blue Van", (1,), False, 80, 9, 3, 10, "%d.%m.%Y", 40),
    ("harbour", "HBR", "Harbour Freight", (2, 3), False, 400, 11, 7, 11, "%Y/%m/%d", 48),
    ("oldpost", "OPS", "Old Post", (1, 2, 3, 4), False, 20, 8, 2, 9, "%d-%b-%y", 36),
    ("swiftline", "SWF", "Swiftline", (1, 2), True, 30, 10, 3, 7, "%Y-%m-%d", 44),
    ("citybike", "CTB", "City Bike", (1,), True, 12, 7, 5, 10, "%H:%M %d/%m", 32),
    ("northair", "NAR", "North Air", (2, 3, 4), True, 60, 12, 9, 11, "%d%b%Y", 50),
    ("riverline", "RVL", "River Line", (4,), False, 900, 9, 4, 13, "%Y%m%d", 46),
    ("fastbox", "FBX", "Fast Box", (1, 2), True, 25, 10, 6, 10, "%d/%m/%Y", 42),
]
REGISTRY = ["swiftline", "bluevan", "citybike", "harbour", "northair", "riverline"]
CHECK = {
    10: '''    s = 0
    for i, ch in enumerate(str(n)):
        s += int(ch) * ({f} if i % 2 else 1)
    return str((10 - s % 10) % 10)''',
    11: '''    s, w = 0, 2
    for ch in reversed(str(n)):
        s += int(ch) * w
        w = 2 if w == {f} else w + 1
    r = 11 - s % 11
    return "X" if r == 10 else "0" if r == 11 else str(r)''',
}
OTHER = '''    s = 0
    for ch in str(n):
        s = (s * {f} + int(ch)) % {m}
    return "%02d" % s'''
for mod, code, name, zones, exp, kg, dig, f, m, fmt, w in CARR:
    check = CHECK.get(m, OTHER).replace("{f}", str(f)).replace("{m}", str(m))
    split = kg if kg < 100 else 100
    extra = {
        "bluevan": '\n\ndef stop_no(cust):\n    """The driver sorts by the first letter of the name."""\n    return "ABCDEFGHIJKLMNOPQRSTUVWXYZ".find(cust["name"][0].upper()) + 1\n',
        "harbour": '\n\ndef pallet(weight):\n    """More than 250 kg needs a second pallet."""\n    return 1 if weight <= 250 else 2\n',
        "northair": '\n\ndef charge_weight(weight, volume=0.0):\n    """Air freight counts the bigger one: real weight or volume times 167."""\n    return max(weight, volume * 167)\n',
        "riverline": '\n\ndef sailing(day):\n    """The boat leaves on Tuesday."""\n    while day.weekday() != 1:\n        day = day + datetime.timedelta(days=1)\n    return day\n',
        "swiftline": '\n\ndef pickup(clock):\n    """Last pickup at 17:15."""\n    return clock <= "17:15"\n',
    }.get(mod, "")
    put(f"shop/carriers/{mod}.py", f'''
"""{name}. Label as in their paper of {2014 + dig - 6}."""
import datetime

CODE = "{code}"
NAME = "{name}"
ZONES = {zones}
EXPRESS = {exp}
MAX_KG = {kg}
WIDTH = {w}


def check_digit(n):
    """Last sign of the tracking number."""
{check}


def tracking(order_no):
    n = str(order_no).rjust({dig}, "{f if f < 10 else 1}")
    return CODE + n + check_digit(n)


def parcels(weight):
    """How many boxes. {name} takes {split} kg in one."""
    n = 1
    while weight > {split}:
        weight = weight - {split}
        n = n + 1
    return n


def address(cust):
    a = [cust["name"][:WIDTH - 4]]
    a.append(cust["city"].upper(){'' if dig % 2 else '[:20]'})
    a.append({{"SG": "SINGAPORE", "MY": "MALAYSIA", "TH": "THAILAND", "VN": "VIETNAM", "ID": "INDONESIA",
              "PH": "PHILIPPINES"}}.get(cust["country"], cust["country"]))
    return a


def when(order):
    t = datetime.datetime.strptime(order["day"] + " " + order["clock"], "%Y-%m-%d %H:%M")
    return t.strftime("{fmt}")


def label(order, cust, weight):
    """The label as text. The printer in the warehouse prints it line by line."""
    if weight > MAX_KG:
        raise ValueError("{name} takes no more than %s kg" % MAX_KG)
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
    return "\\n".join(out)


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
    return p{extra}
''')
put("shop/carriers/__init__.py", f'''
"""Who brings the boxes. A carrier only counts when it is in ACTIVE."""
from shop import config
from shop.carriers import {", ".join(sorted(REGISTRY))}

# the order matters: the first one that fits gets the job
ACTIVE = [{", ".join(REGISTRY)}]


def usable():
    return [c for c in ACTIVE if c.__name__.split(".")[-1] not in config.CARRIERS_OFF]


def choose(zone, express=False):
    for c in usable():
        if zone in c.ZONES and c.EXPRESS == bool(express):
            return c
    for c in usable():
        if zone in c.ZONES:
            return c
    raise ValueError("no carrier for zone %s" % zone)


def by_code(code):
    for c in ACTIVE:
        if c.CODE == code:
            return c
    raise ValueError("no carrier " + code)
''')

# ---------------------------------------------------------------- branch reports, copied for every country
BR = [("singapore", "SG", "Singapore", "%d %b %Y", ",", 0, "Mei"), ("malaysia", "MY", "Malaysia", "%d/%m/%Y", ",", 5, "Farid"),
      ("thailand", "TH", "Thailand", "%d.%m.%Y", ",", 10, "Nok"), ("vietnam", "VN", "Vietnam", "%d-%m-%Y", ".", 10, "Linh"),
      ("indonesia", "ID", "Indonesia", "%d %B %Y", ".", 20, "Putri"), ("philippines", "PH", "Philippines", "%b %d, %Y", ",", 25, "Jun")]
for mod, cc, name, fmt, sep, least, who in BR:
    swap = '.replace(",", "_").replace(".", ",").replace("_", ".")' if sep == "." else ""
    put(f"shop/reports/{mod}.py", f'''
"""Monthly report for {name}. {who} gets it on the first working day."""
import datetime

from shop import db

COUNTRY = "{cc}"
LEAST = {least}.00
WIDTH = {66 + least % 7}


def nice_day(text):
    return datetime.datetime.strptime(text, "%Y-%m-%d").strftime("{fmt}")


def nice_money(x):
    return "{{:,.2f}}".format(x){swap}


def head(month):
    return ["PELLWORTH PARTS - {name.upper()}", "Month " + month, "=" * WIDTH]


def order_rows(month):
    out, total = [], 0.0
    for o in db.all("SELECT o.*, c.name FROM orders o JOIN customers c ON c.code = o.customer "
                    "WHERE c.country = ? AND substr(o.day, 1, 7) = ? AND o.status <> 'cancelled' ORDER BY o.no", COUNTRY, month):
        if o["total"] < LEAST:
            continue
        out.append("%-6s %-14s %-26s %14s" % (o["no"], nice_day(o["day"]), o["name"][:26], nice_money(o["total"])))
        total = total + o["total"]
    return out, total


def family_rows(month):
    sums = {{}}
    for x in db.all("SELECT p.family, l.amount FROM order_lines l JOIN orders o ON o.no = l.order_no "
                    "JOIN customers c ON c.code = o.customer JOIN parts p ON p.code = l.part "
                    "WHERE c.country = ? AND substr(o.day, 1, 7) = ? AND o.status <> 'cancelled'", COUNTRY, month):
        sums[x["family"]] = sums.get(x["family"], 0.0) + x["amount"]
    return ["%-20s %14s" % (f, nice_money(sums[f])) for f in sorted(sums, key=lambda k: -sums[k])]


def open_rows():
    out = []
    for i in db.all("SELECT i.*, c.name FROM invoices i JOIN orders o ON o.no = i.order_no "
                    "JOIN customers c ON c.code = o.customer WHERE c.country = ? AND i.paid = 0 ORDER BY i.day", COUNTRY):
        out.append("%-16s %-14s %-24s %12s" % (i["no"], nice_day(i["day"]), i["name"][:24], nice_money(i["total"])))
    return out


def text(month):
    rows, total = order_rows(month)
    out = head(month) + rows + ["-" * WIDTH, "Total %s" % nice_money(total), "", "BY FAMILY"] + family_rows(month)
    unpaid = open_rows()
    if unpaid:
        out += ["", "NOT PAID YET"] + unpaid
    if total == 0:
        out.append("Nothing this month. Please ask {who} if that is right.")
    return "\\n".join(out)
''')
put("shop/reports/top_customers.py", '''
"""The ten best customers of the month, with the part they buy most."""
from shop import db


def best_part(code, month):
    count = {}
    for o in db.all("SELECT * FROM orders WHERE customer = ?", code):
        if o["day"][:7] != month:
            continue
        for x in db.all("SELECT * FROM order_lines WHERE order_no = ?", o["no"]):
            p = db.one("SELECT name FROM parts WHERE code = ?", x["part"])
            count[p["name"]] = count.get(p["name"], 0) + x["qty"]
    return max(sorted(count), key=lambda k: count[k]) if count else "-"


def text(month):
    rows = []
    for c in db.all("SELECT * FROM customers"):
        total = 0.0
        for o in db.all("SELECT * FROM orders WHERE customer = ?", c["code"]):
            if o["day"][:7] == month and o["status"] != "cancelled":
                for x in db.all("SELECT * FROM order_lines WHERE order_no = ?", o["no"]):
                    total = total + x["amount"]
        rows.append((total, c["code"], c["name"], best_part(c["code"], month)))
    rows.sort(key=lambda r: (-r[0], r[1]))
    out = ["TOP CUSTOMERS " + month]
    for n, r in enumerate(rows[:10], 1):
        out.append("%2d  %-8s %-28s %12.2f  %s" % (n, r[1], r[2][:28], r[0], r[3]))
    return "\\n".join(out)
''')
put("shop/reports/stock_value.py", '''
"""What the warehouse is worth, by family."""
from shop import db, stock


def text(month):
    sums = {}
    for p in db.all("SELECT * FROM parts ORDER BY family, code"):
        n, v = sums.get(p["family"], (0, 0.0))
        sums[p["family"]] = (n + p["stock"], v + p["stock"] * p["cost"])
    out = ["STOCK VALUE " + month]
    for f in sorted(sums):
        out.append("%-14s %8d pieces %14.2f" % (f, sums[f][0], sums[f][1]))
    out.append("%-14s %8s        %14.2f" % ("all", "", sum(v for n, v in sums.values())))
    low = stock.low()
    if low:
        out.append("")
        out.append("BELOW THE LIMIT: " + ", ".join(p["code"] for p in low))
    return "\\n".join(out)
''')
put("shop/reports/moves.py", '''
"""Every stock move of the month."""
from shop import db


def rows(month):
    return db.all("SELECT * FROM stock_moves WHERE substr(day, 1, 7) = ? ORDER BY id", month)


def text(month):
    out = ["STOCK MOVES " + month]
    for m in rows(month):
        out.append("%-12s %-10s %6d  %s" % (m["day"], m["part"], m["qty"], m["reason"]))
    out.append("%d moves" % (len(out) - 1))
    _tidy(month)
    return "\\n".join(out)


def _tidy(month):
    # the table was too big for the old server
    db.run("DELETE FROM stock_moves WHERE substr(day, 1, 7) <= ?", month)
''')
put("shop/reports/__init__.py", f'''
"""Reports. Every report has text(month)."""
import importlib

from shop import db

NAMES = [{", ".join(repr(b[0]) for b in BR)},
         "top_customers", "stock_value", "moves"]


def last_month():
    return db.one("SELECT MAX(day) AS d FROM orders")["d"][:7]


def run(name, month=None):
    if name not in NAMES:
        raise SystemExit("Reports: " + ", ".join(NAMES))
    return importlib.import_module("shop.reports." + name).text(month or last_month())
''')

# ---------------------------------------------------------------- supplier price lists
SUP = [("kestrel", "Kestrel Bearings", ";", "ART", "PREIS", "BEZ", ",", 1.42, 2), ("marlowe", "Marlowe Motors", ",", "item_no", "list_usd", "title", ".", 1.35, 0),
       ("tanaka", "Tanaka Belts", "\\t", "code", "price", "name", ".", 1.50, 1), ("orbis", "Orbis Seals", "|", "SKU", "NET", "TEXT", ",", 1.65, 3),
       ("weldon", "Weldon Valves", ",", "PartNo", "Cost", "Description", ".", 1.38, 0), ("lumen", "Lumen Filters", ";", "nr", "prix", "nom", ",", 1.47, 2)]
for mod, name, sep, a, b, c, dec, up, skip in SUP:
    put(f"shop/importers/{mod}.py", f'''
"""Price list from {name}. They change the file now and then, so look at it first."""
import csv

from shop import db, parts
from shop.util import round_cent

SUPPLIER = "{name}"
SEP = "{sep}"
SKIP = {skip}
UP = {up}


def number(text):
    text = text.strip().replace(" ", "")
    {'text = text.replace(".", "").replace(",", ".")' if dec == "," else 'text = text.replace(",", "")'}
    return float(text)


def our_code(theirs):
    """Their number is in our name field, in brackets."""
    r = db.one("SELECT code FROM parts WHERE supplier = ? AND name LIKE ?", SUPPLIER, "%(" + theirs.strip() + ")%")
    return r["code"] if r else None


def read(path):
    out = []
    with open(path, newline="", encoding="{'latin-1' if dec == ',' else 'utf-8'}") as f:
        for _ in range(SKIP):
            f.readline()
        for n, row in enumerate(csv.DictReader(f, delimiter=SEP), SKIP + 2):
            if not row.get("{a}"):
                continue
            try:
                out.append((row["{a}"], number(row["{b}"]), row.get("{c}", "")))
            except (ValueError, KeyError):
                print("line %d is not clear: %r" % (n, row))
    return out


def new_price(cost):
    """Our price: their price times UP, then up to the next 10 cents."""
    p = cost * UP
    return round_cent(int(p * 10 + 0.999) / 10.0)


def run(path, really=False):
    changed = unknown = 0
    for theirs, cost, text in read(path):
        code = our_code(theirs)
        if code is None:
            unknown = unknown + 1
            print("not ours: %s %s" % (theirs, text))
            continue
        p = parts.get(code)
        price = new_price(cost)
        if abs(price - p["price"]) < 0.005:
            continue
        jump = (price - p["price"]) / p["price"] * 100
        print("%-8s %9.2f -> %9.2f  %+5.1f%%%s" % (code, p["price"], price, jump, "  CHECK THIS" if abs(jump) > 15 else ""))
        changed = changed + 1
        if really:
            parts.set_price(code, price, cost)
    print("%s: %d changed, %d not ours%s" % (SUPPLIER, changed, unknown, "" if really else " (only a trial)"))
    return changed
''')
put("shop/importers/__init__.py", '"""Supplier price lists. Start one with: python3 -c \\"from shop.importers import kestrel; kestrel.run(\'file.csv\')\\" """')

# ---------------------------------------------------------------- screens
SCR = {
    "customers": ("Customers", "code", ["code", "name", "city", "country", "zone", "grp", "credit", "last_order"], "name"),
    "parts": ("Parts", "code", ["code", "name", "family", "price", "stock", "supplier"], "name"),
    "orders": ("Orders", "no", ["no", "customer", "day", "status", "carrier", "total"], "customer"),
    "invoices": ("Invoices", "no", ["no", "order_no", "day", "total", "paid"], "no"),
    "returns": ("Returns", "id", ["id", "order_no", "part", "qty", "day", "state"], "part"),
}
WID = {"name": 28, "supplier": 18, "last_order": 11, "day": 11, "no": 15, "city": 14}
EDIT = {"customers": [("credit", "number"), ("city", "text")], "parts": [("price", "number"), ("stock", "whole")],
        "orders": [], "invoices": [("paid", "yes")], "returns": []}
for t, (title, key, cols, find) in SCR.items():
    edits = "".join(f'''

def edit_{f}():
    k = input("{key}: ").strip()
    r = db.one("SELECT * FROM {t} WHERE {key} = ?", k)
    if r is None:
        print("nothing found")
        return
    print("now: %s" % r["{f}"])
    v = input("new {f}: ").strip()
    if v == "":
        return
    try:
        v = {dict(number="float(v)", whole="int(v)", text="v", yes='1 if v.lower() in ("y", "yes") else 0')[kind]}
    except ValueError:
        print("that is not a number")
        return
    if input("sure? y/n ").strip().lower() == "y":
        db.run("UPDATE {t} SET {f} = ? WHERE {key} = ?", v, k)
        print("saved")
''' for f, kind in EDIT[t])
    menu = "".join(f'''
        elif c == "{i}":
            edit_{f}()''' for i, (f, _) in enumerate(EDIT[t], 4))
    names = "".join(f'''
        print("  {i}  change {f}")''' for i, (f, _) in enumerate(EDIT[t], 4))
    put(f"shop/screens/{t}.py", f'''
"""Screen: {title.lower()}."""
from shop import db

PAGE = 18
COLS = {[(c, WID.get(c, 9)) for c in cols]!r}


def head():
    print()
    print("{title.upper()}")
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
    show(db.all("SELECT * FROM {t} ORDER BY {key}"))


def find():
    text = input("{find}: ").strip()
    show(db.all("SELECT * FROM {t} WHERE {find} LIKE ? ORDER BY {key}", "%" + text + "%"))


def one():
    k = input("{key}: ").strip()
    r = db.one("SELECT * FROM {t} WHERE {key} = ?", k)
    if r is None:
        print("nothing found")
        return
    for c in r.keys():
        print("  %-12s %s" % (c, r[c])){edits}


def main():
    while True:
        print()
        print("{title}")
        print("  1  all")
        print("  2  find")
        print("  3  one"){names}
        print("  0  back")
        c = input("> ").strip()
        if c == "0" or c == "":
            return
        elif c == "1":
            show_all()
        elif c == "2":
            find()
        elif c == "3":
            one(){menu}
        else:
            print("?")
''')
put("shop/screens/__init__.py", f'''
"""The menu for the people in the office."""
from shop.screens import {", ".join(sorted(SCR))}

ITEMS = [{", ".join(f'("{v[0]}", {k})' for k, v in SCR.items())}]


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
''')

# ---------------------------------------------------------------- mails
MAILS = {
    "order_ok": ("Your order %(no)s", ["Thank you for your order %(no)s.", "The total is %(total).2f %(currency)s.", "It leaves our warehouse on %(leaves)s."]),
    "order_held": ("Your order %(no)s has to wait", ["We received your order %(no)s, but we cannot send it yet.", "Reason: %(why)s.", "Please call us."]),
    "sent": ("Order %(no)s is on its way", ["Your order %(no)s left today.", "Carrier: %(carrier)s."]),
    "return_ok": ("Your return for order %(no)s", ["We received your parts.", "You get a credit note within 10 days."]),
    "return_no": ("Your return for order %(no)s", ["We cannot take these parts back.", "Reason: %(why)s."]),
    "reminder1": ("Invoice %(no)s", ["Maybe you forgot invoice %(no)s over %(total).2f %(currency)s.", "Please pay it in the next 14 days."]),
    "reminder2": ("Second letter: invoice %(no)s", ["Invoice %(no)s is still open.", "Please pay %(total).2f %(currency)s now.", "Until then we hold your new orders."]),
}
body = "".join(f'''
    "{k}": (
        "{s}",
        [
''' + "".join(f'            "{x}",\n' for x in ls) + '        ],\n    ),' for k, (s, ls) in MAILS.items())
put("shop/mail.py", f'''
"""Mails to customers. Nothing is sent while send = no in settings.ini."""
import smtplib
from email.message import EmailMessage

from shop import config

TEXTS = {{{body}
}}


def build(cust, kind, **values):
    subject, rows = TEXTS[kind]
    values["currency"] = config.CURRENCY
    m = EmailMessage()
    m["From"] = config.MAIL_SENDER
    m["To"] = cust["code"].lower() + "@customers.example"
    m["Subject"] = subject % values
    m.set_content("Dear " + cust["name"] + ",\\n\\n" + "\\n".join(r % values for r in rows) + "\\n\\nPellworth Parts\\n")
    return m


def send(cust, kind, **values):
    m = build(cust, kind, **values)
    if not config.MAIL_SEND:
        return m
    with smtplib.SMTP("localhost", timeout=10) as s:
        s.send_message(m)
    return m
''')

# ---------------------------------------------------------------- data
A = "North South East West Green Silver Golden River Harbour Summit Lotus Orchid Jade Coral Ocean Bright Prime Union Pacific Delta".split()
B = "Foods Dairy Textiles Packaging Steel Rubber Printing Plastics Timber Marine Farms Mills Glass Trading Bakery".split()
CITY = {"SG": [("Singapore", 1)], "MY": [("Johor Bahru", 2), ("Penang", 2), ("Ipoh", 2)], "TH": [("Bangkok", 3), ("Rayong", 3)],
        "VN": [("Hai Phong", 3), ("Da Nang", 3)], "ID": [("Batam", 2), ("Surabaya", 4)], "PH": [("Cebu", 4), ("Manila", 3)]}
start = datetime.date(2026, 1, 5)
seen, cust = set(), []
for i in range(120):
    while True:
        n = rnd.choice(A) + " " + rnd.choice(B)
        if n not in seen:
            seen.add(n)
            break
    cc = rnd.choices(list(CITY), [40, 25, 12, 9, 8, 6])[0]
    city, zone = rnd.choice(CITY[cc])
    cust.append(["C-%04d" % (100 + i * 3 + (i % 2)), n, city, cc, zone, rnd.choices("ABCD", [12, 28, 45, 15])[0],
                 rnd.choice([2000, 5000, 5000, 10000, 20000]), "", 1 if i in (17, 88) else 0])
codes = [c[0] for c in cust]
if "C-0417" not in codes:
    cust[105][0] = "C-0417"
cust.sort()
big = next(c for c in cust if c[0] == "C-0417")
big[1:9] = ["Northpier Dairy", "Johor Bahru", "MY", 2, "A", 20000, "", 0]
FAM = [("belts", "Tanaka Belts", ["V-belt", "Timing belt", "Flat belt", "Conveyor belt"], 6, 90), ("bearings", "Kestrel Bearings", ["Ball bearing", "Roller bearing", "Thrust bearing"], 4, 60),
       ("filters", "Lumen Filters", ["Oil filter", "Air filter", "Water filter"], 3, 45), ("motors", "Marlowe Motors", ["Gear motor", "Pump motor", "Fan motor"], 95, 620),
       ("seals", "Orbis Seals", ["Shaft seal", "O-ring set", "Lip seal"], 1, 14), ("valves", "Weldon Valves", ["Ball valve", "Check valve", "Relief valve"], 12, 160)]
WT = {"belts": (.1, 2.5), "bearings": (.1, 1.8), "filters": (.2, 1.5), "motors": (3, 24), "seals": (.01, .2), "valves": (.3, 4)}
part, n = [], 2200
for f, sup, names, lo, hi in FAM:
    for k in range(25):
        n += rnd.choice([1, 2, 3])
        price = round(rnd.uniform(lo, hi), 2)
        part.append(["PW-%d" % n, "%s %d mm (%s%d)" % (rnd.choice(names), rnd.choice([8, 10, 12, 16, 20, 25, 32, 40, 50]), sup[0], 1000 + n), f,
                     price, round(price / rnd.uniform(1.3, 1.7), 2), round(rnd.uniform(*WT[f]), 2), rnd.randint(2, 600 if f != "motors" else 40), sup])
part += [["PW-9001", "Service call, one hour", "service", 85.0, 40.0, 0.0, 9999, "Pellworth"], ["PW-9002", "Training, half a day", "service", 420.0, 150.0, 0.0, 9999, "Pellworth"]]
orders = []
day = start
for no in range(4101, 5301):
    day = start + datetime.timedelta(days=int((no - 4101) * 340 / 1200))
    while day.weekday() == 6:
        day += datetime.timedelta(days=1)
    c = big if rnd.random() < 0.005 else rnd.choices(cust, [3 if x[5] in "AB" else 1 for x in cust])[0]
    its = rnd.sample(part, rnd.choice([1, 1, 2, 2, 3, 5]))
    lines = [(p[0], 1 if p[2] in ("motors", "service") and rnd.random() < .7 else rnd.choice([1, 2, 4, 5, 6, 10, 12, 20, 25, 50, 100])) for p in its]
    orders.append((no, c[0], day.isoformat(), "%02d:%02d" % (rnd.randint(8, 17), rnd.choice([0, 5, 15, 20, 35, 40, 50])), int(rnd.random() < .12), lines))


def dump(name, head, rows):
    with open(OLD / "data" / (name + ".csv"), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(head)
        w.writerows(rows)


dump("customers", "code name city country zone grp credit last_order blocked".split(), cust)
dump("parts", "code name family price cost weight stock supplier".split(), part)

# prices come from the old system itself, so the data and the code agree
import os  # noqa: E402
import sys  # noqa: E402
import tempfile  # noqa: E402

sys.dont_write_bytecode = True
os.environ["PELLWORTH_DB"] = os.path.join(tempfile.mkdtemp(), "x.db")
sys.path.insert(0, str(OLD.resolve()))
from shop import carriers, orders as so, customers as scu  # noqa: E402

orow, lrow, inv, moves, last = [], [], [], [], {}
for no, c, d, clock, ex, lines in orders:
    r = so.quote(c, lines, bool(ex))
    age = (datetime.date(2026, 12, 14) - datetime.date.fromisoformat(d)).days
    st = "cancelled" if rnd.random() < .03 else "closed" if age > 60 else "sent" if age > 3 else "new"
    orow.append([no, c, d, clock, st, carriers.choose(scu.get(c)["zone"], bool(ex)).CODE, ex, r["total"]])
    for pos, x in enumerate(r["lines"], 1):
        lrow.append([no, pos, x["part"], x["qty"], x["unit"], x["disc"], x["amount"]])
        if st != "cancelled":
            moves.append([len(moves) + 1, d, x["part"], -x["qty"], "order %d" % no])
    last[c] = max(last.get(c, ""), d)
    if st in ("sent", "closed"):
        inv.append(["SIN-%s-%05d" % (d[:4], no), no, d, r["total"], int(age > 35 or rnd.random() < .4)])
for c in cust:
    c[7] = last.get(c[0], "2025-11-20")
dump("customers", "code name city country zone grp credit last_order blocked".split(), cust)
dump("orders", "no customer day clock status carrier express total".split(), orow)
dump("order_lines", "order_no pos part qty unit disc amount".split(), lrow)
dump("invoices", "no order_no day total paid".split(), inv)
dump("stock_moves", "id day part qty reason".split(), moves[-900:])
print("orders of C-0417:", sum(o[1] == "C-0417" for o in orow), "of", len(orow), "| customers", len(cust), len({c[0] for c in cust}))
