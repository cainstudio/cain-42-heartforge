#!/usr/bin/env python3
"""Authorized toy-cipher analysis experiment.

Target: self-defined 16-bit toy SPN in this repo (NOT a real-world cipher).
Demonstrates: KAT round-trip, DDT/LAT non-uniformity, exhaustive key search on
16-bit toy key space (authorized, trivial baseline), and differential filtering demo.
"""
from __future__ import annotations
import json, hashlib, os, random, time
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from crypton.cryptanalysis.toy_ciphers.toy_spn import SBOX, encrypt_block, decrypt_block, key_schedule
from crypton.cryptanalysis.differential_analysis.ddt import build_ddt, max_nontrivial_bias as ddt_max
from crypton.cryptanalysis.linear_analysis.lat import build_lat, max_nontrivial_bias as lat_max


def sha256_obj(obj):
    b = json.dumps(obj, sort_keys=True, separators=(',',':')).encode()
    return hashlib.sha256(b).hexdigest()


def main():
    out = ROOT / 'crypton' / 'reports' / 'toy_spn_experiment'
    out.mkdir(parents=True, exist_ok=True)
    rng = random.Random(0)
    t0 = time.time()

    # KAT / round-trip on own toy cipher
    vectors = []
    for key, pt in [(0x1234, 0xABCD), (0x0000, 0x0000), (0xFFFF, 0x1234), (0x5A5A, 0x1111)]:
        ct = encrypt_block(pt, key, rounds=4)
        rt = decrypt_block(ct, key, rounds=4)
        vectors.append({"key": hex(key), "pt": hex(pt), "ct": hex(ct), "roundtrip_ok": rt == pt})
    roundtrip_ok = all(v['roundtrip_ok'] for v in vectors)

    # DDT / LAT
    ddt = build_ddt(SBOX)
    lat = build_lat(SBOX)
    ddt_best = ddt_max(ddt)
    lat_best = lat_max(lat)

    # Authorized exhaustive key search on 16-bit toy key (baseline, trivial by design)
    target_key = 0x3A7C
    pt = 0xBEEF
    ct = encrypt_block(pt, target_key, rounds=4)
    found = None
    guesses = 0
    for k in range(0x10000):
        guesses += 1
        if encrypt_block(pt, k, rounds=4) == ct:
            found = k
            break
    exhaustive_ok = (found == target_key)

    # Differential filtering demo (authorized toy): observe fixed input diff on own cipher
    # Count how often a chosen input difference yields a chosen output nibble difference pattern
    dx = 0x000B  # nonzero input difference
    target_dy_mask = 0x000F  # lowest nibble
    counts = {}
    N = 2000
    key = 0x2468
    for _ in range(N):
        x = rng.randrange(0x10000)
        y1 = encrypt_block(x, key, rounds=4)
        y2 = encrypt_block(x ^ dx, key, rounds=4)
        dy = (y1 ^ y2) & target_dy_mask
        counts[dy] = counts.get(dy, 0) + 1
    most_common_dy = max(counts, key=counts.get)

    result = {
        "experiment": "crypton_toy_spn_v1",
        "target": "self-defined 16-bit toy SPN (authorized educational target, NOT real cipher)",
        "timestamp_unix": time.time(),
        "elapsed_seconds": round(time.time()-t0, 4),
        "rounds": 4,
        "roundtrip_ok": roundtrip_ok,
        "vectors": vectors,
        "ddt_max_nontrivial": {"dx": ddt_best[0], "dy": ddt_best[1], "count": ddt_best[2], "bias_fraction": ddt_best[2]/16},
        "lat_max_nontrivial": {"a": lat_best[0], "b": lat_best[1], "bias": lat_best[2], "bias_fraction": lat_best[2]/16},
        "exhaustive_16bit_key_search": {
            "target_key": hex(target_key),
            "plaintext": hex(pt),
            "ciphertext": hex(ct),
            "found_key": hex(found) if found is not None else None,
            "guesses": guesses,
            "ok": exhaustive_ok,
            "note": "Trivial by design (16-bit key space). Demonstrates authorized toy-key recovery workflow only; not a real cryptanalytic break."
        },
        "differential_observation_demo": {
            "input_diff": hex(dx),
            "output_mask": hex(target_dy_mask),
            "samples": N,
            "most_common_output_diff_under_mask": hex(most_common_dy),
            "count": counts[most_common_dy],
            "note": "Observational demo on own toy cipher; not a full differential key-recovery attack."
        },
        "limitations": [
            "Toy 16-bit SPN only; no real-world cipher targeted or broken.",
            "Exhaustive search is trivial for 16-bit key; included only as authorized workflow demo.",
            "No formal proof of security/insecurity beyond observed properties.",
            "No independent replication."
        ],
        "status": "PASS_TOY_DEMO" if (roundtrip_ok and exhaustive_ok and ddt_best[2] > 2) else "FAIL"
    }
    (out/'result.json').write_text(json.dumps(result, indent=2))
    # manifest
    manifest = {}
    for fp in sorted(out.rglob('*.json')):
        if fp.name == 'manifest_sha256.json': continue
        manifest[str(fp.relative_to(out))] = hashlib.sha256(fp.read_bytes()).hexdigest()
    (out/'manifest_sha256.json').write_text(json.dumps(manifest, indent=2))
    print(json.dumps({"status": result['status'], "roundtrip_ok": roundtrip_ok, "exhaustive_ok": exhaustive_ok, "ddt_best": ddt_best, "lat_best": lat_best, "elapsed": result['elapsed_seconds']}, indent=2))
    return 0 if result['status']=='PASS_TOY_DEMO' else 1

if __name__ == '__main__':
    raise SystemExit(main())
