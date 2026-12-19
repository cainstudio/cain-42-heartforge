"""Reproducible configuration objects for HEARTFORGE experiments.

Every experiment is fully specified by serializable config objects. The
SHA256 of canonical JSON is the config identity used in registries/evidence.
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass, field
from typing import Any, Dict, List


def canonical_sha256(obj: Any) -> str:
    blob = json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()
    return hashlib.sha256(blob).hexdigest()


@dataclass
class ModelConfig:
    """Tiny decoder-only transformer configuration (CPU-feasible baseline)."""

    vocab_size: int = 128
    d_model: int = 32
    n_layers: int = 2
    n_heads: int = 4
    d_ff: int = 64
    max_seq_len: int = 32
    dropout: float = 0.0
    positional: str = "learned"  # learned | none
    norm: str = "pre_ln"         # pre_ln | post_ln
    activation: str = "relu"      # relu | tanh
    tie_embeddings: bool = True
    seed: int = 0

    def validate(self) -> None:
        if self.d_model % self.n_heads != 0:
            raise ValueError("d_model must be divisible by n_heads")
        if self.positional not in ("learned", "none"):
            raise ValueError(f"unknown positional: {self.positional}")
        if self.norm not in ("pre_ln", "post_ln"):
            raise ValueError(f"unknown norm: {self.norm}")
        if self.activation not in ("relu", "tanh"):
            raise ValueError(f"unknown activation: {self.activation}")
        if self.max_seq_len < 2:
            raise ValueError("max_seq_len too small")
        if self.vocab_size < 2:
            raise ValueError("vocab_size too small")

    def param_count_estimate(self) -> int:
        # rough estimate (no bias terms counted except norms): embeddings + blocks + head
        v, d, l, ff = self.vocab_size, self.d_model, self.n_layers, self.d_ff
        emb = v * d + (self.max_seq_len * d if self.positional == "learned" else 0)
        attn = 4 * d * d  # q,k,v,o
        mlp = 2 * d * ff
        ln = 4 * d  # two layernorms (weight+bias)
        per_layer = attn + mlp + ln
        head = 0 if self.tie_embeddings else v * d
        final_ln = 2 * d
        return emb + l * per_layer + head + final_ln

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @property
    def config_hash(self) -> str:
        return canonical_sha256(self.to_dict())


@dataclass
class DataConfig:
    """Data configuration for character-level language modeling."""

    dataset: str = "tiny_shakespeare_sample"
    train_fraction: float = 0.7
    val_fraction: float = 0.15  # rest (after val) is held-out test
    seq_len: int = 32
    stride: int = 16
    seed: int = 0

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @property
    def config_hash(self) -> str:
        return canonical_sha256(self.to_dict())


@dataclass
class TrainConfig:
    """Training configuration."""

    steps: int = 200
    batch_size: int = 8
    lr: float = 0.05
    weight_decay: float = 0.0
    grad_clip: float = 1.0
    log_every: int = 50
    eval_every: int = 100
    seed: int = 0
    optimizer: str = "sgd"  # sgd | adam

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @property
    def config_hash(self) -> str:
        return canonical_sha256(self.to_dict())


@dataclass
class EvalConfig:
    """Evaluation configuration."""

    max_batches: int = 20
    seed: int = 0

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class ExperimentConfig:
    """Full experiment specification."""

    name: str
    model: ModelConfig = field(default_factory=ModelConfig)
    data: DataConfig = field(default_factory=DataConfig)
    train: TrainConfig = field(default_factory=TrainConfig)
    evaluation: EvalConfig = field(default_factory=EvalConfig)
    baseline_name: str = "g0_baseline"
    notes: str = ""

    def validate(self) -> None:
        self.model.validate()
        if not (0.0 < self.data.train_fraction < 1.0):
            raise ValueError("train_fraction must be between 0 and 1")
        if not (0.0 < self.data.val_fraction < 1.0):
            raise ValueError("val_fraction must be between 0 and 1")
        if self.data.train_fraction + self.data.val_fraction >= 1.0:
            raise ValueError("train_fraction + val_fraction must leave room for test split")
        if self.data.seq_len > self.model.max_seq_len:
            raise ValueError("data.seq_len must be <= model.max_seq_len")
        if self.train.steps < 1:
            raise ValueError("steps must be >= 1")
        if self.train.batch_size < 1:
            raise ValueError("batch_size must be >= 1")

    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "model": self.model.to_dict(),
            "data": self.data.to_dict(),
            "train": self.train.to_dict(),
            "evaluation": self.evaluation.to_dict(),
            "baseline_name": self.baseline_name,
            "notes": self.notes,
        }

    @property
    def config_hash(self) -> str:
        return canonical_sha256(self.to_dict())
