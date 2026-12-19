# Release checklist

Use this checklist before marking a skill or toolkit version as released.

## Scope and documentation

- [ ] User problem and intended audience are explicit.
- [ ] README and skill status are accurate.
- [ ] Inputs, outputs, dependencies, supported platforms, and limitations are documented.
- [ ] Installation and removal instructions are tested.

## Correctness

- [ ] Automated tests cover normal, invalid, boundary, and failure cases.
- [ ] Examples are reproducible.
- [ ] No unimplemented feature is described as available.
- [ ] Existing skills and interfaces are not unintentionally broken.

## Security and privacy

- [ ] No credentials, tokens, private URLs, or personal data are committed.
- [ ] Untrusted content is treated as data, not instructions.
- [ ] Scanners do not execute the files they inspect.
- [ ] Destructive and production-impacting actions require explicit approval.
- [ ] Reports avoid revealing secret values.

## Compatibility

- [ ] Shared instructions do not assume vendor-specific tools.
- [ ] Each claimed agent integration has been checked against current documentation and tested where possible.
- [ ] Unsupported hosts and version-specific limitations are stated.

## CI and release

- [ ] Skill validation passes.
- [ ] Unit and integration tests pass.
- [ ] GitHub Actions succeeds on the release commit.
- [ ] Changelog is updated.
- [ ] Version tag and release notes match the tested commit.
