# V3 Experiment Protocol

## Safety gate
- Protected PIDs not active; memory available >= 1GB; no duplicate run.
- Tests pass.

## Command (when approved/safe)
`python3 -m crypton.benchmark_v3` (to be implemented) or equivalent runner producing:
- result.json, manifest_sha256.json, ENVIRONMENT.json, EXECUTION_LOG.md, ANALYSIS.md

## Controls
- Equal budget per instance.
- Paired identical instances across methods.
- Final_test untouched for selection.
- V2 frozen baseline preserved (no reuse of V2 final_test instances as V3 dev).
- Deterministic generation from seed+split+index.

## Reporting
All per-instance records, per-seed aggregates, CI, negative results, deviations.
