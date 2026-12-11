import unittest

import _path  # noqa: F401
from slo_as_code.factors import copied_factor_problems, factor, table


class TestFactor(unittest.TestCase):
    def test_thirty_days_gives_the_workbook_numbers(self):
        self.assertEqual([row["factor"] for row in table(30)], [14.4, 6.0, 3.0, 1.0])

    def test_twenty_eight_days_gives_smaller_numbers(self):
        self.assertEqual([row["factor"] for row in table(28)], [13.44, 5.6, 2.8, 0.9333])

    def test_factor_is_share_times_period_over_window(self):
        self.assertAlmostEqual(factor(0.02, 7, 1), 3.36)

    def test_a_window_longer_than_the_period_is_refused(self):
        with self.assertRaises(ValueError):
            factor(0.10, 2, 72)

    def test_nonsense_inputs_are_refused(self):
        for share, days, hours in [(0, 28, 1), (1.5, 28, 1), (0.02, 0, 1), (0.02, 28, 0)]:
            with self.assertRaises(ValueError):
                factor(share, days, hours)


class TestCopiedFactor(unittest.TestCase):
    RULE = "expr: slo:error_ratio:rate1h > (14.4 * slo:error_budget:ratio)\n"

    def test_the_thirty_day_factor_in_a_twenty_eight_day_file_is_a_problem(self):
        problems = copied_factor_problems(self.RULE, 28, "rules.yaml")
        self.assertEqual(len(problems), 1)
        self.assertIn("rules.yaml:1", problems[0])
        self.assertIn("13.44", problems[0])

    def test_the_same_line_is_fine_for_a_thirty_day_period(self):
        self.assertEqual(copied_factor_problems(self.RULE, 30, "rules.yaml"), [])

    def test_a_comment_may_mention_the_number(self):
        text = "# the workbook's 14.4 is for 30 days\n  # 14.4 again\nexpr: a > 13.44 * b\n"
        self.assertEqual(copied_factor_problems(text, 28, "rules.yaml"), [])

    def test_a_longer_number_is_not_mistaken_for_it(self):
        text = "expr: a > 114.4 * b\nexpr: a > 14.45 * b\nexpr: a > 0.14.4\n"
        self.assertEqual(copied_factor_problems(text, 28, "rules.yaml"), [])


if __name__ == "__main__":
    unittest.main()
