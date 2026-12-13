import os


def database_path():
    return os.getenv("SPLITBILL_DB", os.getenv("DB_PATH", "splitbill.db"))


def currency_label():
    # Copied into notifications.py as well. One of them is usually stale.
    return os.getenv("SPLITBILL_CURRENCY", "Rs")
