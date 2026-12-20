# CRYPTON Independent Verification

## What can be independently verified locally
1. **Code runs**: `python3 tests/test_crypton_smoke.py` (known-answer tests).
2. **Manifest integrity**: `python3 crypton/offline_verify.py --manifest reports/crypton_genesis/evidence_manifest_sha256.json --root .`
3. **Artifact recomputation**: run `python3 crypton_experiments/run_all.py` and compare key summary fields (deterministic seeds).
4. **Mathematical claims on toy targets**: recompute DDT/LAT/bruteforce/Lamport misuse using provided code.

## What was NOT independently verified
- No third-party/external replication.
- No machine-checked formal proofs.
- No real-world cryptographic target evaluation.

## Tamper check (manual)
- Modify any file listed in the manifest and rerun the offline verifier; it should report mismatch/missing.
- The manifest itself is a SHA256 inventory; trust requires checking the git commit history and remote.

## Remote verification
```bash
git ls-remote origin refs/heads/research/crypton-genesis
# compare to local: git rev-parse HEAD
```
