# Agent Efficiency Kit

**A free, open-source toolkit for safer, more reliable, and more efficient AI-assisted software development.**

Agent Efficiency Kit (AEK) is a modular collection of portable Agent Skills and local developer tools. It helps coding agents use focused context, understand proposed code changes, review database migrations, discover and evaluate third-party APIs, protect sensitive information, and provide evidence for completed work.

The project is **free-first, cross-agent, modular, security-conscious, and local-first**. Core tools do not require paid AI APIs.

> **Project status:** Foundation plus three local experimental tools: MigrationGuardian, ChangeRadar, and API Toolbox. Three general-purpose instruction skills are available. MigrationGuardian and ChangeRadar are static-analysis MVPs; API Toolbox is an evidence-tracking MVP. All have documented limitations and none guarantees safety. Other roadmap modules remain planned.

## Principles

- **Free first:** no mandatory paid services, hosted APIs, or subscriptions.
- **Universal compatibility:** keep shared skill instructions host-neutral and verify agent-specific integrations before claiming support.
- **Working software:** a skill that advertises automation must include functioning, tested implementation.
- **Security first:** inspect untrusted input safely; require explicit approval for risky or destructive actions.
- **Modular releases:** install and use each skill independently.
- **Quality over quantity:** release only what has been tested and documented.
- **Open source:** transparent development, public issue tracking, and community contributions.

Read [project principles](docs/principles.md), [architecture](docs/architecture.md), and [roadmap](docs/roadmap.md).

## Available skills and tools

Canonical skill files are in `skills/<skill-name>/SKILL.md`.

| Module | Status | Purpose |
|---|---|---|
| `agent-efficiency` | Available | Focused context, task triage, efficient execution, and concise handoffs. |
| `focused-debugging` | Available | Evidence-led defect reproduction, isolation, and verification. |
| `surgical-code-changes` | Available | Minimal, reviewable changes that preserve existing behavior. |
| `migration-guardian` | Experimental MVP | Local read-only static checks for selected MySQL and PostgreSQL migration risks. |
| `change-radar` | Experimental MVP | Local read-only dependency impact mapping for Python and relative JavaScript/TypeScript imports. |
| `api-toolbox` | Experimental MVP | Local API catalogue, evidence-based review, manual test records, and explicit approval gates. |
| SkillShield | Planned | Static safety inspection for third-party agent skills. |
| ProofOfWork | Planned | Evidence-backed summaries of changes and verification. |
| SecretSafe | Planned | Local detection and redaction of secrets in logs and reports. |
| EnvironmentDoctor | Planned | Development environment diagnostics and safe repair guidance. |
| AgentHandoff Pro | Planned | Portable, structured project checkpoints between agents. |


## API Toolbox: local MVP

API Toolbox turns API discoveries from [Public APIs](https://github.com/public-apis/public-apis) and official provider sources into a small, searchable local catalogue. It records official documentation, pricing, authentication, commercial-use rights, data sensitivity, security notes, evidence links, and manual test results.

It uses only the Python standard library. It does not call API endpoints, store credentials, install SDKs/MCP servers, or execute third-party code.

```bash
python3 scripts/api_toolbox.py list
python3 scripts/api_toolbox.py search weather
python3 scripts/api_toolbox.py show open-meteo
python3 scripts/api_toolbox.py set open-meteo --evidence-url https://open-meteo.com/en/terms
python3 scripts/api_toolbox.py review open-meteo
python3 scripts/api_toolbox.py validate
```

The initial catalogue includes Open-Meteo, NASA POWER, and NHTSA vPIC as **candidates only**. Open-Meteo's free API is explicitly limited to non-commercial use; its data also requires CC BY 4.0 attribution. Do not use its free endpoint in a paid or ad-supported product. NASA POWER and NHTSA vPIC remain unapproved until usage terms and commercial suitability are fully reviewed.

See [API Toolbox documentation](docs/api-toolbox.md) and [the API Toolbox skill](skills/api-toolbox/SKILL.md).

## ChangeRadar: local MVP

ChangeRadar scans a local codebase for import relationships and reports likely files affected by proposed edits. It does not modify files, execute project code, install packages, or connect to external services.

```bash
# Inspect the impact of a Python module change
python3 scripts/change_radar.py --root /path/to/your/project src/app/service.py

# Inspect multiple proposed changes
python3 scripts/change_radar.py --root /path/to/your/project src/app/service.py src/app/models.py

# JSON output; return exit code 1 when dependants are found
python3 scripts/change_radar.py --root /path/to/your/project --format json --fail-on-impact src/app/service.py

# Return exit code 1 when high/medium path-based risk cues are found
python3 scripts/change_radar.py --root /path/to/your/project --fail-on-risk src/app/auth/login.py
```

Current source analysis supports Python imports using the Python AST and relative JavaScript/TypeScript imports, re-exports, side-effect imports, and literal `require()` paths using conservative text patterns. It reports direct and transitive import dependants, test candidates, selected path-based risk cues, and Python parse/read errors.

**Limitations:** ChangeRadar is not a full compiler, language server, type checker, call graph, package-manager resolver, or runtime tracer. JavaScript/TypeScript path aliases and package export maps, arbitrary dynamic imports, reflection, dependency injection, generated code, and some Python namespace/package layouts are not resolved. Text-based JS/TS extraction may produce false positives or miss syntax it does not recognize. Test suggestions are candidates, not proof of test coverage. A low-impact report does not prove a change is safe.

The agent workflow is in [skills/change-radar/SKILL.md](skills/change-radar/SKILL.md).

## MigrationGuardian: local MVP

No database server, credentials, driver, paid API, or network connection is required. MigrationGuardian reads local `.sql` files and never executes SQL.

```bash
python3 scripts/migration_guardian.py --dialect mysql path/to/migrations
python3 scripts/migration_guardian.py --dialect postgresql path/to/migrations
python3 scripts/migration_guardian.py --dialect postgresql --format json --fail-on high path/to/migrations
```

Initial rules flag selected destructive table/schema operations, TRUNCATE, DELETE/UPDATE without WHERE, selected ALTER TABLE changes, MySQL foreign-key-check disabling and DDL implicit-commit warnings, and PostgreSQL trigger bypass/index locking/concurrent-index transaction issues.

**Limitations:** this is a conservative pattern-based scanner, not a full SQL parser, query planner, schema-diff tool, or safety guarantee. Dynamic SQL, stored procedures, custom delimiters, vendor extensions, indirect dependencies, data-dependent conversion failures, and many operational risks may be missed. A clean scan does not prove a migration is safe. See [the MigrationGuardian skill](skills/migration-guardian/SKILL.md).

## Install a skill

GitHub CLI documents `gh skill` preview/install commands. Check the [official manual](https://cli.github.com/manual/gh_skill_install) for current version requirements and supported agent identifiers.

```bash
gh skill preview aiautomator/agent-efficiency-kit change-radar
gh skill install aiautomator/agent-efficiency-kit change-radar --agent antigravity --scope user
```

Choose an `--agent` identifier supported by your installed GitHub CLI version. Use `--scope project` for project-level installation. Agent discovery locations vary; see the [compatibility guide](docs/agent-compatibility.md).

## Validate and test

Python 3.10+; the core tools use only the Python standard library.

```bash
python3 scripts/validate_skills.py
python3 -m unittest discover -s tests -v
```

GitHub Actions runs the skill validator and unit tests on pushes and pull requests.

## Safety

- Static scanners treat repository files as untrusted data and never execute the files they inspect.
- Reports should avoid reproducing secret values.
- Destructive edits, database changes, file deletion, and environment repair require explicit approval.
- No configured findings is not a guarantee of safety.

See [SECURITY.md](SECURITY.md), [CONTRIBUTING.md](CONTRIBUTING.md), and the [release checklist](docs/release-checklist.md).

## License

MIT. See [LICENSE](LICENSE).
