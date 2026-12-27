"""Who brings the boxes. A carrier only counts when it is in ACTIVE."""
from shop import config
from shop.carriers import bluevan, citybike, harbour, northair, riverline, swiftline

# the order matters: the first one that fits gets the job
ACTIVE = [swiftline, bluevan, citybike, harbour, northair, riverline]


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
