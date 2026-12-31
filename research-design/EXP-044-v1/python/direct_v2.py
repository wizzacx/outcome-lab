"""Operator-authored mapping, independently maintained for vocabulary v2."""
from validation import Invalid


def translate(record):
    expected = {"asset", "from", "to", "price_minor", "currency", "verb"}
    if not isinstance(record, dict) or record.keys() != expected:
        raise Invalid("record fields")
    if record["verb"] != "reserve-slot":
        raise Invalid("unknown verb")
    return {
        "action": "reserve",
        "resource": record["asset"],
        "start": record["from"],
        "end": record["to"],
        "minor": record["price_minor"],
        "currency": record["currency"],
    }
