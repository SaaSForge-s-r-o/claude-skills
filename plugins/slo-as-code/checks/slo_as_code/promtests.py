"""Finds promtool test series that prove nothing.

rate() and increase() need two samples, so they cannot see the first sample of a series
that has just appeared. A counter written as '_x2880 300+0x600' (absent, then 300) looks
like "300 errors" to a reader and like "no errors" to the rule under test. The scenario
then passes whatever the rule says. Start the series at 0 instead: '0x2880 300+0x600'.
"""

import re

SERIES = re.compile(r"^\s*-?\s*series:\s*(.+?)\s*$")
VALUES = re.compile(r"^\s*values:\s*(.+?)\s*$")
METRIC_NAME = re.compile(r"^[a-zA-Z_:][a-zA-Z0-9_:]*")
GAP = re.compile(r"^_(x\d+)?$")
LEADING_NUMBER = re.compile(r"^[-+]?(\d+\.?\d*|\.\d+)([eE][-+]?\d+)?")
COUNTER_SUFFIXES = ("_total", "_count", "_sum", "_bucket")


def _unquote(raw):
    if len(raw) >= 2 and raw[0] == raw[-1] and raw[0] in "'\"":
        return raw[1:-1]
    return raw


def _first_value_after_gap(values):
    """The first real value if the series starts with a gap, else None. Raises ValueError."""
    tokens = values.split()
    gaps = 0
    while gaps < len(tokens) and GAP.match(tokens[gaps]):
        gaps += 1
    if gaps == 0 or gaps == len(tokens) or tokens[gaps] == "stale":
        return None
    match = LEADING_NUMBER.match(tokens[gaps])
    if not match:
        raise ValueError(tokens[gaps])
    return float(match.group(0))


def invisible_first_sample_problems(text, path):
    problems = []
    pending = None  # (series, line number) waiting for its values
    for number, line in enumerate(text.splitlines(), start=1):
        if line.lstrip().startswith("#"):
            continue
        series = SERIES.match(line)
        if series:
            if pending:
                problems.append(f"{path}:{pending[1]}: series {pending[0]} has no values line")
            pending = (_unquote(series.group(1)), number)
            continue
        values = VALUES.match(line)
        if not values or not pending:
            continue
        name, _ = pending
        pending = None
        metric = METRIC_NAME.match(name)
        if not metric or not metric.group(0).endswith(COUNTER_SUFFIXES):
            continue
        try:
            first = _first_value_after_gap(_unquote(values.group(1)))
        except ValueError as exc:
            problems.append(f"{path}:{number}: cannot read the values of {name}: {exc}")
            continue
        if first:
            problems.append(
                f"{path}:{number}: counter {name} appears with {first:g} after a gap; "
                "rate() cannot see the first sample of a new series, so these events are "
                "not counted. Start the series at 0 instead of '_'."
            )
    if pending:
        problems.append(f"{path}:{pending[1]}: series {pending[0]} has no values line")
    return problems
