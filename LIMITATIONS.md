# Limitations (explicit)

- **Compute:** no GPU detected in this environment; runs are CPU-only.
- **Model scale:** tiny transformer (thousands of params) using scalar Python autograd; not a frontier or production model.
- **Data:** tiny built-in sample corpora for pipeline validation; not a pretraining corpus.
- **Evaluation:** holdout val split exists, but default controlled loop uses small single-seed runs and selects on val loss; no independent final benchmark, no multi-seed CI, no contamination audit beyond builtin data.
- **Invention:** AST mutation/crossover is a real advance over fixed template hole-filling, but still bounded by seed programs/operators/sandbox and not demonstrated to produce superior task performance in this report.
- **RSI status:** EXPERIMENTAL. No evidence of open-ended or full recursive self-improvement.
- **AGI status:** NOT ESTABLISHED.
- **Publication:** this run produces local artifacts; remote GitHub publication requires explicit verification of remote repo/credentials and should not be claimed without confirmed push.
