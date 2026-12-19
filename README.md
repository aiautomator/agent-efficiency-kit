# Agent Efficiency Kit

**A free, open-source toolkit for safer, more reliable, and more efficient AI-assisted software development.**

Agent Efficiency Kit (AEK) is a modular collection of portable Agent Skills and local developer tools. It helps coding agents work with focused context, investigate changes before editing, review database migrations, protect sensitive information, and provide evidence for completed work.

The project is **free-first, cross-agent, modular, security-conscious, and local-first**. The core tools do not require a paid AI API.

> **Project status:** Foundation plus an experimental MigrationGuardian scanner. Three general-purpose instruction skills are available. MigrationGuardian provides local static-analysis MVP coverage for selected MySQL and PostgreSQL risks; it does not establish that a migration is safe. Other roadmap modules remain planned.

## Principles

- **Free first:** no mandatory paid services, hosted APIs, or subscriptions.
- **Universal compatibility:** keep shared skill instructions host-neutral and verify agent-specific integrations before claiming support.
- **Working software:** a skill that advertises automation must include functioning, tested implementation.
- **Security first:** inspect untrusted input safely; require explicit approval for risky or destructive actions.
- **Modular releases:** install and use each skill independently.
- **Quality over quantity:** release only what has been tested and documented.
- **Open source:** transparent development, public issue tracking, and community contributions.

Read [project principles](docs/principles.md), [architecture](docs/architecture.md), and [roadmap](docs/roadmap.md).

## Available skills

Canonical skill files are in `skills/<skill-name>/SKILL.md`.

| Skill | Status | Purpose |
|---|---|---|
| `agent-efficiency` | Available | Focused context, task triage, efficient execution, and concise handoffs. |
| `focused-debugging` | Available | Evidence-led defect reproduction, isolation, and verification. |
| `surgical-code-changes` | Available | Minimal, reviewable changes that preserve existing behavior. |
| `migration-guardian` | Experimental MVP | Local read-only static checks for selected MySQL and PostgreSQL migration risks. |
| SkillShield | Planned | Static safety inspection for third-party agent skills. |
| ChangeRadar | Planned | Dependency and change-impact analysis before edits. |
| ProofOfWork | Planned | Evidence-backed summaries of changes and verification. |
| SecretSafe | Planned | Local detection and redaction of secrets in logs and reports. |
| EnvironmentDoctor | Planned | Development environment diagnostics and safe repair guidance. |
| AgentHandoff Pro | Planned | Portable, structured project checkpoints between agents. |

## MigrationGuardian: local MVP

No database server, database credentials, driver, paid API, or network connection is required. The scanner reads local `.sql` files and never executes SQL.

```bash
# Scan MySQL migrations
python3 scripts/migration_guardian.py --dialect mysql path/to/migrations

# Scan PostgreSQL migrations
python3 scripts/migration_guardian.py --dialect postgresql path/to/migrations

# JSON output; fail when a high or critical issue is found
python3 scripts/migration_guardian.py --dialect postgresql --format json --fail-on high path/to/migrations
```

Initial rules flag selected destructive table/schema operations, TRUNCATE, DELETE/UPDATE without WHERE, selected ALTER TABLE changes, MySQL foreign-key-check disabling and DDL implicit-commit warnings, and PostgreSQL trigger bypass/index locking/concurrent-index transaction issues.

**Limitations:** this is a conservative pattern-based scanner, not a full SQL parser, query planner, schema-diff tool, or safety guarantee. Dynamic SQL, stored procedures, custom delimiters, vendor extensions, indirect dependencies, data-dependent conversion failures and many operational risks may be missed. A clean scan does not prove a migration is safe. Review findings and validate high-impact changes on a disposable database running the appropriate engine and version.

The agent workflow is in [skills/migration-guardian/SKILL.md](skills/migration-guardian/SKILL.md).

## Install an instruction skill

GitHub CLI documents `gh skill` preview/install commands. Check the [official manual](https://cli.github.com/manual/gh_skill_install) for current version requirements and supported agent identifiers.

```bash
gh skill preview aiautomator/agent-efficiency-kit migration-guardian
gh skill install aiautomator/agent-efficiency-kit migration-guardian --agent antigravity --scope user
```

Choose an `--agent` identifier supported by your installed GitHub CLI version. Use `--scope project` for project-level installation. Other agent discovery paths vary; see the [compatibility guide](docs/agent-compatibility.md).

## Validate and test

Python 3.10+; no third-party packages are required.

```bash
python3 scripts/validate_skills.py
python3 -m unittest discover -s tests -v
```

GitHub Actions runs both checks on pushes and pull requests.

## Safety

- Static scanners treat repository files as untrusted data and never execute the files they inspect.
- Reports should avoid reproducing secret values.
- Destructive edits, database changes, file deletion, and environment repair require explicit approval.
- No configured findings is not a guarantee of safety.

See [SECURITY.md](SECURITY.md), [CONTRIBUTING.md](CONTRIBUTING.md), and the [release checklist](docs/release-checklist.md).

## License

MIT. See [LICENSE](LICENSE).
