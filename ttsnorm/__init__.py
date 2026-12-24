"""Turn written text into what a speech synthesiser should say."""

from .normalize import Result, Trace, normalize
from .numbers import int_to_words, number_to_words, ordinal_to_words

__all__ = ["Result", "Trace", "int_to_words", "normalize", "number_to_words", "ordinal_to_words"]
