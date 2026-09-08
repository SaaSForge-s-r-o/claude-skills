---
name: hugo-blog
description: Use when writing, editing, or translating blog posts in a Hugo site - creates posts with valid front matter, keeps multilingual translations paired by translationKey, verifies cover images, and runs the build before reporting completion.
---

# Hugo Blog Authoring

Author Hugo blog posts whose conventions are enforced by checks rather than
described in prose.

## Configuration

Read `.hugo-blog.json` from the site root if present. When absent, assume a
single-language site with posts at `content/blog/` and only `title` and `date`
required. See `references/front-matter.md` for the full schema.

## Workflow

1. **Resolve configuration.** Read `.hugo-blog.json`; note languages and required keys.
2. **Choose the slug.** Confirm it is unused in every configured language.
3. **Draft the primary-language post.** See `references/front-matter.md`.
4. **Create each translation** with an identical `translationKey`. See `references/bilingual.md`.
5. **Place the cover image.** See `references/cover-images.md`.
6. **Run the gates.** Do not report completion until they pass.

## Running the validator

The plugin ships a validator. Locate it once, then run it from the site root:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/hooks/validate-post.py" --site-root . --build
```

Exit 0 means every gate passed. Exit 1 prints each violation on stderr. A gate
that could not run reports `skipped` -- treat that as "not checked", never as
a pass.

## Rules

- Never report a post complete while any gate fails.
- Never invent a `translationKey`; it is the slug unless the site says otherwise.
- A `skipped` build gate is not a passing build gate. Say so plainly.
- Future-dated posts are scheduled, not broken. See `references/scheduling.md`.
- Cover images must be licensed for use and credited. See `references/cover-images.md`.
