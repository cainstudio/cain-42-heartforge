"""Machine-readable reconciliation for the V3 16% vs causal-ablation 12% discrepancy.

Uses existing repository evidence artifacts. Does not overwrite historical results.
"""
from __future__ import annotations
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    retro = json.loads((ROOT / 'crypton/reports/benchmark_v3/STRICT_TRUE_KEY_RETROSPECTIVE.json').read_text())
    ablation = json.loads((ROOT / 'crypton/reports/benchmark_v3/CAUSAL_ABLATION.json').read_text())
    v3_beam = retro['by_method']['cand_beam_ddt']
    abl_beam = ablation['aggregate']['beam_ddt_reference']

    report = {
        "question": "Why does beam_ddt show 16% true-key in V3 retrospective but 12% in causal ablation?",
        "v3_original": {
            "artifact": "crypton/reports/benchmark_v3/STRICT_TRUE_KEY_RETROSPECTIVE.json",
            "method": "cand_beam_ddt",
            "true_key_success_rate": v3_beam['true_key_success_rate'],
            "oracle_match_rate": v3_beam['oracle_match_rate'],
            "false_positive_rate": v3_beam['false_positive_rate'],
            "n": v3_beam['n'],
            "seeds": list(v3_beam['per_seed'].keys()),
        },
        "causal_ablation": {
            "artifact": "crypton/reports/benchmark_v3/CAUSAL_ABLATION.json",
            "method": "beam_ddt_reference",
            "true_key_success_rate": abl_beam['true_key_mean'],
            "oracle_match_rate": abl_beam['oracle_mean'],
            "false_positive_rate": abl_beam['fp_mean'],
            "per_seed": abl_beam['true_key_per_seed'],
            "seeds": ablation.get('seeds'),
        },
        "same_metric_definition": True,
        "same_implementation": False,
        "same_dataset_namespace": "both use 2-round toy SPN / 16-bit key / budget 2048 / 5 seeds x 20 instances; implementation and selection details differ (see GENESIS_XI_METRIC_RECONCILIATION.md)",
        "conclusion": "NOT COMPARABLE AS SAME-METHOD RUNS. 16% is V3 original cand_beam_ddt; 12% is causal-ablation beam_ddt_reference (different implementation). No contradiction; historical results preserved.",
        "status": "RECONCILED",
        "evidence_docs": [
            "GENESIS_XI_METRIC_RECONCILIATION.md",
            "GENESIS_XI_FINAL_REPORT.md",
            "GENESIS_XII_INDEPENDENT_FORENSIC_AUDIT.md",
        ],
    }
    out = ROOT / 'reports/evolution_viii/BENCHMARK_RECONCILIATION.json'
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
