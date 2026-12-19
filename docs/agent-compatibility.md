# Agent compatibility

Agent Efficiency Kit uses the open Agent Skills convention: a folder per skill, with a `SKILL.md` containing YAML frontmatter (`name`, `description`) and Markdown instructions.

The canonical repository location is `skills/<skill-name>/SKILL.md`. This keeps skills discoverable by common skill installers without requiring hidden-directory scanning. Installers should copy the skill to the selected host's expected discovery directory.

## Recommended installation

GitHub CLI provides the `gh skill` commands for previewing and installing skills. The command is currently documented as public preview and requires GitHub CLI 2.90.0 or later. See the [official install manual](https://cli.github.com/manual/gh_skill_install) for current agent IDs and flags.

Example:

```bash
gh skill preview aiautomator/agent-efficiency-kit agent-efficiency
gh skill install aiautomator/agent-efficiency-kit agent-efficiency --agent antigravity --scope user
```

Set `--agent` to the exact identifier supported by your installed GitHub CLI version. Use `--scope project` for repository-level installation.

## Common manual discovery locations

These are common paths, not a guarantee that every version or product surface uses the same discovery behavior.

| Product | Common project-level path | Common user-level path |
|---|---|---|
| Google Antigravity | `.agents/skills/` | `~/.agents/skills/` |
| OpenAI Codex | `.agents/skills/` | `~/.agents/skills/` |
| Claude Code | `.claude/skills/` | `~/.claude/skills/` |
| GitHub Copilot | `.agents/skills/` or `.github/skills/` | `~/.agents/skills/` or `~/.copilot/skills/` |
| Cursor | Check current product documentation or use the agent-aware installer. | Check current product documentation or use the agent-aware installer. |
| Gemini CLI | Check current product documentation or use the agent-aware installer. | Check current product documentation or use the agent-aware installer. |

## What portability means

- Skill content and folder conventions are host-neutral.
- Tool access, model selection, context limits, automatic invocation, and host-specific discovery are controlled by each agent.
- The same skill may behave differently across models and hosts.
- A skill's presence in this repository does not mean every agent has been tested with it.
- Compatibility claims must identify the tested product/version and test method.

When a host does not support Agent Skills, the Markdown can still be used as human-readable workflow guidance, but automatic loading is not guaranteed.
