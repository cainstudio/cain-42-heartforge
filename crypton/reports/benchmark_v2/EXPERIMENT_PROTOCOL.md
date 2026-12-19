# Experiment Protocol

## Safety gate (must pass before execution)
- Protected baseline PIDs 194352/194748 not active.
- Adequate available memory (checked via /proc/meminfo).
- No duplicate benchmark process.
- Lightweight tests pass.

## Execution
- Branch: research/crypton-genesis-iv
- Command: `python3 -m crypton.benchmark_v2` (or wrapper that records env)
- One benchmark process at a time.
- Fixed seeds [0,1,2], budget 2048, same splits/methods.

## Outputs
- result.json (per-instance + aggregate)
- manifest_sha256.json
- ENVIRONMENT.json
- TEST_LOG.json
- ANALYSIS.md / LIMITATIONS.md / REPRODUCE.md / EXECUTION_LOG.md

## Deviation policy
Any change to seeds/budget/methods/splits requires documented protocol deviation and must not be presented as the original preregistered run.
