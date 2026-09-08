# Adversarial review

Run before publication. The work was attacked, not confirmed.

## Attacks on the gates

| # | Attack | Result |
|---|---|---|
| 1 | Tab-indented front-matter key | **caught** — `unexpected indentation` |
| 2 | `translationKey: "post"` vs `"post "` (trailing space) | **caught** — parity gate compares exactly |
| 3 | Correct dimensions, wrong image content | allowed — **accepted limitation**, see below |
| 4 | `---` appearing inside body text | allowed — correct: the first terminator ends the block |
| 5 | `tags: 'A, B'` (a string shaped like a list) | **caught** — single-quoted lists are rejected, not guessed |
| 6 | Reverse orphan: translation present, primary absent | **caught** |
| 7 | Configured language whose directory does not exist | **caught** |
| 8 | Build prints errors to stderr but exits 0 | allowed — **accepted limitation**, see below |

## Attacks for false positives

A blocking hook that misfires is worse than no hook.

| # | Case | Result |
|---|---|---|
| 1 | Valid post with extra custom keys (`weight`, `draft`, `aliases`) | allowed |
| 2 | `content/blog/_index.md` section index | allowed |
| 3 | `README.md` outside the blog directory | allowed |
| 4 | Post in a repo with no `.hugo-blog.json` | allowed |

**12/12 outcomes as expected.**

## Accepted limitations

**Cover image content is not verified.** Gate 3 checks that the referenced file
exists and has the right dimensions. A correctly-sized image of the wrong
subject passes. Detecting that requires human judgement, and a checksum would
only catch substitution, not error.

**The build gate trusts the exit code.** A build command that prints errors to
stderr and exits 0 is reported as passing. Scanning output for the word "error"
would produce false positives on any project whose build legitimately mentions
it. The exit code is the contract; a build tool that exits 0 on failure is
lying to every tool in the chain, not just this one.

Both are limitations of what a mechanical check can know, and both are
documented rather than silently absorbed.

## Leakage

`grep` for usernames, absolute paths, `@gmail`, private hosts and key material.

**One finding, fixed:** `docs/agnix-first-run.txt` contained two absolute paths
including the author's username, which would have published it in a public
company repo. Paths replaced with `<repo>`; findings, counts, ordering and exit
code left unmodified, with the substitution noted in the file itself.

Re-scan: clean.

## Claims verified

| Claim | Check |
|---|---|
| "Python 3 standard library only" | Every import across shipped code checked against `sys.stdlib_module_names` — **no third-party imports** |
| README standalone validator command | Runs as documented; exit 0 on a real Hugo site |
| README `--file` variant | Runs; exit 0 |
| CONTRIBUTING's three local gates | All three exit 0 |
| README version table matches `plugin.json` | Both `0.1.0` |

One false alarm during verification: the standalone command exited 1 against a
bare temporary directory. Diagnosed as correct behaviour, not a defect — the
directory had no `hugo.toml`, so `hugo` legitimately failed and the gate
reported it clearly. Adding a config produced exit 0.

## Real-world result

Run against a live bilingual Hugo site — 28 posts, 56 files:

- Front matter: 0 violations
- Language parity: 0 violations
- Build: passed
- **Cover images: 3 violations** — covers at 1200×673, 1200×943 and 1200×800
  against a documented 1200×630 convention

The convention had been written down for months. Three covers drifted anyway.

## Still outstanding

See `hook-verification.md`. Two behaviours are asserted but not observed in a
live Claude Code session: `${CLAUDE_PLUGIN_ROOT}` expansion in skill and command
bodies, and whether `decision: "block"` is honoured for `PostToolUse`. Both
require the plugin installed and exercised interactively.
