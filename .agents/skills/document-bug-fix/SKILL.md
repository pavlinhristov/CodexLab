---
name: document-bug-fix
description: Document a discovered software bug before fixing it, then record the fix and verification in the same Markdown file. Use when investigating and fixing a bug.
---

# Document a Bug Fix

When a bug is discovered and fixing it is within the requested scope, create a Markdown report before changing the affected code. Follow the repository's existing report location and naming conventions, or choose a descriptive, non-conflicting filename in the project root. Do not overwrite an unrelated report.

Record the issue, expected and observed behavior, reproduction steps or evidence, and the suspected cause if known. State clearly when the issue could not be reproduced or a detail is uncertain.

Fix the bug within the authorized scope. Run appropriate verification, including the reproduction steps where practical. Update the same report with the change, commands or checks performed, actual results, and any failures or unverified behavior. Do not claim a check passed if it was not run.

If the request is limited to investigation or review, document the finding but do not change code unless the user authorizes a fix. Preserve existing files and avoid recording secrets or sensitive data in the report.
