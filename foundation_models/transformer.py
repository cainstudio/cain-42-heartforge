"""Tiny decoder-only transformer built on the scalar autograd engine.

This is intentionally small and CPU-feasible. It is a real neural network with
real gradients and trainable parameters, not a mock. Scale is limited by the
pure-Python scalar autograd runtime.
"""
from __future__ import annotations

import math
import random
from typing import Dict, List, Tuple

from foundation_models.micrograd import Value, clip_grad, cross_entropy, dot, linear, randn_vec, softmax, zeros


def _layer_norm(x: List[Value], w: List[Value], b: List[Value], eps: float = 1e-5) -> List[Value]:
    n = len(x)
    mean = sum(v.data for v in x) / n
    var = sum((v.data - mean) ** 2 for v in x) / n
    inv = 1.0 / math.sqrt(var + eps)
    # compute normalized using Values for grad flow through x
    mean_v = sum(x, Value(0.0)) * (1.0 / n)
    # Use constant inv/mean approximation for stability in tiny scalar engine? No - keep differentiable.
    # Differentiable layernorm:
    diff = [xi - mean_v for xi in x]
    var_v = sum((d * d for d in diff), Value(0.0)) * (1.0 / n)
    inv_v = (var_v + eps).pow(-0.5)
    return [w[i] * diff[i] * inv_v + b[i] for i in range(n)]


class TinyTransformerLM:
    def __init__(self, config):
        self.cfg = config
        config.validate()
        rng = random.Random(config.seed)
        d = config.d_model
        v = config.vocab_size
        n_heads = config.n_heads
        d_head = d // n_heads
        s = 0.08

        def mat(out, inp):
            return [randn_vec(inp, rng, s) for _ in range(out)]

        def vec(n, fill=0.0):
            return [Value(fill) for _ in range(n)]

        self.tok_emb = mat(v, d)
        self.pos_emb = mat(config.max_seq_len, d) if config.positional == "learned" else None
        self.blocks = []
        for _ in range(config.n_layers):
            block = {
                "ln1_w": [Value(1.0) for _ in range(d)],
                "ln1_b": vec(d),
                "q": mat(d, d),
                "k": mat(d, d),
                "v": mat(d, d),
                "o": mat(d, d),
                "ln2_w": [Value(1.0) for _ in range(d)],
                "ln2_b": vec(d),
                "fc1": mat(config.d_ff, d),
                "fc1_b": vec(config.d_ff),
                "fc2": mat(d, config.d_ff),
                "fc2_b": vec(d),
            }
            self.blocks.append(block)
        self.ln_f_w = [Value(1.0) for _ in range(d)]
        self.ln_f_b = vec(d)
        self.head = None if config.tie_embeddings else mat(v, d)

    def parameters(self) -> List[Value]:
        ps: List[Value] = []
        for row in self.tok_emb:
            ps.extend(row)
        if self.pos_emb is not None:
            for row in self.pos_emb:
                ps.extend(row)
        for b in self.blocks:
            for k, val in b.items():
                if isinstance(val, list) and val and isinstance(val[0], Value):
                    ps.extend(val)
                elif isinstance(val, list) and val and isinstance(val[0], list):
                    for row in val:
                        ps.extend(row)
        ps.extend(self.ln_f_w)
        ps.extend(self.ln_f_b)
        if self.head is not None:
            for row in self.head:
                ps.extend(row)
        return ps

    def param_count(self) -> int:
        return len(self.parameters())

    def _act(self, x: Value) -> Value:
        return x.relu() if self.cfg.activation == "relu" else x.tanh()

    def forward_logits(self, token_ids: List[int]) -> List[List[Value]]:
        """Return logits for each position (causal). token_ids length <= max_seq_len."""
        cfg = self.cfg
        d = cfg.d_model
        n_heads = cfg.n_heads
        d_head = d // n_heads
        T = len(token_ids)
        assert T <= cfg.max_seq_len

        # embeddings
        xs: List[List[Value]] = []
        for t, tid in enumerate(token_ids):
            e = [self.tok_emb[tid][j] for j in range(d)]
            if self.pos_emb is not None:
                e = [e[j] + self.pos_emb[t][j] for j in range(d)]
            xs.append(e)

        for block in self.blocks:
            # attention
            x_in = xs
            if cfg.norm == "pre_ln":
                x_norm = [_layer_norm(x, block["ln1_w"], block["ln1_b"]) for x in x_in]
            else:
                x_norm = x_in
            qs = [linear(x, block["q"]) for x in x_norm]
            ks = [linear(x, block["k"]) for x in x_norm]
            vs = [linear(x, block["v"]) for x in x_norm]
            attn_out: List[List[Value]] = [[Value(0.0) for _ in range(d)] for _ in range(T)]
            scale = 1.0 / math.sqrt(d_head)
            for h in range(n_heads):
                hs = h * d_head
                he = hs + d_head
                for i in range(T):
                    # causal attention over 0..i
                    scores = []
                    for j in range(i + 1):
                        s = Value(0.0)
                        for k in range(hs, he):
                            s = s + qs[i][k] * ks[j][k]
                        scores.append(s * scale)
                    weights = softmax(scores)
                    for k in range(hs, he):
                        val = Value(0.0)
                        for j, wj in enumerate(weights):
                            val = val + wj * vs[j][k]
                        attn_out[i][k] = attn_out[i][k] + val
            # output projection + residual
            xs = []
            for i in range(T):
                ao = linear(attn_out[i], block["o"])
                r = [x_in[i][j] + ao[j] for j in range(d)]
                if cfg.norm == "post_ln":
                    r = _layer_norm(r, block["ln1_w"], block["ln1_b"])
                # ffn
                x_ff_in = _layer_norm(r, block["ln2_w"], block["ln2_b"]) if cfg.norm == "pre_ln" else r
                h1 = [self._act(v) for v in linear(x_ff_in, block["fc1"], block["fc1_b"])]
                h2 = linear(h1, block["fc2"], block["fc2_b"])
                out = [r[j] + h2[j] for j in range(d)]
                if cfg.norm == "post_ln":
                    out = _layer_norm(out, block["ln2_w"], block["ln2_b"])
                xs.append(out)

        logits_all = []
        for i in range(T):
            x = _layer_norm(xs[i], self.ln_f_w, self.ln_f_b)
            if self.head is None:
                # tie embeddings: logits = x dot tok_emb[v]
                logits = [dot(x, self.tok_emb[vocab_i]) for vocab_i in range(cfg.vocab_size)]
            else:
                logits = linear(x, self.head)
            logits_all.append(logits)
        return logits_all

    def loss_on_sequence(self, token_ids: List[int]) -> Tuple[Value, int]:
        """Next-token prediction loss for a sequence. Returns (loss_sum, n_tokens)."""
        # input: token_ids[:-1], targets: token_ids[1:]
        if len(token_ids) < 2:
            return Value(0.0), 0
        inp = token_ids[:-1]
        targets = token_ids[1:]
        logits_all = self.forward_logits(inp)
        loss = Value(0.0)
        n = 0
        for logits, tgt in zip(logits_all, targets):
            loss = loss + cross_entropy(logits, tgt)
            n += 1
        return loss, n

    def zero_grad(self):
        for p in self.parameters():
            p.grad = 0.0

    def grad_norm(self) -> float:
        return math.sqrt(sum(p.grad * p.grad for p in self.parameters()))

    def state_dict(self) -> Dict:
        # serialize parameter data only (for checkpointing)
        return {
            "config": self.cfg.to_dict(),
            "params": [p.data for p in self.parameters()],
        }

    def load_state_data(self, data: List[float]):
        ps = self.parameters()
        if len(data) != len(ps):
            raise ValueError(f"param count mismatch: {len(data)} != {len(ps)}")
        for p, v in zip(ps, data):
            p.data = float(v)


def make_model(config):
    return TinyTransformerLM(config)
