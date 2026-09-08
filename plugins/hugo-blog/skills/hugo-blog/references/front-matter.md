# Front matter and configuration

## `.hugo-blog.json`

Optional, at the site root. Absent, the plugin assumes a single-language site.

```json
{
  "contentDir": "content",
  "blogSection": "blog",
  "languages": ["en", "cs"],
  "primaryLanguage": "en",
  "requiredFrontMatter": ["title", "date", "description", "tags", "cover", "translationKey"],
  "cover": {
    "root": "static",
    "frontMatterPattern": "assets/blog-{slug}-cover.jpg",
    "width": 1200,
    "height": 630
  },
  "buildCommand": "hugo --buildFuture"
}
```

| Key | Default | Meaning |
|---|---|---|
| `contentDir` | `content` | Hugo content root |
| `blogSection` | `blog` | Section holding posts |
| `languages` | `[]` | Empty means single-language: posts at `{contentDir}/{blogSection}/` |
| `primaryLanguage` | first of `languages` | The language translations are checked against |
| `requiredFrontMatter` | `["title", "date"]` | Keys that must be present and non-empty |
| `cover` | absent | Absent disables the cover gate entirely |
| `buildCommand` | `hugo` if on PATH | Absent or unavailable means the build gate is *skipped*, not passed |

With `languages` set, posts live at `{contentDir}/{lang}/{blogSection}/`.

## Accepted front-matter syntax

The parser handles the subset Hugo front matter actually uses. Anything else is
an error rather than a silent pass.

Supported:

```yaml
---
title: "A Post"           # scalar, quoted or bare
date: 2026-09-18          # must match YYYY-MM-DD
tags: ["AI", "Hugo"]      # inline list, JSON style with double quotes
categories:               # block list
  - Engineering
  - Tooling
---
```

Rejected, by design:

- `tags: ['A', 'B']` -- single quotes are not JSON; use double quotes
- Indented keys -- nested mappings are not supported
- A line with no colon
- An unterminated `---` block

## Gate 1

Every key in `requiredFrontMatter` must be present and non-empty. `date` must
match `YYYY-MM-DD`. `tags`, when present, must be a list.

Files whose name starts with `_` are section indexes, not posts, and are skipped.
