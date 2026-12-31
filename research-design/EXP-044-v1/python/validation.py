"""Closed canonical reservation boundary shared by this operator's adapters."""
import datetime
import re


class Invalid(ValueError):
    pass


TIMESTAMP = re.compile(
    r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(Z|([+-])([0-9]{2}):([0-9]{2}))"
)
RESOURCE = re.compile(r"[A-Za-z0-9-]+")


def timestamp(value):
    if not isinstance(value, str) or not (match := TIMESTAMP.fullmatch(value)):
        raise Invalid("timestamp format")
    if match[1] != "Z" and (int(match[3]) > 14 or int(match[4]) > 59 or (int(match[3]) == 14 and int(match[4]) != 0)):
        raise Invalid("offset")
    try:
        instant = datetime.datetime.fromisoformat(value).astimezone(datetime.timezone.utc)
        return instant.isoformat(timespec="seconds").replace("+00:00", "Z")
    except (ValueError, OverflowError) as exc:
        raise Invalid("timestamp date") from exc


def canonicalize(terms):
    if terms.keys() != {"action", "resource", "start", "end", "currency", "minor"}:
        raise Invalid("terms keys")
    if terms["action"] != "reserve" or terms["currency"] != "CAD":
        raise Invalid("action/currency")
    resource = terms["resource"]
    if not isinstance(resource, str) or not RESOURCE.fullmatch(resource):
        raise Invalid("resource")
    amount = terms["minor"]
    if type(amount) is not int or not (0 <= amount <= 2**53 - 1):
        raise Invalid("amount")
    start, end = timestamp(terms["start"]), timestamp(terms["end"])
    if start >= end:
        raise Invalid("non-positive duration")
    return {**terms, "start": start, "end": end}
