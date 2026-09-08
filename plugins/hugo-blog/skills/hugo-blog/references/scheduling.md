# Scheduling posts

## Future dates

Hugo omits future-dated content from builds by default. A post dated after
today is *scheduled*, not broken.

```bash
hugo server --buildFuture     # preview scheduled posts locally
hugo --buildFuture            # include them in a production build
```

## How a scheduled post goes live

A static site cannot publish itself. A post dated next Friday appears only when
something rebuilds the site on or after that date.

Two common arrangements:

- **Scheduled rebuild.** A cron-triggered CI job (say, daily at 06:00) rebuilds
  and redeploys. The post appears on its date with no commit involved.
- **Build on push only.** The post stays invisible until someone pushes. If you
  schedule posts, this arrangement will quietly fail to publish them.

If a scheduled post did not appear, check which of these you actually have
before looking for a Hugo bug.

## Gate 4

Runs `buildCommand`, which must exit 0. Set it to `hugo --buildFuture` on a
site that schedules posts -- otherwise the gate builds a different site than
the one your readers will get.

When the command is missing the gate reports **skipped**. That is not a pass.
