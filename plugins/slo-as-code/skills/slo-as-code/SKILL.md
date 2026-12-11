---
name: slo-as-code
description: Use when defining, changing or reviewing service level objectives (SLOs), error budgets or burn-rate alerts kept in code - Prometheus rule files, promtool rule tests, or Terraform grafana_slo resources - and before reporting such a change as complete.
---

# SLOs as Code

Define service level objectives in files that are reviewed and tested, and run the gates
before reporting a change complete.

## Configuration

Read `.slo-as-code.json` from the project root. It is required: without it nothing says
which files hold the SLOs. See `references/configuration.md`.

## Workflow

1. **Read the configuration.** Note `periodDays`: every factor depends on it.
2. **Write each indicator as bad events over all events**, counted at the edge. See `references/choosing.md`.
3. **Take the burn-rate factors from the period, never from memory.** Run the validator with `--factors`. See `references/burn-rates.md`.
4. **Write a scenario for every alert**: one that must fire and one that must stay quiet. See `references/testing.md`.
5. **Run the gates.** Do not report completion until they pass.

## Running the validator

The plugin ships a validator. Run it from the project root:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/checks/validate-slo.py" --root .
python3 "${CLAUDE_PLUGIN_ROOT}/checks/validate-slo.py" --factors 28
```

Exit 0 means no gate reported a problem. Exit 1 prints each problem on stderr. A gate that
could not run is printed as `skipped (not checked)`; treat that as unknown, never as a pass.

## Rules

- Never report an SLO change complete while a gate fails.
- A `skipped` gate is not a passing gate. Say which gate was skipped and why.
- Never write 14.4, 6, 3 or 1 as a burn-rate factor without checking the period: they are right for 30 days only.
- Never start a counter series in a test with `_` followed by a non-zero value. See `references/testing.md`.
- Never lower an objective to make an alert stop. Changing an objective is a decision for the people who own the service.
- State what was not verified: a rule that passes its scenarios has not been observed firing on real traffic.
