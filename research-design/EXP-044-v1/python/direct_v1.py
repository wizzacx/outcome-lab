"""Operator-authored mapping, independently maintained for vocabulary v1."""
from validation import Invalid


def translate(record):
    expected = {"equipment", "starts", "ends", "price_cents", "ccy", "operation"}
    if not isinstance(record, dict) or record.keys() != expected:
        raise Invalid("record fields")
    if record["operation"] != "hold":
        raise Invalid("unknown operation")
    return {
        "action": "reserve",
        "resource": record["equipment"],
        "start": record["starts"],
        "end": record["ends"],
        "minor": record["price_cents"],
        "currency": record["ccy"],
    }
