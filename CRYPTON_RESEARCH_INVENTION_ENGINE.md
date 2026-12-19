# CRYPTON Research Invention Engine (Scoped)

## Current mechanism
- Candidate search operators: random dx, single-nibble structured, mutation of top candidates (bit flip, nibble xor, rotate, mask xor).
- Selection: best sampled bias factor per generation.
- Inheritance: top candidates carried in memory (adaptive_memory policy).
- Ablation: same operators without memory.

## What this is / is not
- This is a small fixed-operator stochastic search with memory — **not** open-ended algorithm invention.
- No program synthesis, no learned operator generation, no machine-checked invention proofs.

## Evidence
- Operator family outperformed random baseline (primary pass).
- Memory inheritance did not outperform no-memory ablation (negative).

## Status
Research-method invention: **PARTIAL / EXPERIMENTAL** (fixed operator family evaluated; no demonstrated novel operator invention).
