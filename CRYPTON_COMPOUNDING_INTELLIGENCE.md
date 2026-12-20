# CRYPTON Compounding Intelligence (Assessment)

## Claim under test
Does the system show measurable compounding improvement (inherited research-method gains across generations) on authorized toy domains?

## Evidence (Genesis IV, scoped)
- Multi-seed (3), G0-G5, equal budget, random/ablation controls: YES executed.
- Primary outcome (adaptive > random overall best, mean across seeds): PASS.
- Adaptive improved over gen0 mean: YES (but noisy; one seed negative).
- Adaptive beat no-memory ablation: **NO** (negative). Ablation overall best mean 6378.67 vs adaptive 4149.33.
- Cross-domain transfer (SPN->Feistel): adapted beat no-transfer mean; but mechanism ambiguous (operator generality vs memory transfer), and control mixed.

## Verdict
**COMPOUNDING INTELLIGENCE: NOT ESTABLISHED.**  
**RSI: EXPERIMENTAL (unchanged).**  
Observed: structured operator advantage over random on toy task. Not observed: reliable inheritance/compounding advantage over ablation, robust cross-domain knowledge transfer, second-order/third-order improvement.

## Next gap
Design an experiment where memory carries *domain-specific* validated invariants (not just top dx values) and where ablation removes only inheritance while keeping operator family identical; increase seeds and use full-enumeration metric on smaller toy space to reduce noise.
