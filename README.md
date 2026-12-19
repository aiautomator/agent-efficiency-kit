# Agent Efficiency Kit

**Practical, portable workflows for more efficient AI-assisted software development.**

Agent Efficiency Kit is an open-source collection of small Agent Skills for coding agents. It helps agents avoid needless repository scans, repeated analysis, oversized context dumps, unfocused debugging, and unnecessarily broad code changes—while keeping correctness, security, and maintainability ahead of token savings.

> **Important:** These skills guide agent behavior; they cannot guarantee a fixed percentage of token or cost savings. Results depend on the agent, model, task, tools, and project.

## What's included

| Skill | Purpose |
|---|---|
| `agent-efficiency` | General task triage, context discipline, focused execution, and concise handoffs. |
| `focused-debugging` | Reproduce and isolate defects with targeted diagnostics before changing code. |
| `surgical-code-changes` | Make the smallest safe change and verify it without unnecessary work. |

The skills use progressive disclosure: an agent can read the short metadata first and load full instructions only when a skill is relevant.

## Quick install

The easiest cross-agent route is the GitHub CLI skill installer. Install the skill you need for the coding agent you use:

```bash
# Antigravity
gh skill install aiautomator/agent-efficiency-kit agent-efficiency --agent antigravity --scope user

# OpenAI Codex
gh skill install aiautomator/agent-efficiency-kit agent-efficiency --agent codex --scope user

# Claude Code
gh skill install aiautomator/agent-efficiency-kit agent-efficiency --agent claude-code --scope user

# Cursor
gh skill install aiautomator/agent-efficiency-kit agent-efficiency --agent cursor --scope user

# Gemini CLI
gh skill install aiautomator/agent-efficiency-kit agent-efficiency --agent gemini-cli --scope user

# GitHub Copilot
gh skill install aiautomator/agent-efficiency-kit agent-efficiency --agent github-copilot --scope user
```

Repeat the command with `focused-debugging` or `surgical-code-changes` to install the other skills. Use `--scope project` instead of `--scope user` to install into the current project when supported by your GitHub CLI version.

If `gh skill` is not available, update GitHub CLI or use the manual installation locations below. Run `gh skill install --help` to see the agent names supported by your installed version.

## Manual installation

Each skill is a self-contained folder containing `SKILL.md`. Copy the skill folder into the location recognized by your agent:

| Agent | Project skill directory | User-level skill directory |
|---|---|---|
| Antigravity | `.agents/skills/` | `~/.agents/skills/` or `~/.gemini/config/skills/` |
| Codex | `.agents/skills/` | `~/.agents/skills/` |
| GitHub Copilot | `.agents/skills/` or `.github/skills/` | `~/.agents/skills/` or `~/.copilot/skills/` |
| Claude Code | `.claude/skills/` | `~/.claude/skills/` |

For agents not listed, consult that agent's current documentation for its supported Agent Skills directory. The skill content follows the open Agent Skills folder and `SKILL.md` convention, but discovery paths and invocation behavior vary by product and version.

## Using the skills

Agents that support automatic skill discovery can select a skill when its description matches the task. You can also explicitly ask your agent to use `agent-efficiency`, `focused-debugging`, or `surgical-code-changes` when available.

Good examples:

- "Use agent-efficiency to implement this small UI change."
- "Use focused-debugging to trace this failing test before editing anything."
- "Use surgical-code-changes to fix this bug with the smallest safe patch."

## Design principles

1. **Correctness before economy.** Never skip essential security checks, migrations, tests, or validation just to save tokens.
2. **Inspect narrowly.** Start with the user request, repository map, relevant symbols, and targeted search results. Expand only when evidence requires it.
3. **Reuse verified context.** Do not repeat successful inspections, commands, or tests when their results remain valid.
4. **Prefer minimal diffs.** Preserve architecture and established conventions; avoid unrelated refactors.
5. **Debug from evidence.** Reproduce, isolate, inspect, form a hypothesis, and verify the fix.
6. **Use tools deliberately.** Delegate or browse only when that is likely to improve the result.
7. **Be honest about verification.** Clearly distinguish tests run, tests skipped, and assumptions.

## Limitations

- A skill is an instruction package, not a model, plugin, token meter, or quota-management service.
- It cannot change an agent's context-window size, billing, model availability, or platform-enforced limits.
- Some agents may not support every skill feature or location.
- Smaller context is not always better: broaden inspection when the task crosses module boundaries or involves security, data integrity, architecture, or production risk.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Please keep skills focused, concise, portable, and evidence-based.

## License

MIT. See [LICENSE](LICENSE).
