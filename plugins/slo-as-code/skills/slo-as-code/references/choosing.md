# Choosing indicators and objectives

- **Count events; do not average.** An indicator is bad events divided by all events
  (or good over all). Averages hide the slow tail.
- **Measure at the edge.** Take the counts from the load balancer or proxy. An application
  that is down reports nothing, and "no errors" looks like a perfect hour.
- **Make the top and the bottom count the same requests.** The bad-event selector is the
  total selector plus one condition. Different selectors give a ratio that is quietly wrong.
- **Guard the empty numerator.** While no request has failed, no 5xx series exists and the
  ratio is absent, not 0. Write `(sum(rate(errors[5m])) or vector(0)) / sum(rate(total[5m]))`.
- **Use one period for every SLO of a service**, in whole weeks, so that every window holds
  the same number of weekends and budgets can be compared.
- **Do not read the objective off last month's graph.** State what the budget means in
  failed requests and in minutes, and let the owners of the service agree to that.
- **Few SLOs.** If nobody would change a plan because of it, it is a dashboard.

## What an objective allows

Budget as full downtime = (1 - objective) x period.

| Objective | 28 days |
|---|---|
| 99% | 6 h 43 min |
| 99.5% | 3 h 22 min |
| 99.9% | 40 min |
| 99.99% | 4 min |
| 99.999% | 24 s |

At 99.99% and above, a total outage spends the whole budget faster than an alert can be
evaluated, routed and read. Such an objective is defended by redundancy and automatic
failover; burn-rate alerts there catch partial failures, not outages.
