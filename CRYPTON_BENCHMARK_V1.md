# CRYPTON COMPOUNDING_BENCHMARK_V1 (Scoped)

## Definition
Frozen config (code-defined in `crypton/genesis_iv.py` / `crypton_experiments/run_genesis_iv.py`):
- Seeds: [0,1,2]
- Generations: 6 (G0-G5)
- Budget per generation: 6
- n_samples: 4096 (sampled plaintexts per candidate)
- Rounds: 4
- Primary domain: ToySPN differential search
- Transfer domain: ToyFeistel differential search
- Policies: random, adaptive_memory, ablation_no_memory
- Controls: random baseline, no-memory ablation, random-transfer control

## Held-out / split
- Dev/selection: SPN search during generations (policy sees its own evaluated candidates only).
- Held-out transfer target: Feistel domain evaluated after SPN memory accumulation.
- Negative control: random-transfer memory.

## Metrics
- best_bias_factor per generation
- overall best / mean
- gen0 vs last improvement
- transfer delta vs no-transfer baseline

## Limitations
Small budget, sampled estimator (noisy), only 2 toy domains, 3 seeds, no external replication.
