# slo-as-code

Define service level objectives (SLOs) in code and check them before they reach production.

The skill tells Claude how to write indicators, objectives and burn-rate alerts. The
validator fails on the mistakes that are easy to make and hard to see:

| Gate | What it catches |
|---|---|
| Copied factor | The burn-rate factor 14.4 in a project whose SLO period is not 30 days |
| Rules have scenarios | A rule file that no promtool test names |
| Invisible first sample | A test counter that starts with a gap and then a value: `rate()` never sees those events, so the scenario passes whatever the rule says |
| promtool | Rule syntax and scenarios, when promtool is installed |
| Terraform | Format, validate and `terraform test`, when terraform is installed and the directory is initialised |

A gate that cannot run is reported as `skipped (not checked)`, never as passed.

## Use

Add `.slo-as-code.json` to the project root:

```json
{
  "periodDays": 28,
  "ruleFiles": ["prometheus/rules/*.yaml"],
  "ruleTests": ["prometheus/tests/*.test.yaml"],
  "terraformDir": "terraform"
}
```

Then:

```bash
python3 plugins/slo-as-code/checks/validate-slo.py --root /path/to/project
python3 plugins/slo-as-code/checks/validate-slo.py --factors 28
```

The validator uses the Python standard library only.

## Tests

```bash
bash plugins/slo-as-code/tests/run-tests.sh
```
