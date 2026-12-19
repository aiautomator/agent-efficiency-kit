# Agent Efficiency Kit

**A free, open-source toolkit for safer, more reliable, and more efficient AI-assisted software development.**

Agent Efficiency Kit (AEK) is a modular collection of portable Agent Skills and developer tools. It helps coding agents work with focused context, investigate changes before editing, protect sensitive information, validate risky operations, and provide evidence for completed work.

The project is designed to be **free-first, cross-agent, modular, security-conscious, and useful without a paid AI API**.

> **Project status:** Foundation stage. Three instruction-only skills are currently available. The other modules in the roadmap are planned and are not yet implemented. We publish capabilities only after they have working tests and documented limitations.

## Principles

- **Free first:** no mandatory paid services, hosted APIs, or subscriptions.
- **Universal compatibility:** keep shared skill instructions host-neutral and verify agent-specific integrations before claiming support.
- **Working software:** a skill that advertises automation must include a functioning, tested implementation.
- **Security first:** inspect untrusted input safely; require explicit approval for risky or destructive actions.
- **Modular releases:** install and use each skill independently.
- **Quality over quantity:** release only what has been tested and documented.
- **Open source:** transparent development, public issue tracking, and community contributions.

Read [the project principles](docs/principles.md), [architecture](docs/architecture.md), and [roadmap](docs/roadmap.md).

## Available skills

Skills are stored in the discoverable `skills/<skill-name>/SKILL.md` layout.

| Skill | Status | Purpose |
|---|---|---|
| `agent-efficiency` | Available | Focused context, task triage, efficient execution, and concise handoffs. |
| `focused-debugging` | Available | Evidence-led defect reproduction, isolation, and verification. |
| `surgical-code-changes` | Available | Minimal, reviewable changes that preserve existing behavior. |
| SkillShield | Planned | Static safety inspection for third-party agent skills. |
| ChangeRadar | Planned | Dependency and change-impact analysis before edits. |
| MigrationGuardian | Planned | Database migration risk analysis, initially for PostgreSQL and Supabase. |
| ProofOfWork | Planned | Evidence-backed summaries of changes and verification. |
| SecretSafe | Planned | Local detection and redaction of secrets in logs and reports. |
| EnvironmentDoctor | Planned | Development environment diagnostics and safe repair guidance. |
| AgentHandoff Pro | Planned | Portable, structured project checkpoints between agents. |

The planned modules are not advertised as working features. See the [roadmap](docs/roadmap.md) for intended scope and release gates.

## Install a skill

### Recommended: GitHub CLI

The `gh skill` command is in public preview and requires GitHub CLI 2.90.0 or later. Check the current [GitHub CLI skill manual](https://cli.github.com/manual/gh_skill_install) for changes.

Preview a skill before installing it:

```bash
gh skill preview aiautomator/agent-efficiency-kit agent-efficiency
```

Install for your coding agent at user scope:

```bash
# Antigravity
gh skill install aiautomator/agent-efficiency-kit agent-efficiency --agent antigravity --scope user

# OpenAI Codex
gh skill install aiautomator/agent-efficiency-kit agent-efficiency --agent codex --scope user

# Claude Code
gh skill install aiautomator/agent-efficiency-kit agent-efficiency --agent claude-code --scope user

# Cursor
gh skill install aiautomator/agent-efficiency-kit agent-efficiency --agent cursor --scope user

# GitHub Copilot
gh skill install aiautomator/agent-efficiency-kit agent-efficiency --agent github-copilot --scope user

# Gemini CLI
gh skill install aiautomator/agent-efficiency-kit agent-efficiency --agent gemini-cli --scope user
```

Replace `agent-efficiency` with `focused-debugging` or `surgical-code-changes` to install another available skill. Use `--scope project` for project-level installation. Supported agent identifiers can change; run `gh skill install --help` to see the choices in your installed CLI.

### Manual installation

1. Download or clone this repository.
2. Copy the selected skill folder to the directory recognized by your agent.
3. Start a new agent session if the host requires it to discover new skills.

Common project-level locations include `.agents/skills/` for Antigravity, Codex, and several other hosts, and `.claude/skills/` for Claude Code. Locations vary by product and version; consult the current [compatibility guide](docs/agent-compatibility.md).

## Validate the repository

The validator uses only the Python standard library. Python 3.10 or newer is recommended.

```bash
python3 scripts/validate_skills.py
python3 -m unittest discover -s tests -v
```

The GitHub Actions workflow runs both checks for pushes and pull requests.

## Design and safety

- A skill is an instruction package, not a model, plugin, token meter, or quota-management service.
- Skills cannot change an agent's context-window size, billing, model availability, or platform-enforced limits.
- No module should execute untrusted skill code during static inspection.
- Reports should avoid reproducing secret values; redact rather than echo sensitive data.
- Destructive edits, database changes, file deletion, and environment repair require explicit user approval.
- Broaden inspection whenever correctness, security, data integrity, or production risk requires it.

See [SECURITY.md](SECURITY.md) for reporting security issues and [CONTRIBUTING.md](CONTRIBUTING.md) for contribution guidance.

## Contributing

Issues and pull requests are welcome. Before contributing, read [CONTRIBUTING.md](CONTRIBUTING.md) and run the local validation commands above.

## License

MIT. See [LICENSE](LICENSE).
