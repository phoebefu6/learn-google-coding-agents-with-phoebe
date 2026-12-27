"""What delivery costs, and when an order leaves."""
import datetime

from shop import config
from shop.util import clock_minutes, round_cent

# zone: (first 5 kg, every kg after that)
ZONES = {1: (7.50, 0.60), 2: (14.00, 1.10), 3: (22.00, 1.85), 4: (31.00, 2.60)}

FREE_FROM = {1: 400.00, 2: 750.00}

# The van goes round Singapore on Saturday too
WORK_DAYS = {1: (0, 1, 2, 3, 4, 5)}
OTHER_DAYS = (0, 1, 2, 3, 4)

# the warehouse closes earlier since the move to Tuas
EARLIER = 30


def cost(cust, weight, goods, express=False):
    zone = cust["zone"]
    first, more = ZONES[zone]
    if zone in FREE_FROM and goods >= FREE_FROM[zone] and not express:
        return 0.0
    c = first
    if weight > 5:
        c = c + (weight - 5) * more
    if express:
        c = c * 1.6
    return round_cent(c)


def leaves(cust, day, clock):
    """The day on which an order leaves the warehouse."""
    days = WORK_DAYS.get(cust["zone"], OTHER_DAYS)
    if clock_minutes(clock) >= clock_minutes(config.CUTOFF) - EARLIER:
        day = day + datetime.timedelta(days=1)
    while day.weekday() not in days:
        day = day + datetime.timedelta(days=1)
    return day
