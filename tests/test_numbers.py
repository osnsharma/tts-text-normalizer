import unittest

from ttsnorm.numbers import int_to_words, number_to_words, ordinal_to_words


class IntTest(unittest.TestCase):
    def test_zero(self):
        self.assertEqual(int_to_words(0), "zero")

    def test_teens(self):
        self.assertEqual(int_to_words(13), "thirteen")

    def test_tens(self):
        self.assertEqual(int_to_words(20), "twenty")

    def test_tens_and_ones(self):
        self.assertEqual(int_to_words(21), "twenty one")

    def test_a_hundred(self):
        self.assertEqual(int_to_words(100), "one hundred")

    def test_a_hundred_and_one_has_no_and(self):
        self.assertEqual(int_to_words(101), "one hundred one")

    def test_nine_hundred_ninety_nine(self):
        self.assertEqual(int_to_words(999), "nine hundred ninety nine")

    def test_a_thousand(self):
        self.assertEqual(int_to_words(1000), "one thousand")

    def test_a_thousand_and_one(self):
        self.assertEqual(int_to_words(1001), "one thousand one")

    def test_twelve_thousand_three_hundred_forty_five(self):
        self.assertEqual(int_to_words(12345), "twelve thousand three hundred forty five")

    def test_a_million(self):
        self.assertEqual(int_to_words(1000000), "one million")

    def test_a_negative_number(self):
        self.assertEqual(int_to_words(-7), "minus seven")


class NumberToWordsTest(unittest.TestCase):
    def test_commas_are_ignored(self):
        self.assertEqual(number_to_words("1,299"), "one thousand two hundred ninety nine")

    def test_a_decimal_is_read_digit_by_digit(self):
        self.assertEqual(number_to_words("3.25"), "three point two five")

    def test_a_leading_decimal(self):
        self.assertEqual(number_to_words(".5"), "zero point five")

    def test_a_negative_decimal(self):
        self.assertEqual(number_to_words("-1.5"), "minus one point five")


class OrdinalTest(unittest.TestCase):
    def test_first(self):
        self.assertEqual(ordinal_to_words(1), "first")

    def test_second(self):
        self.assertEqual(ordinal_to_words(2), "second")

    def test_third(self):
        self.assertEqual(ordinal_to_words(3), "third")

    def test_twelfth(self):
        self.assertEqual(ordinal_to_words(12), "twelfth")

    def test_twenty_second(self):
        self.assertEqual(ordinal_to_words(22), "twenty second")

    def test_thirtieth(self):
        self.assertEqual(ordinal_to_words(30), "thirtieth")

    def test_one_hundred_fifth(self):
        self.assertEqual(ordinal_to_words(105), "one hundred fifth")


if __name__ == "__main__":
    unittest.main()
