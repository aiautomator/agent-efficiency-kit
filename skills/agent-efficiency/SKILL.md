---
name: agent-efficiency
description: Reduce unnecessary context use, repeated tool calls, broad repository scans, and verbose output during software engineering tasks. Use when planning or carrying out coding, implementation, review, or maintenance work where efficient execution matters.
---

# Agent Efficiency

Work efficiently without trading away correctness, security, or maintainability.

## Workflow

1. **Classify the task.** Decide whether it is a small, local change or a cross-cutting task. For a small task, go directly to the relevant files. For a complex task, make a short plan with checkpoints.
2. **Establish the minimum context.** Inspect the project instructions that apply, then locate relevant files with targeted search. Read only the necessary file sections. Avoid dumping the whole repository or large files when a symbol search or line range is sufficient.
3. **Reuse valid evidence.** Reuse recent command output, test results, and code understanding while the relevant files and environment have not changed. Repeat checks when inputs, code, dependencies, or environment have changed.
4. **Make focused changes.** Prefer the smallest coherent patch that solves the request. Reuse existing abstractions and conventions. Do not refactor unrelated code.
5. **Verify proportionately.** Start with the narrowest meaningful check. Run broader tests, type checks, security checks, or builds when the scope and risk require them. Never claim a check passed unless it ran successfully.
6. **Report compactly.** State what changed, what was verified, and any remaining risks or skipped checks. Avoid narrating every internal step.

## Context discipline

- Treat repository instructions, relevant source, and user-provided constraints as the active context; do not re-read unrelated history by default.
- Search before opening. Use exact symbol, filename, or error searches where possible.
- Prefer focused output (`--files`, `-n`, bounded line ranges, summaries) over unbounded logs.
- Read tests and callers around the changed behavior; do not assume a file can be changed safely in isolation.
- Load external documentation only when a dependency, API, framework behavior, or version is uncertain or has changed.
- Do not repeat a plan or summarize facts already clear to the user unless the situation has materially changed.

## Tool and model discipline

- Use a subagent only when work is genuinely separable, parallel results can be integrated safely, and the overhead is justified. Do not delegate merely to appear thorough.
- Use browser or web research when current or external facts materially affect the implementation; avoid redundant searches for stable local code facts.
- Use the least costly available model or reasoning mode that can reliably handle the task, if the agent exposes that choice. Escalate for difficult reasoning, security, architecture, or high-impact changes. Do not assume you can change model settings when no control exists.
- Avoid repeated retries after deterministic failures. Inspect the cause and change the approach.

## Safety and quality guardrails

- Never omit necessary tests, security validation, migrations, backups, or review for token savings.
- Never hide uncertainty, fabricate verification, or suppress important errors to keep a response short.
- Expand context when a change affects public interfaces, data models, permissions, authentication, billing, deployment, or multiple modules.
- Ask for clarification only when a missing requirement materially blocks a safe implementation; otherwise state a conservative assumption and proceed.

## Completion format

Use a concise summary:

- **Changed:** key files or behavior.
- **Verified:** exact checks run and results.
- **Remaining:** material risks, limitations, or checks not run.
