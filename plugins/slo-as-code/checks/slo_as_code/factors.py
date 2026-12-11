"""Burn-rate factors for an SLO period.

    factor = share of the error budget spent x period / window

The SRE Workbook (chapter 5, table 5-8) gives 14.4, 6, 3 and 1; those are this formula for
a 30-day period. Any other period has other numbers.
"""

import re

# (severity, share of the budget, long window in hours, short window)
ALERTS = [
    ("page", 0.02, 1, "5m"),
    ("page", 0.05, 6, "30m"),
    ("ticket", 0.10, 24, "2h"),
    ("ticket", 0.10, 72, "6h"),
]

THIRTY_DAY_FAST_FACTOR = re.compile(r"(?<![\d.])14\.4(?![\d.])")


def factor(budget_share, period_days, window_hours):
    if not 0 < budget_share <= 1:
        raise ValueError(f"budget share must be above 0 and at most 1, got {budget_share}")
    if period_days <= 0 or window_hours <= 0:
        raise ValueError("period and window must be positive")
    period_hours = period_days * 24
    if window_hours > period_hours:
        raise ValueError(f"a {window_hours} h window is longer than a {period_days}-day period")
    return round(budget_share * period_hours / window_hours, 4)


def table(period_days):
    return [
        {
            "severity": severity,
            "budget_share": share,
            "long_window_hours": hours,
            "short_window": short,
            "factor": factor(share, period_days, hours),
        }
        for severity, share, hours, short in ALERTS
    ]


def copied_factor_problems(text, period_days, path):
    """14.4 outside a comment, in a project whose period is not 30 days."""
    if period_days == 30:
        return []
    right = factor(0.02, period_days, 1)
    problems = []
    for number, line in enumerate(text.splitlines(), start=1):
        if line.lstrip().startswith("#"):
            continue
        if THIRTY_DAY_FAST_FACTOR.search(line):
            problems.append(
                f"{path}:{number}: 14.4 is the fast-burn factor of a 30-day period; "
                f"for {period_days} days it is {right:g} (2% of the budget in 1 h)"
            )
    return problems
