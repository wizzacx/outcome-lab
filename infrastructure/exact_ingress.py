#!/usr/bin/env python3
"""Strict lossless JSON-number normalization at the local ingress boundary."""
from decimal import Decimal, DecimalException
import json
import sys


SAFE = Decimal(2**53 - 1)
MAX_DEPTH = 64
MAX_INPUT = 64 * 1024
MAX_EXPONENT = 10000


class InvalidJSON(ValueError):
    """This experimental boundary cannot safely accept the request."""


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise InvalidJSON("duplicate member")
        result[key] = value
    return result


def reject_constant(value):
    raise InvalidJSON("non-JSON number: " + value)


def exact_decimal(token):
    # The lexer guarantees a JSON number token. Bound the exponent
    # lexically before Decimal conversion, including zero mantissas.
    _mantissa, separator, exponent = token.lower().partition("e")
    if separator:
        magnitude = exponent.lstrip("+-").lstrip("0") or "0"
        if len(magnitude) > 5 or int(magnitude) > MAX_EXPONENT:
            raise InvalidJSON("exponent exceeds maximum")
    return Decimal(token)


def scalar_text(value):
    # JSON escaped lone surrogates survive Python's default parser but are
    # forbidden by our interoperable scalar-value boundary.
    if any(0xD800 <= ord(char) <= 0xDFFF for char in value):
        raise InvalidJSON("unpaired Unicode surrogate")
    return value


def normalize_tree(value, depth=0):
    if isinstance(value, dict):
        if depth >= MAX_DEPTH:
            raise InvalidJSON("nesting exceeds maximum")
        return {scalar_text(key): normalize_tree(child, depth + 1) for key, child in value.items()}
    if isinstance(value, list):
        if depth >= MAX_DEPTH:
            raise InvalidJSON("nesting exceeds maximum")
        return [normalize_tree(child, depth + 1) for child in value]
    if isinstance(value, Decimal):
        # Compare the original exact Decimal with its integral value.
        # Range checking precedes int conversion, avoiding enormous ints.
        if not value.is_finite() or not -SAFE <= value <= SAFE:
            raise InvalidJSON("number is nonfinite or outside safe range")
        if value != value.to_integral_value():
            raise InvalidJSON("number is not mathematically an integer")
        return int(value)
    if isinstance(value, str):
        return scalar_text(value)
    # Strings, null and booleans are unchanged. No business-specific
    # normalization, field remapping, or authority decision occurs here.
    return value


def normalize_request(raw):
    try:
        if len(raw) > MAX_INPUT:
            raise InvalidJSON("request exceeds maximum size")
        request = json.loads(
            raw.decode("utf-8", errors="strict"),
            parse_int=exact_decimal,
            parse_float=exact_decimal,
            parse_constant=reject_constant,
            object_pairs_hook=unique_object,
        )
        if not isinstance(request, dict):
            raise InvalidJSON("request root is not an object")
        return normalize_tree(request)
    except (ValueError, UnicodeError, DecimalException, OverflowError, RecursionError):
        return None


def main():
    result = normalize_request(sys.stdin.buffer.read(MAX_INPUT + 1))
    # Deterministic local JSON serialization, not an RFC 8785 implementation.
    print(json.dumps(result, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False))


if __name__ == "__main__":
    main()
