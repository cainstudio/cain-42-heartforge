# DSL Synthesis Demo (Genesis XVI step)

## What this is
A constrained program-synthesis demo over an explicit operator DSL for the authorized toy SPN benchmark.

DSL primitives (composed):
- `seed_source`: random | ddt_ranked
- `seed_frac`: {0.01,0.02,0.05,0.1}
- `refine_top`: {4,8,12,16}
- `refine_mode`: local_xor_delta | none

Structural identity = hash of operator config. Duplicate detection via `ProgramArchive`.

## What this is NOT
- Not open-ended invention proof.
- Not a novel cryptanalytic breakthrough.
- Not AGI/RSI proof.

## Run
- 6 generated candidates (9 unique in archive incl. dedupe pass)
- 3 seeds [10,11,12], 20 final_test instances/seed, budget 2048
- 360 raw per-instance JSONL records

## Verification
- Verifier A (`crypton/verify_raw_records.py`): ok=true
- Verifier B (`crypton/verify_raw_records_b.py`): ok=true

## Results (true-key success rate)
See `summary.json` (varied 0.017–0.117 across DSL programs).

## Reproduction
```bash
python3 crypton/run_dsl_synthesis_demo.py
python3 crypton/verify_raw_records.py crypton/reports/dsl_synthesis/raw_records.jsonl
python3 crypton/verify_raw_records_b.py crypton/reports/dsl_synthesis/raw_records.jsonl
```
