# claude-skills

Claude Code plugins from [SaaSForge s.r.o.](https://saasforge.cz/)

Every plugin here is linted by [agnix](https://github.com/agent-sh/agnix) and
covered by tests in CI.

## Install

```
/plugin marketplace add SaaSForge-s-r-o/claude-skills
/plugin install hugo-blog@claude-skills
```

## Plugins

| Plugin | Version | What it does |
|---|---|---|
| [hugo-blog](plugins/hugo-blog) | 0.1.0 | Authors Hugo blog posts with enforced conventions: front matter validation, multilingual `translationKey` parity, cover image checks, and a build gate |

## Why gates instead of instructions

A `CLAUDE.md` that says "always set `translationKey`" is a hope. A check that
fails when `translationKey` is missing is a guarantee. These plugins prefer the
second wherever the rule can be expressed mechanically.

That principle has a limit worth stating: a gate can confirm a post is
*well-formed*. It cannot confirm the post is *worth reading*.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). `hugo-blog` is the reference
implementation for new plugins.

## Licence

MIT — see [LICENSE](LICENSE).
