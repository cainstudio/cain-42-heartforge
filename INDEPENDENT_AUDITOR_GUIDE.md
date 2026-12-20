# Independent Auditor Guide (CAIN-42 / HEARTFORGE repo)

## Level 1 — quick check (~5s target)
```bash
git clone --depth 1 https://github.com/cainstudio/cain-42-heartforge
cd cain-42-heartforge
./cain-verify
```
Outputs: `VERIFICATION_RESULTS.json` and `VERIFICATION_RESULTS.md`.
What it proves: repo identity, required files present, evidence manifest hashes recomputed from files, verifier scripts present.
What it does NOT prove: scientific validity, RSI/AGI claims, external replication.

## Level 2 — full local checks (this repo)
```bash
python3 -m compileall -q cain42 evolution_viii crypton tests
python3 tests/test_evolution_viii.py
python3 evolution_viii/verifier.py --dir reports/evolution_viii
python3 evolution_viii/verify_rsi_policy_ablation_v1.py --dir reports/rsi_policy_ablation_v1
```

## Level 3 — independent replication
No independent external audit/replication performed. See OPEN_CORE_INVENTORY.json and CAIN42_PUBLICATION_STATUS.json.
An unaffiliated auditor can rerun the commands above and publish discrepancies.
