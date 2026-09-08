---
allowed-tools: Bash(python3:*), Bash(hugo:*), Bash(ls:*), Bash(find:*), Read, Write, Edit, Glob
description: Scaffold a new Hugo blog post across every configured language
---

## Context

- Site configuration: !`cat .hugo-blog.json 2>/dev/null || echo "none - single-language defaults"`
- Existing posts: !`ls content/*/blog/ content/blog/ 2>/dev/null | head -30`

## Your task

Create a new blog post from the user's topic, following the `hugo-blog` skill.

1. Derive a slug and confirm it is unused in every configured language.
2. Create the primary-language post with complete front matter.
3. Create each translation with an identical `translationKey`.
4. Place the cover image, or tell the user exactly what is still needed.
5. Run the gates and report the result:

   ```bash
   python3 "${CLAUDE_PLUGIN_ROOT}/hooks/validate-post.py" --site-root . --build
   ```

Do not report success while any gate fails. If the cover image is missing, say
so plainly rather than describing the post as finished. If the build gate
reports `skipped`, say that it was skipped -- it is not a passing build.
