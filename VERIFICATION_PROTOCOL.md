# CAIN-42 Verification Protocol (Public/Open-Core)

**Scope:** Public repos inspected in this session (`cain-42-heartforge`, `cain-42-rsi-x`).  
**Independent external audit:** NOT YET PERFORMED.  
**Independent external replication:** 0 verified.

## Levels (separate claims)

### Level 1 — Quick local check (specific checks only)
Purpose: confirm repo identity, run available local verifiers/tests, report PASS/FAIL/NOT RUN + timing.  
**Does NOT prove:** scientific validity, higher-order RSI, AGI, or external replication.

RSI-X:
```bash
git clone --depth 1 https://github.com/cainstudio/cain-42-rsi-x
cd cain-42-rsi-x
./quick_verify.sh
```

HEARTFORGE:
```bash
git clone --depth 1 https://github.com/cainstudio/cain-42-heartforge
cd cain-42-heartforge
./quick_verify.sh
```

### Level 2 — Full local forensic/recompute
- Run all available tests/verifiers in repo (see repo-specific docs).
- Recompute metrics from raw records using independent scripts where provided.
- Verify manifests/hashes.
- Record commit SHA, environment, commands, outputs.

### Level 3 — Independent external replication
- Must be performed by an independent third party in an independently controlled environment.
- Must follow prereg/protocol, publish raw outputs/hashes/deviations, and a signed/attributed report.
- Internal reruns / agent reruns / checksum-only checks do NOT count.

## Verdict labels (use exactly)
- VERIFIED (specific check passed)
- PARTIALLY VERIFIED
- FAILED
- NOT VERIFIED
- NOT APPLICABLE
- EXTERNAL_REPLICATION_PENDING

## Integrity rules
- Do not trust self-reported PASS flags; rerun checks.
- Do not treat hash/manifest PASS as scientific validation.
- Do not treat internal reproduction as external replication.
- Preserve failures and discrepancies.
