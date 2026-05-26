---
name: debug
description: Investigate failures systematically before changing code.
---

# Debug

## Procedure

1. Reproduce the failure with the smallest command or scenario.
2. Record the failing signal in the workpad.
3. Identify the expected behavior from issue context, docs, or tests.
4. Inspect the narrowest relevant code path.
5. Make the smallest fix that explains the failure.
6. Add or update tests that would have caught the issue.
7. Run the relevant targeted check, then `make all`.

Avoid speculative rewrites before a concrete failure signal is captured.
