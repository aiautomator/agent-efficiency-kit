---
name: focused-debugging
description: Diagnose software defects through narrow reproduction, evidence-led isolation, and targeted verification before changing code. Use when a test, build, runtime flow, or production behavior fails.
---

# Focused Debugging

Find the cause before attempting a fix. Keep the investigation narrow until evidence requires a wider view.

## Procedure

1. **Capture the failure.** Record the exact command, input, environment, error, and expected behavior. Separate the primary failure from follow-on errors.
2. **Reproduce narrowly.** Run the smallest test, request, or action that reliably demonstrates the problem. If it cannot be reproduced, inspect relevant logs and state that limitation.
3. **Trace the failing path.** Follow the error from entry point through the relevant functions, dependencies, data, and configuration. Search for the specific symbol, route, error code, or message rather than reading every file.
4. **Form a testable hypothesis.** Identify the most likely cause and the evidence supporting it. Check competing explanations only when necessary.
5. **Make one focused change.** Prefer the smallest safe correction. Avoid unrelated cleanup and broad rewrites while the cause is still being established.
6. **Verify the fix.** Re-run the reproducer and relevant targeted tests. Add a regression test when practical. Expand to integration/build checks when the fix crosses boundaries or risk warrants it.
7. **Report evidence.** State root cause, fix, exact verification, and any unresolved uncertainty.

## Efficient diagnostics

- Inspect the first meaningful error, not only the final stack-trace line.
- Use bounded logs and targeted test names. Avoid repeatedly printing huge logs.
- Check recent changes, configuration, dependency versions, and environment differences when relevant.
- Distinguish a code defect from an unavailable service, invalid credentials, permissions, network failure, or external-provider rejection.
- Do not retry deterministic failures without changing a relevant input or condition.
- Do not change multiple independent variables at once unless the test design requires it.

## Guardrails

- Do not delete tests, weaken assertions, silence errors, or disable security controls to make a failure disappear.
- Do not expose secrets in logs or diagnostic output.
- Do not claim a root cause is proven when it is only a plausible hypothesis.
- For production data, authentication, authorization, payments, or migrations, widen the review and use safe, reversible verification.
