# Contributing

Thanks for helping improve Agent Efficiency Kit.

## Principles

- Keep each skill focused on one recognizable workflow.
- Prefer short, actionable instructions over long general advice.
- Preserve correctness, security, accessibility, and maintainability; token savings are never a reason to skip essential work.
- Avoid agent-specific assumptions in shared skill content. Put host-specific installation or behavior notes in documentation.
- Do not promise fixed token, latency, or cost reductions.

## Before opening a pull request

1. Explain the concrete problem the change solves.
2. Keep the diff limited to the relevant skill or documentation.
3. Run `python3 scripts/validate_skills.py`.
4. Include examples or evidence where they clarify expected agent behavior.

## Adding a skill

Create `.agents/skills/<lowercase-hyphenated-name>/SKILL.md` with YAML frontmatter containing `name` and `description`. Keep the description specific enough for an agent to know when to load the skill. Add supporting scripts or references only when they provide real value.
