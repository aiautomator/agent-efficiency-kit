# Agent compatibility

Agent Efficiency Kit uses the open Agent Skills convention: a folder per skill with a `SKILL.md` containing YAML frontmatter (`name`, `description`) and Markdown instructions.

The canonical repository location is `skills/<skill-name>/SKILL.md`. Installers map these portable skill folders into the host-specific discovery directory. The host application controls invocation, tool access, and model behavior.

## Recommended installation

GitHub CLI provides `gh skill` preview and install commands. Consult the [official manual](https://cli.github.com/manual/gh_skill_install) for the current public-preview status, minimum version, supported agent IDs, and scope behavior.

```bash
gh skill preview aiautomator/agent-efficiency-kit migration-guardian
gh skill install aiautomator/agent-efficiency-kit migration-guardian --agent antigravity --scope user
```

Use an exact `--agent` identifier accepted by your installed GitHub CLI version. Use `--scope project` for repository-level installation.

## Common manual discovery locations

Paths can vary across product surfaces and versions.

| Product | Common project-level path | Common user-level path |
|---|---|---|
| Google Antigravity | `.agents/skills/` | `~/.agents/skills/` |
| OpenAI Codex | `.agents/skills/` | `~/.agents/skills/` |
| Claude Code | `.claude/skills/` | `~/.claude/skills/` |
| GitHub Copilot | `.agents/skills/` or `.github/skills/` | `~/.agents/skills/` or `~/.copilot/skills/` |
| Cursor | Check product docs or agent-aware installer. | Check product docs or agent-aware installer. |
| Gemini CLI | Check product docs or agent-aware installer. | Check product docs or agent-aware installer. |

## What portability means

- Skill content and folder conventions are host-neutral.
- Tool access, model selection, context limits, automatic invocation, and host-specific discovery are controlled by each agent.
- The same skill may behave differently across models and hosts.
- A skill's presence here does not mean every agent/version has been tested.
- When a host does not support Agent Skills, the Markdown can still be used as human-readable guidance, but automatic loading is not guaranteed.

## MigrationGuardian

MigrationGuardian's scanner is a local Python CLI independent of coding-agent discovery. It works on SQL files regardless of which agent authored them. The skill simply instructs the coding agent to use the CLI and interpret its findings.
