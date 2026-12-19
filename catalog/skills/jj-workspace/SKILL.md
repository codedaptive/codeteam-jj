---
name: jj-workspace
load: demand
description: Work in the Jujutsu request folder assigned by CodeTeam. Follow the v5.5 workflow for committing, joining and landing changes.
---

# Request folders in branch flow v5.5

- Use the team's `jj` wrapper on PATH. Leave `JJ_CONFIG` and user settings alone.
- The coordinator runs the rendered `codeteam-land` command with `wo-cut` and gives the lead the resulting request folder.
  Work in that folder throughout review and rework. A replacement lead resumes there too.
- Inspect work with `jj status`, `jj diff` and `jj log`. Coders edit only their assigned files and report to the lead.
- The lead runs the request checks and uses `jj commit` for each passing unit. Describe the change and why it was needed,
  followed by a `Request: <request>` line. Follow the rendered zone instructions for comment-only changes.
- After review the lead runs `join` through the landing tool. Follow the zone instructions for conflicts and retries.
  The coordinator runs `zit` after each join and requests review of the zone squash.
- Leave workspace creation, bookmarks, rebases, squashing and publication to the landing tool. Never create a separate
  Git worktree, merge a branch by hand or push from a request folder.
