---
name: surgical-code-changes
description: Implement a requested software change with a minimal, reviewable diff while preserving existing architecture and behavior. Use for bug fixes, small features, refactors with narrow scope, and code review follow-ups.
---

# Surgical Code Changes

Deliver the requested behavior with the smallest safe and maintainable patch.

## Before editing

1. Read applicable project instructions and identify the entry point, affected implementation, callers, and relevant tests.
2. Confirm existing patterns and abstractions before introducing new ones.
3. Translate the request into observable acceptance criteria. Resolve only ambiguities that materially affect the design or safety.
4. Check whether the proposed change affects public APIs, persisted data, security boundaries, or compatibility.

## While editing

- Change only files needed for the requested behavior and its tests or documentation.
- Reuse existing components, types, helpers, and dependencies when appropriate.
- Avoid unrelated formatting, renaming, dependency upgrades, speculative abstractions, and broad refactors.
- Preserve existing public behavior unless the request explicitly changes it.
- Handle relevant error cases and input validation without building unnecessary frameworks.
- Keep secrets, credentials, and private user data out of source code, logs, and example files.

## Verification

1. Run the most focused relevant test or check first.
2. Inspect the diff for accidental edits, generated files, secrets, and scope creep.
3. Run type checks, lint, integration tests, or builds as warranted by the affected surface.
4. If a check cannot be run, say why; do not imply that it passed.

## Finish

Summarize the behavior changed, important files touched, checks run, and any follow-up that remains. Keep the report short but include material risks.
