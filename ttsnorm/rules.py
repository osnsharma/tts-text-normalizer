"""The rules, in the order they run.

Order matters and is the design: currency before plain numbers, dates before
ordinals, times before both, so a rule only ever sees what earlier rules left
behind. Each handler returns the spoken form, or None when the text is genuinely
ambiguous. None means the text is left exactly as written and a warning is
recorded, because reading "St." as Saint when it meant Street is worse than
leaving a full stop in.
"""

import re

from .numbers import int_to_words, number_to_words, ordinal_to_words

MONTHS = (
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December",
)
MONTH_LOOKUP = {name.lower(): name for name in MONTHS}
MONTH_LOOKUP.update({name[:3].lower(): name for name in MONTHS})

CURRENCIES = {
    "₹": ("rupee", "paise", 100),
    "$": ("dollar", "cent", 100),
    "£": ("pound", "pence", 100),
    "€": ("euro", "cent", 100),
}

UNITS = {
    "kg": ("kilogram", "kilograms"),
    "km": ("kilometre", "kilometres"),
    "cm": ("centimetre", "centimetres"),
    "mm": ("millimetre", "millimetres"),
    "g": ("gram", "grams"),
    "ms": ("millisecond", "milliseconds"),
    "gb": ("gigabyte", "gigabytes"),
    "mb": ("megabyte", "megabytes"),
}

ABBREVIATIONS = {
    "dr.": "doctor",
    "mr.": "mister",
    "mrs.": "missus",
    "e.g.": "for example",
    "i.e.": "that is",
    "etc.": "et cetera",
    "vs.": "versus",
    "approx.": "approximately",
    "no.": "number",
}

AMBIGUOUS = {
    "st.": "could be Saint or Street",
}


def _currency(match):
    symbol = match.group("symbol")
    amount = match.group("amount")
    whole_unit, fraction_unit, base = CURRENCIES[symbol]
    whole, _, fraction = amount.partition(".")
    words = "%s %s" % (number_to_words(whole or "0"), whole_unit if whole == "1" else whole_unit + "s")
    if fraction:
        value = int(fraction.ljust(2, "0")[:2])
        if value:
            if value == 1:
                unit = fraction_unit
            elif fraction_unit in ("paise", "pence"):
                unit = fraction_unit
            else:
                unit = fraction_unit + "s"
            words += " %s %s" % (number_to_words(str(value)), unit)
    return words


def _rupee_words(match):
    return "%s rupees" % number_to_words(match.group("amount"))


def _percent(match):
    return "%s percent" % number_to_words(match.group("amount"))


def _time(match):
    hour = int(match.group("hour"))
    minute = int(match.group("minute"))
    suffix = (match.group("suffix") or "").replace(".", "").lower()
    if hour > 23 or minute > 59:
        return None
    words = int_to_words(hour)
    if minute == 0:
        words += " o'clock"
    elif minute < 10:
        words += " oh " + int_to_words(minute)
    else:
        words += " " + int_to_words(minute)
    if suffix in ("am", "pm"):
        words += " " + " ".join(suffix)
    return words


def _date_words(day, month, year):
    return "the %s of %s %s" % (ordinal_to_words(day), month, int_to_words(year))


def _date_named(match):
    month = MONTH_LOOKUP.get(match.group("month").lower())
    if month is None:
        return None
    return _date_words(int(match.group("day")), month, int(match.group("year")))


def _date_iso(match):
    year, month, day = int(match.group("year")), int(match.group("month")), int(match.group("day"))
    if not 1 <= month <= 12:
        return None
    return _date_words(day, MONTHS[month - 1], year)


def _ordinal(match):
    return ordinal_to_words(int(match.group("number")))


def _unit(match):
    amount = match.group("amount")
    unit = match.group("unit").lower()
    singular, plural = UNITS[unit]
    words = number_to_words(amount)
    return "%s %s" % (words, singular if amount in ("1", "1.0") else plural)


def _abbreviation(match):
    return ABBREVIATIONS[match.group(0).lower()]


def _ambiguous(match):
    return None


def _integer(match):
    return int_to_words(int(match.group("number")))


def _fraction(match):
    return None


# (name, pattern, handler). First match wins for a given span because earlier
# rules have already rewritten their spans to words.
RULES = (
    ("currency", re.compile(r"(?P<symbol>[₹$£€])\s?(?P<amount>\d[\d,]*(?:\.\d{1,2})?)"), _currency),
    ("currency-word", re.compile(r"\bRs\.?\s?(?P<amount>\d[\d,]*(?:\.\d{1,2})?)"), _rupee_words),
    ("percent", re.compile(r"(?P<amount>\d[\d,]*(?:\.\d+)?)\s?%"), _percent),
    ("time", re.compile(r"\b(?P<hour>\d{1,2}):(?P<minute>\d{2})\s?(?P<suffix>[ap]\.?m\.?)?\b"), _time),
    ("date-iso", re.compile(r"\b(?P<year>\d{4})-(?P<month>\d{2})-(?P<day>\d{2})\b"), _date_iso),
    ("date-named", re.compile(r"\b(?P<day>\d{1,2})\s+(?P<month>[A-Za-z]{3,9})\.?,?\s+(?P<year>\d{4})\b"), _date_named),
    ("fraction", re.compile(r"\b\d+/\d+\b"), _fraction),
    ("unit", re.compile(r"\b(?P<amount>\d+(?:\.\d+)?)\s?(?P<unit>kg|km|cm|mm|ms|gb|mb|g)\b"), _unit),
    ("ordinal", re.compile(r"\b(?P<number>\d+)(?:st|nd|rd|th)\b"), _ordinal),
    ("abbreviation", re.compile(r"\b(?:Dr|Mr|Mrs|e\.g|i\.e|etc|vs|approx|No)\.", re.IGNORECASE), _abbreviation),
    ("ambiguous-abbreviation", re.compile(r"\bSt\.", re.IGNORECASE), _ambiguous),
    ("integer", re.compile(r"\b(?P<number>\d[\d,]*)\b"), _integer),
)

AMBIGUITY_NOTES = {
    "fraction": "a fraction could be one half or a date; left as written",
    "ambiguous-abbreviation": "could be Saint or Street; left as written",
}
