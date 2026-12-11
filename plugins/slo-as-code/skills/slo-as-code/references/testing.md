# Testing SLO rules

Every alert gets at least two promtool scenarios: one where it must fire and one where it
must stay quiet. Useful set for an availability SLO:

| Scenario | Expectation |
|---|---|
| Healthy traffic | No alert; the error ratio is 0, not absent |
| Total outage | Pages within ten minutes, not within three |
| One-minute blip | Pages nobody |
| Small constant error rate for a day | Opens a ticket, never pages |
| Short outage ends | The page ends within ten minutes |

Start each scenario with enough healthy history to fill the windows it tests.

## The invisible first sample

`rate()` and `increase()` need two samples. They cannot see the first sample of a series
that has just appeared.

```yaml
# Proves nothing: the 300 errors are the first sample, so rate() sees none.
- series: 'http_requests_total{code="503"}'
  values: '_x2880 300+0x600'

# Counts them: the series exists at 0 first.
- series: 'http_requests_total{code="503"}'
  values: '0x2880 300+0x600'
```

A scenario written the first way passes whatever the rule says. The validator reports it.

## Check that a test can fail

After writing scenarios, break the rule on a copy (change a factor, a `for`, a budget) and
run the scenarios against the copy. A scenario that still passes is not testing that part.

## Short windows end alerts

A scenario that checks "no alert" only long after the event can miss an alert that fired
and ended in between. Check at the minutes just after `for` has elapsed as well.

## Terraform

`terraform test` with `mock_provider` checks a definition offline: the query is a ratio,
both sides use the same selector, the objective is in the agreed range, the window is whole
weeks, alerts exist. It checks the definition only, not that the metric exists.
