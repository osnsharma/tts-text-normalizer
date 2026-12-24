import unittest

from ttsnorm.normalize import normalize


def spoken(text):
    return normalize(text).spoken


class CurrencyTest(unittest.TestCase):
    def test_rupees_and_paise(self):
        self.assertEqual(spoken("₹1,299.50"), "one thousand two hundred ninety nine rupees fifty paise")

    def test_paise_is_not_pluralised(self):
        self.assertNotIn("paises", spoken("₹10.50"))

    def test_a_single_rupee_is_singular(self):
        self.assertEqual(spoken("₹1"), "one rupee")

    def test_dollars_and_cents(self):
        self.assertEqual(spoken("$12.05"), "twelve dollars five cents")

    def test_a_single_cent(self):
        self.assertEqual(spoken("$0.01"), "zero dollars one cent")

    def test_the_rs_form(self):
        self.assertEqual(spoken("Rs. 500"), "five hundred rupees")

    def test_a_whole_amount_has_no_fraction_part(self):
        self.assertEqual(spoken("₹40"), "forty rupees")


class PercentTest(unittest.TestCase):
    def test_a_whole_percent(self):
        self.assertEqual(spoken("40%"), "forty percent")

    def test_a_decimal_percent(self):
        self.assertEqual(spoken("12.5%"), "twelve point five percent")

    def test_a_space_before_the_sign(self):
        self.assertEqual(spoken("7 %"), "seven percent")


class TimeTest(unittest.TestCase):
    def test_afternoon(self):
        self.assertEqual(spoken("3:30pm"), "three thirty p m")

    def test_on_the_hour(self):
        self.assertEqual(spoken("9:00 am"), "nine o'clock a m")

    def test_just_after_the_hour(self):
        self.assertEqual(spoken("9:05"), "nine oh five")

    def test_twenty_four_hour(self):
        self.assertEqual(spoken("15:45"), "fifteen forty five")

    def test_an_impossible_time_is_left_alone(self):
        self.assertEqual(spoken("99:99"), "99:99")


class DateTest(unittest.TestCase):
    def test_a_named_month(self):
        self.assertEqual(spoken("24 Dec 2026"), "the twenty fourth of December two thousand twenty six")

    def test_a_full_month_name(self):
        self.assertIn("of December", spoken("24 December 2026"))

    def test_an_iso_date(self):
        self.assertEqual(spoken("2027-01-31"), "the thirty first of January two thousand twenty seven")

    def test_an_unknown_month_is_left_alone(self):
        self.assertEqual(spoken("24 Foo 2026"), "24 Foo 2026")


class UnitTest(unittest.TestCase):
    def test_kilograms(self):
        self.assertEqual(spoken("2kg"), "two kilograms")

    def test_grams(self):
        self.assertEqual(spoken("250g"), "two hundred fifty grams")

    def test_one_unit_is_singular(self):
        self.assertEqual(spoken("1kg"), "one kilogram")

    def test_a_decimal_distance(self):
        self.assertEqual(spoken("3.2km"), "three point two kilometres")

    def test_milliseconds(self):
        self.assertEqual(spoken("250ms"), "two hundred fifty milliseconds")


class AbbreviationTest(unittest.TestCase):
    def test_doctor(self):
        self.assertEqual(spoken("Dr. Rao"), "doctor Rao")

    def test_for_example(self):
        self.assertEqual(spoken("e.g. this"), "for example this")

    def test_etcetera(self):
        self.assertEqual(spoken("a, b, etc."), "a, b, et cetera")


class AmbiguityTest(unittest.TestCase):
    def test_st_is_left_alone_with_a_warning(self):
        result = normalize("Main St.")
        self.assertEqual(result.spoken, "Main St.")
        self.assertEqual(result.warnings[0].rule, "ambiguous-abbreviation")

    def test_a_fraction_is_left_alone_with_a_warning(self):
        result = normalize("add 1/2 cup")
        self.assertEqual(result.spoken, "add 1/2 cup")
        self.assertEqual(result.warnings[0].rule, "fraction")

    def test_a_warning_says_what_was_skipped(self):
        self.assertIn("Saint or Street", normalize("St. John").warnings[0].note)


class WholeTextTest(unittest.TestCase):
    def test_an_ordinal(self):
        self.assertEqual(spoken("the 1st slot"), "the first slot")

    def test_a_plain_integer(self):
        self.assertEqual(spoken("1024 items"), "one thousand twenty four items")

    def test_a_product_code_is_not_read_out(self):
        self.assertEqual(spoken("code SAVE20"), "code SAVE20")

    def test_whitespace_is_collapsed(self):
        self.assertEqual(spoken("a   b"), "a b")

    def test_text_with_nothing_to_do_is_unchanged(self):
        self.assertEqual(spoken("hello there"), "hello there")

    def test_the_spoken_text_is_stable_under_a_second_pass(self):
        once = spoken("Your 2kg order of ₹1,299.50 ships on 24 Dec 2026 at 3:30pm.")
        self.assertEqual(spoken(once), once)

    def test_every_rewrite_is_traced(self):
        result = normalize("2kg on 24 Dec 2026")
        self.assertEqual([entry.rule for entry in result.trace], ["date-named", "unit"])
        self.assertEqual(result.trace[1].written, "2kg")
        self.assertEqual(result.trace[1].spoken, "two kilograms")

    def test_the_trace_and_the_warnings_cover_every_change(self):
        result = normalize("₹5 and 3kg and 1/2 cup")
        self.assertEqual(len(result.trace), 2)
        self.assertEqual(len(result.warnings), 1)


if __name__ == "__main__":
    unittest.main()
