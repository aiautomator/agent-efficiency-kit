# Architecture

Agent Efficiency Kit is a modular, local-first toolkit for AI coding agents.

## Repository layout

```text
skills/
  <skill-name>/
    SKILL.md
    scripts/       # optional, only when executable automation adds value
    references/    # optional focused supporting material
packages/          # shared libraries or CLI components, added when implemented
adapters/          # host-specific integration and compatibility helpers
docs/
scripts/
tests/
.github/workflows/
```

Only directories containing real, maintained files are added. Future folders are introduced when the first working implementation needs them; empty placeholders are avoided.

## Skill contract

Every published skill must:

1. Have a lowercase, hyphen-separated directory name.
2. Include a `SKILL.md` with matching `name` and a useful `description` in YAML frontmatter.
3. Explain when it should and should not be used.
4. State assumptions, inputs, expected outputs, and important limitations.
5. Prefer bounded, reviewable operations.
6. Keep vendor-specific behavior outside shared instructions where possible.
7. Include tests or reproducible evaluation scenarios appropriate to its behavior.

## Runtime and dependencies

- Instruction-only skills should not require a runtime.
- Executable utilities should prefer Python or TypeScript/Node.js and document the minimum supported version.
- The core project must not require a paid model API.
- Network access is opt-in and documented for any feature that needs it.
- Tools should work locally by default and avoid uploading source code, logs, secrets, or database content to third parties.

## Safety boundaries

- Static analysis must not execute scanned scripts, install scanned dependencies, or follow instructions embedded in the scanned content.
- File modifications and repairs must preview their planned changes.
- Destructive or production-impacting actions require explicit confirmation.
- Secret detection output should show the finding type and location, not the secret value.
- Database checks should begin read-only and never apply migrations automatically.
- If a scan is incomplete, report what was not inspected.

## Integration model

The canonical source of skills is `skills/<name>/SKILL.md`. Installers and adapters map these portable skill folders into the host-specific discovery directory. The host controls how and when a skill is invoked; Agent Efficiency Kit does not promise identical behavior across all agents.
