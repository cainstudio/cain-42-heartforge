# Verification Protocol (minimal, honest)

## Levels
- **Level 1 (quick):** identity + required files + SHA-256 manifest recomputation. Target ~5s. Result: PASS/FAIL/PARTIAL.
- **Level 2 (local forensic):** run tests/verifiers, recompute metrics from raw records.
- **Level 3 (independent replication):** unaffiliated third party reruns published package and reports result.

## Tamper detection
`cain-verify` recomputes manifest hashes from files. Modified evidence files cause FAIL (tested by tampering a manifest-covered file and observing FAIL).

## Limits
- Hash/manifest checks = integrity, not scientific truth.
- Internal verifier = internal verification, not external replication.
- No claim inflation.
