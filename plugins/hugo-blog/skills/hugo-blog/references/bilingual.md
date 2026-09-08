# Multilingual posts

## Layout

Directory-based only. Filename-suffix layout (`post.en.md`) is not supported.

```
content/
  en/blog/my-post.md
  cs/blog/my-post.md
```

Both files share a basename. That shared basename is the slug.

## `translationKey`

Hugo pairs translations by `translationKey`. It must be **byte-identical**
across languages -- a trailing space makes two posts unrelated, and Hugo will
not warn you.

```yaml
# content/en/blog/my-post.md
translationKey: "my-post"

# content/cs/blog/my-post.md
translationKey: "my-post"
```

## Gate 2

For every slug found in any configured language:

- it must exist in **every** configured language
- all copies must declare the same `translationKey`

Both orphan directions are reported: a primary-language post with no
translation, and a translation with no primary. The second is the one that
tends to go unnoticed.
