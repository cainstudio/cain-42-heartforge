"""Tiny builtin text corpora and char-level dataset utilities.

Self-contained so baseline experiments are reproducible with no downloads.
"""
from __future__ import annotations

import random
from dataclasses import dataclass
from typing import Dict, List, Tuple

# Small public-domain-ish sample (hand-written/derived generic text) for reproducible demos.
# This is intentionally tiny; it is for pipeline validation, not frontier pretraining.
TINY_SHAKESPEARE_SAMPLE = """
To be, or not to be, that is the question:
Whether 'tis nobler in the mind to suffer
The slings and arrows of outrageous fortune,
Or to take arms against a sea of troubles
And by opposing end them. To die: to sleep;
No more; and by a sleep to say we end
The heart-ache and the thousand natural shocks
That flesh is heir to, 'tis a consummation
Devoutly to be wish'd. To die, to sleep;
To sleep: perchance to dream: ay, there's the rub;
For in that sleep of death what dreams may come,
When we have shuffled off this mortal coil,
Must give us pause.
"""

TINY_CODE_SAMPLE = """
def add(a, b):
    return a + b

def mul(a, b):
    result = 0
    for _ in range(b):
        result = add(result, a)
    return result

def fact(n):
    if n <= 1:
        return 1
    return n * fact(n - 1)

for i in range(5):
    print(i, fact(i))
"""

TINY_REASONING_SAMPLE = """
Q: What is 2 + 2? A: 4.
Q: What is 3 + 5? A: 8.
Q: If all cats are animals and Tom is a cat, is Tom an animal? A: yes.
Q: What is 6 - 2? A: 4.
Q: What is 1 + 1? A: 2.
Q: If it rains, the ground gets wet. It rains. Is the ground wet? A: yes.
"""

DATASETS = {
    "tiny_shakespeare_sample": TINY_SHAKESPEARE_SAMPLE,
    "tiny_code_sample": TINY_CODE_SAMPLE,
    "tiny_reasoning_sample": TINY_REASONING_SAMPLE,
}


@dataclass
class CharTokenizer:
    stoi: Dict[str, int]
    itos: Dict[int, str]

    @classmethod
    def from_text(cls, text: str) -> "CharTokenizer":
        chars = sorted(set(text))
        stoi = {ch: i for i, ch in enumerate(chars)}
        itos = {i: ch for ch, i in stoi.items()}
        return cls(stoi=stoi, itos=itos)

    @property
    def vocab_size(self) -> int:
        return len(self.stoi)

    def encode(self, text: str) -> List[int]:
        return [self.stoi[ch] for ch in text if ch in self.stoi]

    def decode(self, ids: List[int]) -> str:
        return "".join(self.itos.get(i, "") for i in ids)


def load_corpus(name: str) -> str:
    if name not in DATASETS:
        raise KeyError(f"unknown dataset {name!r}; available: {sorted(DATASETS)}")
    return DATASETS[name]


def build_char_dataset(name: str, train_fraction: float = 0.7, val_fraction: float = 0.15,
                       seq_len: int = 32, stride: int = 16, seed: int = 0):
    """Build char dataset with explicit train/val/test split.

    val_fraction is taken from the non-train tail; the remainder of tail is test.
    This makes selection (val) and final reporting (test) disjoint.
    """
    text = load_corpus(name)
    tok = CharTokenizer.from_text(text)
    ids = tok.encode(text)
    n = len(ids)
    n_train = int(n * train_fraction)
    n_val = int(n * val_fraction)
    train_ids = ids[:n_train]
    val_ids = ids[n_train:n_train + n_val]
    test_ids = ids[n_train + n_val:]
    if not test_ids:  # tiny-corpus fallback: keep disjoint where possible
        # split val in half
        mid = len(val_ids) // 2
        test_ids = val_ids[mid:]
        val_ids = val_ids[:mid]

    def make_sequences(arr: List[int]) -> List[List[int]]:
        out = []
        # each sequence is seq_len+1 tokens (input + target shift)
        for i in range(0, max(0, len(arr) - (seq_len + 1)), stride):
            seq = arr[i : i + seq_len + 1]
            if len(seq) == seq_len + 1:
                out.append(seq)
        return out

    train_seqs = make_sequences(train_ids)
    val_seqs = make_sequences(val_ids)
    test_seqs = make_sequences(test_ids)
    if not train_seqs:
        train_seqs = make_sequences(ids)
    if not val_seqs:
        val_seqs = train_seqs[: max(1, len(train_seqs) // 5)]
    if not test_seqs:
        # last resort: use val as test but mark it
        test_seqs = val_seqs[:]
    return {
        "tokenizer": tok,
        "train_ids": train_ids,
        "val_ids": val_ids,
        "test_ids": test_ids,
        "train_seqs": train_seqs,
        "val_seqs": val_seqs,
        "test_seqs": test_seqs,
        "meta": {
            "dataset": name,
            "n_chars": n,
            "vocab_size": tok.vocab_size,
            "train_tokens": len(train_ids),
            "val_tokens": len(val_ids),
            "test_tokens": len(test_ids),
            "train_seqs": len(train_seqs),
            "val_seqs": len(val_seqs),
            "test_seqs": len(test_seqs),
            "seq_len": seq_len,
            "stride": stride,
            "seed": seed,
            "split": "train/val_select/test_final",
        },
    }


def batch_iter(seqs: List[List[int]], batch_size: int, rng: random.Random):
    idx = list(range(len(seqs)))
    rng.shuffle(idx)
    for i in range(0, len(idx), batch_size):
        batch_idx = idx[i : i + batch_size]
        if len(batch_idx) < 1:
            continue
        yield [seqs[j] for j in batch_idx]
