# Configuration

## `.slo-as-code.json`

Required, at the project root.

```json
{
  "periodDays": 28,
  "ruleFiles": ["prometheus/rules/*.yaml"],
  "ruleTests": ["prometheus/tests/*.test.yaml"],
  "terraformDir": "terraform"
}
```

| Key | Required | Meaning |
|---|---|---|
| `periodDays` | yes | The SLO period (rolling window) in days. A positive whole number. |
| `ruleFiles` | no | Glob patterns of Prometheus rule files that hold SLO rules. |
| `ruleTests` | no | Glob patterns of promtool rule test files. |
| `terraformDir` | no | Directory with the Terraform that declares SLOs, relative to the root. |

An unknown key, a pattern that matches no file, or a `terraformDir` that is not a directory
is an error. The validator never guesses.

## Gates

| Gate | Fails when | Needs |
|---|---|---|
| Copied factor | A rule file contains 14.4 outside a comment and `periodDays` is not 30 | nothing |
| Rules have scenarios | No test file names a rule file under `rule_files` | nothing |
| Invisible first sample | A counter series in a test starts with a gap and then a non-zero value | nothing |
| Rule syntax | `promtool check rules` fails | promtool |
| Scenarios | `promtool test rules` fails | promtool |
| Terraform format | `terraform fmt -check -recursive` fails | terraform |
| Terraform validate and test | `terraform validate` or `terraform test` fails | terraform, an initialised directory |

A gate whose tool is missing, or whose Terraform directory is not initialised, is reported
as `skipped (not checked)`. `--no-tools` skips every gate that needs a tool, and says so.
