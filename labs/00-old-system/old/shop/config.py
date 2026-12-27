"""Fixed values. settings.ini can replace some of them, see load()."""
import configparser
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(HERE, "data")
DB_FILE = os.environ.get("PELLWORTH_DB", os.path.join(HERE, "pellworth.db"))

CURRENCY = "USD"
BRANCH = "SIN"
PRINT_WIDTH = 72

# prices
MAX_DISCOUNT = 15
SMALL_ORDER = 40.00
SMALL_ORDER_FEE = 6.50

# delivery
CUTOFF = "16:00"

# customers
QUIET_DAYS = 365
RETURN_DAYS = 30

# credit
CREDIT_STEP = 125.00

CARRIERS_OFF = []
MAIL_SENDER = "orders@pellworth.example"
MAIL_SEND = False


def load():
    """Values from settings.ini replace the ones above."""
    global CURRENCY, BRANCH, PRINT_WIDTH, QUIET_DAYS, CARRIERS_OFF, MAIL_SENDER, MAIL_SEND
    p = configparser.ConfigParser()
    p.read(os.path.join(HERE, "settings.ini"))
    if p.has_section("shop"):
        s = p["shop"]
        CURRENCY = s.get("currency", CURRENCY)
        BRANCH = s.get("branch", BRANCH)
        PRINT_WIDTH = s.getint("print_width", PRINT_WIDTH)
        QUIET_DAYS = s.getint("quiet_days", QUIET_DAYS)
        CARRIERS_OFF = [x.strip() for x in s.get("carriers_off", "").split(",") if x.strip()]
    if p.has_section("mail"):
        MAIL_SENDER = p["mail"].get("sender", MAIL_SENDER)
        MAIL_SEND = p["mail"].getboolean("send", MAIL_SEND)


load()
