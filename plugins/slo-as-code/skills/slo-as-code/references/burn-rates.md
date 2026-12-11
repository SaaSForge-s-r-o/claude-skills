# Burn rates

Burn rate = error ratio / error budget. At 1, the budget lasts exactly one period.

Alert on how much of the budget was spent in a window:

    factor = share of the budget spent x period / window

| Severity | Budget spent | Long window | Short window | 30 days | 28 days |
|---|---|---|---|---|---|
| page | 2% | 1h | 5m | 14.4 | 13.44 |
| page | 5% | 6h | 30m | 6 | 5.6 |
| ticket | 10% | 1d | 2h | 3 | 2.8 |
| ticket | 10% | 3d | 6h | 1 | 0.9333 |

The 30-day column is table 5-8 of the SRE Workbook, chapter 5. For any other period, print
the factors:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/checks/validate-slo.py" --factors 28
```

An alert condition needs both windows above the factor: the long window says enough budget
is gone, the short window says it is still happening, so the alert ends soon after the
errors end.

## What to expect, so that a correct alert is not "fixed"

- A total outage pages after about 4 minutes plus the rule's `for`.
- After an outage shorter than 10 minutes, the page ends when the 5-minute window is clean.
- After a longer outage the page stays up to 30 minutes: 5% of the budget went in 6 hours.
- On a system with little history, long windows hold little healthy traffic. Alerts fire
  sooner and last longer until the windows have filled. This is not a bug in the rule.
