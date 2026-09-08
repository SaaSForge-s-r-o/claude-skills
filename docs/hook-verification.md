# Verification record

## Status: INCOMPLETE — blocking for publication

Two behaviours are asserted by this plugin but have **not** been observed in a
running Claude Code session. Both must be verified before the repo is published.

### 1. `${CLAUDE_PLUGIN_ROOT}` expansion outside `hooks.json`

`hooks.json` documents this variable, and the official `hookify` and
`security-guidance` plugins use it there. This plugin also uses it in
`skills/hugo-blog/SKILL.md` and `commands/new-post.md`.

**Unverified:** whether it expands in skill and command bodies.

A hardcoded `find ~/.claude/plugins ...` fallback was tried and rejected —
agnix correctly flagged it as a portability defect, since `~/.claude/` is not
guaranteed either. The documented variable is the right mechanism; it just
needs confirming.

To verify:

```
/plugin marketplace add ~/git-mirrors/claude-skills
/plugin install hugo-blog@claude-skills
```

Then invoke the skill in a scratch Hugo site and confirm the validator command
runs as written. If it does not expand, replace it with an instruction to
locate the plugin root rather than a literal path, and record the result here.

### 2. `decision: "block"` on `PostToolUse`

The hook returns `{"decision": "block", "reason": ...}` and always exits 0.
Unit tests prove the JSON contract (`tests/test_hook.py`, 7 cases). They do
**not** prove Claude Code honours it for `PostToolUse`.

To verify: with the plugin installed, ask Claude to write a post with a
malformed `date` in a scratch Hugo site, and confirm the block surfaces. If it
does not, fall back to `systemMessage` and record that finding here.

## Verified

### `_index.md` false positive — found and fixed

`run_all` skipped `_`-prefixed files when scanning a directory but validated
`changed_path` unconditionally, so the hook blocked on Hugo section indexes
while a directory scan ignored them. Both branches now share one `is_post()`
definition. Regression test: `test_ignores_underscore_prefixed_files`.

### agnix findings on the first complete build

| Finding | Resolution |
|---|---|
| `plugin.json` missing recommended `version` | Added `0.1.0`; locked with a semver assertion in `tests/test_manifests.py`. Note the official Anthropic `hookify` plugin also omits this field. |
| Hard-coded `~/.claude/` in `commands/new-post.md` | Replaced with `${CLAUDE_PLUGIN_ROOT}` — see item 1 above, still pending live verification |

`agnix --strict .` now reports **No issues found**.
