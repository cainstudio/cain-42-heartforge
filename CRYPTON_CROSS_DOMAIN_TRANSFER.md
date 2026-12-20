# CRYPTON Cross-Domain Transfer

## Experiment
Source domain: ToySPN differential bias search (memory accumulated during G0-G5).  
Target domain: ToyFeistel differential bias search (unseen during source dev).

Compared: direct_transfer, adapted_transfer, no_transfer_random, random_transfer_control.

## Result (mean across 3 seeds)
- direct_minus_no_transfer_mean = 6954.67
- adapted_minus_no_transfer_mean = 6954.67
- random_transfer_control was mixed (high in seed 1: 5008).

## Interpretation
Transfer signal exists but mechanism is ambiguous. Direct/adapted identical suggests effect comes from structured operator family being useful on Feistel too, not from SPN-specific memory content. **Cross-domain knowledge transfer: NOT ESTABLISHED (operator generality observed, knowledge transfer unproven).**
