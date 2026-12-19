# Agent compatibility

Agent Efficiency Kit is authored using the open Agent Skills folder convention: one folder per skill, with a `SKILL.md` containing YAML frontmatter (`name`, `description`) and Markdown instructions.

The shared skill content is intentionally host-neutral. The host application determines discovery locations, automatic invocation, slash commands, and available tool/model controls.

## Known installation paths

The following paths are documented by their respective products and may vary by product surface or version:

| Product | Project-level path | User-level path |
|---|---|---|
| Google Antigravity | `.agents/skills/` | `~/.agents/skills/` or `~/.gemini/config/skills/` |
| OpenAI Codex | `.agents/skills/` | `~/.agents/skills/` |
| Claude Code | `.claude/skills/` | `~/.claude/skills/` |
| GitHub Copilot | `.agents/skills/`, `.github/skills/`, or `.claude/skills/` depending on surface | `~/.agents/skills/` or `~/.copilot/skills/` |

For Cursor, Gemini CLI, and other compatible hosts, prefer the current `gh skill install` agent-aware installer rather than guessing a directory. Run `gh skill install --help` to see which agent identifiers your installed CLI supports.

## Installation utility

GitHub CLI documents `gh skill install` with an `--agent` selector and a `--scope` selector. For example:

```bash
gh skill install aiautomator/agent-efficiency-kit agent-efficiency --agent antigravity --scope user
gh skill install aiautomator/agent-efficiency-kit focused-debugging --agent codex --scope user
gh skill install aiautomator/agent-efficiency-kit surgical-code-changes --agent claude-code --scope user
```

The specific `--agent` value must be supported by your installed GitHub CLI version. An installed skill may require a new agent session before it is discovered.

## What portability means here

- The skill instructions and folder structure are portable.
- Tool names, model selection settings, context windows, and automatic invocation are host-specific.
- The skills never assume an agent can set its own model, quota, or reasoning budget.
- If a host does not implement Agent Skills, the content can still be used as human-readable workflow guidance, but automatic loading is not guaranteed.
