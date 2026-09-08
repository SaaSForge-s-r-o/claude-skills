# hugo-blog

Authors Hugo blog posts whose conventions are enforced by checks rather than
described in prose.

## Install

```
/plugin marketplace add SaaSForge-s-r-o/claude-skills
/plugin install hugo-blog@claude-skills
```

## What it does

- **Skill** — the authoring workflow, with detail in `references/`
- **`/new-post`** — scaffolds a post across every configured language
- **Hook** — validates on write, so a broken post is caught immediately

## The gates

| Gate | Checks | Skipped when |
|---|---|---|
| Front matter | required keys present and typed; `date` is `YYYY-MM-DD`; `tags` is a list | never |
| Language parity | every post exists in every language with an identical `translationKey` | `languages` is empty |
| Cover image | referenced file exists and matches configured dimensions | `cover` is not configured |
| Build | `buildCommand` exits 0 | the command is missing — reported as **skipped**, never as passed |

Files named `_*.md` are Hugo section indexes, not posts, and are skipped by
every gate.

## Configuration

`.hugo-blog.json` at the site root. Absent, the plugin assumes a
single-language site at `content/blog/` requiring only `title` and `date`.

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

Full schema and defaults: [`references/front-matter.md`](skills/hugo-blog/references/front-matter.md).

### Worked example: a bilingual site

The configuration above is a real one — a Hugo site publishing in English and
Czech, with posts at `content/en/blog/` and `content/cs/blog/` paired by
`translationKey`, 1200×630 cover images under `static/assets/`, and
`--buildFuture` because posts are scheduled ahead of their publish date.

## Standalone use

The validator runs without Claude Code:

```bash
python3 plugins/hugo-blog/hooks/validate-post.py --site-root /path/to/site --build
```

Exit 0 clean, exit 1 with violations on stderr. Add `--file PATH` to check a
single post.

## Requirements

Python 3 standard library only. No PyYAML, no Pillow, no ImageMagick.

## Licence

MIT
