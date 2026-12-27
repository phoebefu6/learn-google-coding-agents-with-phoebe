"""One SQLite file. It is built from the CSV files in data/ when it does not exist yet."""
import csv
import os
import sqlite3

from shop import config

TABLES = {
    "customers": "code TEXT PRIMARY KEY, name TEXT, city TEXT, country TEXT, zone INTEGER, grp TEXT, "
                 "credit REAL, last_order TEXT, blocked INTEGER",
    "parts": "code TEXT PRIMARY KEY, name TEXT, family TEXT, price REAL, cost REAL, weight REAL, stock INTEGER, supplier TEXT",
    "orders": "no INTEGER PRIMARY KEY, customer TEXT, day TEXT, clock TEXT, status TEXT, carrier TEXT, express INTEGER, total REAL",
    "order_lines": "order_no INTEGER, pos INTEGER, part TEXT, qty INTEGER, unit REAL, disc REAL, amount REAL",
    "invoices": "no TEXT PRIMARY KEY, order_no INTEGER, day TEXT, total REAL, paid INTEGER",
    "stock_moves": "id INTEGER PRIMARY KEY, day TEXT, part TEXT, qty INTEGER, reason TEXT",
    "returns": "id INTEGER PRIMARY KEY, order_no INTEGER, part TEXT, qty INTEGER, day TEXT, state TEXT",
}

_conn = None


def connect():
    global _conn
    if _conn is None:
        new = not os.path.exists(config.DB_FILE)
        _conn = sqlite3.connect(config.DB_FILE)
        _conn.row_factory = sqlite3.Row
        if new:
            build(_conn)
    return _conn


def build(c):
    for name, cols in TABLES.items():
        c.execute("CREATE TABLE %s (%s)" % (name, cols))
        path = os.path.join(config.DATA, name + ".csv")
        if not os.path.exists(path):
            continue
        with open(path, newline="") as f:
            rows = list(csv.reader(f))
        marks = ",".join("?" * len(rows[0]))
        c.executemany("INSERT INTO %s (%s) VALUES (%s)" % (name, ",".join(rows[0]), marks), rows[1:])
    c.commit()


def all(sql, *args):
    return connect().execute(sql, args).fetchall()


def one(sql, *args):
    return connect().execute(sql, args).fetchone()


def run(sql, *args):
    c = connect()
    cur = c.execute(sql, args)
    c.commit()
    return cur
