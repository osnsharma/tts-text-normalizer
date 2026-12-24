"""Numbers as words, and ordinals, the way they are spoken.

Written for reading aloud: no "and" between hundreds and tens, thousands
grouped in threes, and decimals read digit by digit after the point because
that is how people say them.
"""

ONES = (
    "zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine",
    "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen",
    "seventeen", "eighteen", "nineteen",
)
TENS = ("", "", "twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety")
SCALES = ("", "thousand", "million", "billion")

ORDINAL_WORDS = {
    "one": "first", "two": "second", "three": "third", "five": "fifth",
    "eight": "eighth", "nine": "ninth", "twelve": "twelfth",
}


def _under_hundred(value):
    if value < 20:
        return ONES[value]
    tens, ones = divmod(value, 10)
    return TENS[tens] if ones == 0 else "%s %s" % (TENS[tens], ONES[ones])


def _under_thousand(value):
    hundreds, rest = divmod(value, 100)
    parts = []
    if hundreds:
        parts.append("%s hundred" % ONES[hundreds])
    if rest:
        parts.append(_under_hundred(rest))
    return " ".join(parts)


def int_to_words(value):
    """Whole numbers up to 999,999,999,999."""
    number = int(value)
    if number < 0:
        return "minus " + int_to_words(-number)
    if number == 0:
        return "zero"
    groups = []
    scale = 0
    while number:
        number, chunk = divmod(number, 1000)
        if chunk:
            words = _under_thousand(chunk)
            if SCALES[scale]:
                words += " " + SCALES[scale]
            groups.append(words)
        scale += 1
    return " ".join(reversed(groups))


def number_to_words(text):
    """A number as written, including a decimal point."""
    text = text.strip().replace(",", "")
    if text.startswith("-"):
        return "minus " + number_to_words(text[1:])
    if "." in text:
        whole, _, fraction = text.partition(".")
        spoken = int_to_words(whole or "0") + " point"
        return spoken + " " + " ".join(ONES[int(digit)] for digit in fraction)
    return int_to_words(text)


def ordinal_to_words(value):
    """1 -> first, 22 -> twenty second, 105 -> one hundred fifth."""
    number = int(value)
    if number == 0:
        return "zeroth"
    base = int_to_words(number)
    head, _, last = base.rpartition(" ")
    tail = ORDINAL_WORDS.get(last)
    if tail is None:
        if last.endswith("y"):
            tail = last[:-1] + "ieth"
        elif last.endswith("t") or last.endswith("d") or last.endswith("h") or last.endswith("n"):
            tail = last + "th"
        else:
            tail = last + "th"
    return (head + " " + tail) if head else tail
