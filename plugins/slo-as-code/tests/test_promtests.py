import unittest

import _path  # noqa: F401
from slo_as_code.promtests import invisible_first_sample_problems as check


def case(series, values):
    return f"    input_series:\n      - series: '{series}'\n        values: '{values}'\n"


class TestInvisibleFirstSample(unittest.TestCase):
    def test_a_counter_that_appears_with_a_value_is_a_problem(self):
        problems = check(case('http_requests_total{code="503"}', "_x2880 300+0x600"), "t.yaml")
        self.assertEqual(len(problems), 1)
        self.assertIn("t.yaml:3", problems[0])
        self.assertIn("300", problems[0])

    def test_a_counter_that_exists_at_zero_first_is_fine(self):
        self.assertEqual(check(case('http_requests_total{code="503"}', "0x2880 300+0x600"), "t.yaml"), [])

    def test_a_counter_that_appears_at_zero_is_fine(self):
        self.assertEqual(check(case("http_requests_total", "_x10 0+5x10"), "t.yaml"), [])

    def test_a_counter_without_a_gap_is_fine(self):
        self.assertEqual(check(case("http_requests_total", "300+300x60"), "t.yaml"), [])

    def test_histogram_parts_are_counters_too(self):
        for name in ("d_seconds_bucket", "d_seconds_count", "d_seconds_sum"):
            self.assertEqual(len(check(case(name, "_ _ 7+1x5"), "t.yaml")), 1, name)

    def test_a_gauge_is_left_alone(self):
        self.assertEqual(check(case("queue_depth", "_x10 300+0x5"), "t.yaml"), [])

    def test_a_series_that_is_only_gaps_or_goes_stale_is_fine(self):
        self.assertEqual(check(case("http_requests_total", "_x10"), "t.yaml"), [])
        self.assertEqual(check(case("http_requests_total", "_x10 stale"), "t.yaml"), [])

    def test_double_quotes_and_no_quotes_are_read(self):
        text = '      - series: "a_total"\n        values: "_x3 5+0x3"\n      - series: b_total\n        values: _x3 5+0x3\n'
        self.assertEqual(len(check(text, "t.yaml")), 2)

    def test_values_that_cannot_be_read_are_a_problem_not_a_pass(self):
        problems = check(case("http_requests_total", "_x10 lots"), "t.yaml")
        self.assertEqual(len(problems), 1)
        self.assertIn("cannot read", problems[0])

    def test_a_series_without_values_is_a_problem_not_a_pass(self):
        text = "      - series: 'a_total'\n      - series: 'b_total'\n        values: '0+1x5'\n"
        problems = check(text, "t.yaml")
        self.assertEqual(len(problems), 1)
        self.assertIn("a_total", problems[0])
        self.assertIn("no values", problems[0])

    def test_a_trailing_series_without_values_is_a_problem(self):
        self.assertEqual(len(check("      - series: 'a_total'\n", "t.yaml")), 1)


if __name__ == "__main__":
    unittest.main()
