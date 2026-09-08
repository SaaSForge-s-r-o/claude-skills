# Cover images

## Naming

`cover.frontMatterPattern` describes the path recorded in front matter, with
`{slug}` substituted:

```yaml
cover: "assets/blog-my-post-cover.jpg"
```

The file itself is resolved against `cover.root` (default `static`), so the
example above lives at `static/assets/blog-my-post-cover.jpg`.

## Dimensions

`cover.width` and `cover.height` are enforced exactly. 1200x630 is the common
choice -- it is what Open Graph and Twitter cards expect, so a mis-sized image
degrades link previews rather than the page itself, which is why it is easy to
ship broken and never notice.

Formats supported: PNG, JPEG, WebP. Dimensions are read from file headers with
no external dependency. An unreadable or unrecognised format is an error, never
an assumed pass.

## Licensing

Only use images you have the right to publish. Free sources such as Unsplash
require no payment but do expect attribution.

Credit the photographer at the foot of the article:

```markdown
*Cover photo by [Name](https://unsplash.com/@handle) on [Unsplash](https://unsplash.com/).*
```

Check the licence before use. On Unsplash, URLs beginning `plus.unsplash.com/premium_photo-`
are paid content and are not covered by the free licence.

## Gate 3

Runs only when `cover` is configured. The referenced file must exist and match
the configured dimensions exactly.
