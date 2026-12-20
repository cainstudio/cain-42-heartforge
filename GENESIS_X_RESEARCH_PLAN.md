# GENESIS X Research Plan

## Goal
Add verified knowledge inheritance (promotion/rejection engine + independent verifier + selector integration) and lock strict true-key measurement.

## Delivered this iteration
- Independent V3 retrospective verifier (`crypton/verify_v3_retrospective.py`) reproducing strict true-key metrics from deterministic instances.
- Promotion engine (`crypton/promotion_engine.py`) with decision records.
- Independent promotion verifier (`crypton/promotion_verifier.py`) that recomputes decisions.
- Experiment selector (`crypton/experiment_selector.py`) that excludes rejected/superseded strategies and prioritizes promoted baselines.
- Automated tests for promotion/rejection/tampering/oracle-only/selector consumption.

## Not delivered (honest)
- No new algorithm beating beam_ddt true-key baseline.
- No full causal ablation run (refinement-only / random-ranking+refinement not executed).
- No automated promotion wired into a live long-running experiment loop (selector/engine exist and are tested; not yet driving autonomous multi-generation runs).
- No cross-domain transfer experiment.
