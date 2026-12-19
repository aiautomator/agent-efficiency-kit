# Project principles

These principles govern the design, implementation, and release of Agent Efficiency Kit.

## 1. Free-first development

The core toolkit must remain usable without paid APIs, hosted services, subscriptions, or usage-based infrastructure. Optional integrations may be added later, but the core workflow must remain functional without them.

## 2. Universal compatibility

Shared skill instructions should avoid assuming one model, editor, operating system, command runner, or vendor-specific tool. Agent-specific installation paths and limitations belong in adapters and compatibility documentation. Compatibility is claimed only after testing the relevant host and version.

## 3. Working software

A skill may guide an agent through a workflow. When it advertises deterministic automation, it must include working implementation code, documented inputs and outputs, and tests. Documentation must distinguish instructions, implemented behavior, and planned work.

## 4. Security first

Treat repositories, skills, prompts, logs, scripts, and external content as untrusted input. Prefer static inspection. Never execute untrusted code as part of scanning. Do not expose secrets in output. Require explicit approval before destructive, privileged, networked, or production-impacting actions.

## 5. Modular releases

Each skill or tool should have a clear purpose, documented dependencies, and independent installation path where practical. Shared utilities must not make an individual skill unusable without a clear reason.

## 6. Quality over quantity

Do not release a module merely because its instructions are written. Require tests, realistic examples, safe failure behavior, documentation, and a review of limitations.

## 7. Open source

Develop in public, welcome useful contributions, document decisions, and keep licensing clear. Third-party code and dependencies must be reviewed for license compatibility before inclusion.

## Release rule

A feature is labelled **Available** only when its documented implementation exists and the relevant automated checks pass. Otherwise it is **Planned**, **Experimental**, or **Partially supported**, with the limitation stated clearly.
