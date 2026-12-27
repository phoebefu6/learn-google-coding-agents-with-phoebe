"""Mails to customers. Nothing is sent while send = no in settings.ini."""
import smtplib
from email.message import EmailMessage

from shop import config

TEXTS = {
    "order_ok": (
        "Your order %(no)s",
        [
            "Thank you for your order %(no)s.",
            "The total is %(total).2f %(currency)s.",
            "It leaves our warehouse on %(leaves)s.",
        ],
    ),
    "order_held": (
        "Your order %(no)s has to wait",
        [
            "We received your order %(no)s, but we cannot send it yet.",
            "Reason: %(why)s.",
            "Please call us.",
        ],
    ),
    "sent": (
        "Order %(no)s is on its way",
        [
            "Your order %(no)s left today.",
            "Carrier: %(carrier)s.",
        ],
    ),
    "return_ok": (
        "Your return for order %(no)s",
        [
            "We received your parts.",
            "You get a credit note within 10 days.",
        ],
    ),
    "return_no": (
        "Your return for order %(no)s",
        [
            "We cannot take these parts back.",
            "Reason: %(why)s.",
        ],
    ),
    "reminder1": (
        "Invoice %(no)s",
        [
            "Maybe you forgot invoice %(no)s over %(total).2f %(currency)s.",
            "Please pay it in the next 14 days.",
        ],
    ),
    "reminder2": (
        "Second letter: invoice %(no)s",
        [
            "Invoice %(no)s is still open.",
            "Please pay %(total).2f %(currency)s now.",
            "Until then we hold your new orders.",
        ],
    ),
}


def build(cust, kind, **values):
    subject, rows = TEXTS[kind]
    values["currency"] = config.CURRENCY
    m = EmailMessage()
    m["From"] = config.MAIL_SENDER
    m["To"] = cust["code"].lower() + "@customers.example"
    m["Subject"] = subject % values
    m.set_content("Dear " + cust["name"] + ",\n\n" + "\n".join(r % values for r in rows) + "\n\nPellworth Parts\n")
    return m


def send(cust, kind, **values):
    m = build(cust, kind, **values)
    if not config.MAIL_SEND:
        return m
    with smtplib.SMTP("localhost", timeout=10) as s:
        s.send_message(m)
    return m
