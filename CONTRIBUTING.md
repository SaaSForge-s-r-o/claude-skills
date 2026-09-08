# Contributing

## Adding a plugin

1. Create `plugins/<name>/` with a `.claude-plugin/plugin.json`:

   ```json
   {
     "name": "<name>",
     "version": "0.1.0",
     "description": "One sentence stating when someone would want this.",
     "author": { "name": "SaaSForge s.r.o.", "email": "info@saasforge.cz" }
   }
   ```

   `version` is required here even though it is optional to Claude Code —
   agnix flags its absence, and a marketplace that grows needs consumers to
   know what they installed.

2. Add the plugin to `plugins[]` in `.claude-plugin/marketplace.json` with
   `source` pointing at `./plugins/<name>`.

3. Add `plugins/<name>/tests/run-tests.sh`. CI globs `plugins/*/tests/run-tests.sh`,
   so this exact path is what makes a new plugin's tests run:

   ```bash
   #!/usr/bin/env bash
   set -euo pipefail
   here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
   python3 -m unittest discover -s "$here" -t "$here" -v
   ```

4. Run both gates locally before opening a PR:

   ```bash
   python3 -m unittest discover -s tests -v
   bash plugins/<name>/tests/run-tests.sh
   agnix --strict .
   ```

## Standards

- **Anything enforceable gets a check, not a paragraph.** If a rule can fail
  mechanically, write the check.
- **Fail loud.** A validator that does not understand its input reports an
  error. It never guesses and passes.
- **Skipped is not passed.** A check that could not run says so. Reporting a
  skipped gate as green is the one failure mode that makes the whole idea
  worthless.
- **Hooks always exit 0.** Communicate through JSON on stdout. A crashing hook
  must never wedge a session.
- **Standard library only** for anything a hook executes. Hooks run in the
  user's environment and cannot assume dependencies.

## No plugin template

There is deliberately no scaffold generator. With one plugin, a template would
be a guess at what the second one needs. `hugo-blog` is the reference; the
second real plugin will show what a template should have contained.
