"""Small helpers. Some of these exist twice in other files."""
import datetime
import math

DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def day(text):
    return datetime.datetime.strptime(text, "%Y-%m-%d").date()


def today():
    return datetime.date.today()


def days_between(a, b):
    return (day(b) - day(a)).days


def round_cent(x):
    """Half a cent goes up."""
    return math.floor(x * 100 + 0.5 + 1e-9) / 100.0


def money(x):
    return "{:,.2f}".format(x)


def line(width=72, ch="-"):
    return ch * width


def cell(text, width, right=False):
    text = str(text)[:width]
    return text.rjust(width) if right else text.ljust(width)


def clock_minutes(text):
    h, m = text.split(":")
    return int(h) * 60 + int(m)


def yes(text):
    return str(text).strip().lower() in ("y", "yes", "1", "true")
