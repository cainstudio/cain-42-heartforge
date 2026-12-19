"""Minimal scalar autograd engine (educational, CPU-only).

This is a small Value-based autodiff core used by HEARTFORGE tiny models.
It is intentionally simple and slow; it exists to make training real,
inspectable, and dependency-free for baseline experiments.
"""
from __future__ import annotations

import math
import random
from typing import Iterable, List, Tuple


class Value:
    __slots__ = ("data", "grad", "_prev", "_op", "_backward")

    def __init__(self, data: float, _children: Tuple["Value", ...] = (), _op: str = ""):
        self.data = float(data)
        self.grad = 0.0
        self._prev = _children
        self._op = _op
        self._backward = lambda: None

    def __repr__(self) -> str:
        return f"Value(data={self.data:.6g}, grad={self.grad:.6g})"

    def __add__(self, other):
        other = other if isinstance(other, Value) else Value(other)
        out = Value(self.data + other.data, (self, other), "+")

        def _backward():
            self.grad += out.grad
            other.grad += out.grad

        out._backward = _backward
        return out

    def __radd__(self, other):
        return self + other

    def __mul__(self, other):
        other = other if isinstance(other, Value) else Value(other)
        out = Value(self.data * other.data, (self, other), "*")

        def _backward():
            self.grad += other.data * out.grad
            other.grad += self.data * out.grad

        out._backward = _backward
        return out

    def __rmul__(self, other):
        return self * other

    def __neg__(self):
        return self * -1

    def __sub__(self, other):
        return self + (-other)

    def __rsub__(self, other):
        return other + (-self)

    def __truediv__(self, other):
        other = other if isinstance(other, Value) else Value(other)
        return self * other.pow(-1)

    def __rtruediv__(self, other):
        return (self.pow(-1)) * other

    def pow(self, exponent: float):
        assert isinstance(exponent, (int, float))
        out = Value(self.data ** exponent, (self,), f"**{exponent}")

        def _backward():
            self.grad += exponent * (self.data ** (exponent - 1)) * out.grad

        out._backward = _backward
        return out

    def tanh(self):
        t = math.tanh(self.data)
        out = Value(t, (self,), "tanh")

        def _backward():
            self.grad += (1 - t * t) * out.grad

        out._backward = _backward
        return out

    def relu(self):
        out = Value(self.data if self.data > 0 else 0.0, (self,), "relu")

        def _backward():
            self.grad += (1.0 if self.data > 0 else 0.0) * out.grad

        out._backward = _backward
        return out

    def exp(self):
        e = math.exp(max(-20.0, min(20.0, self.data)))
        out = Value(e, (self,), "exp")

        def _backward():
            self.grad += e * out.grad

        out._backward = _backward
        return out

    def log(self):
        eps = 1e-12
        out = Value(math.log(self.data + eps), (self,), "log")

        def _backward():
            self.grad += (1.0 / (self.data + eps)) * out.grad

        out._backward = _backward
        return out

    def backward(self):
        topo: List[Value] = []
        seen = set()

        def build(v: Value):
            if id(v) not in seen:
                seen.add(id(v))
                for child in v._prev:
                    build(child)
                topo.append(v)

        build(self)
        self.grad = 1.0
        for v in reversed(topo):
            v._backward()


def zeros(n: int) -> List[Value]:
    return [Value(0.0) for _ in range(n)]


def randn_vec(n: int, rng: random.Random, scale: float = 0.1) -> List[Value]:
    # Box-Muller
    out = []
    for _ in range((n + 1) // 2):
        u1 = max(1e-12, rng.random())
        u2 = rng.random()
        z0 = math.sqrt(-2.0 * math.log(u1)) * math.cos(2 * math.pi * u2)
        z1 = math.sqrt(-2.0 * math.log(u1)) * math.sin(2 * math.pi * u2)
        out.append(Value(z0 * scale))
        if len(out) < n:
            out.append(Value(z1 * scale))
    return out


def dot(a: List[Value], b: List[Value]) -> Value:
    assert len(a) == len(b)
    s = Value(0.0)
    for x, y in zip(a, b):
        s = s + x * y
    return s


def linear(x: List[Value], w: List[List[Value]], b: List[Value] = None) -> List[Value]:
    # w: [out][in]
    out = []
    for i, row in enumerate(w):
        v = dot(row, x)
        if b is not None:
            v = v + b[i]
        out.append(v)
    return out


def softmax(logits: List[Value]) -> List[Value]:
    m = max(v.data for v in logits)
    exps = [(v - m).exp() for v in logits]
    s = Value(0.0)
    for e in exps:
        s = s + e
    return [e / s for e in exps]


def cross_entropy(logits: List[Value], target: int) -> Value:
    probs = softmax(logits)
    return -(probs[target].log())


def clip_grad(params: List[Value], max_norm: float) -> float:
    total = math.sqrt(sum((p.grad * p.grad) for p in params))
    if total > max_norm and total > 0:
        scale = max_norm / total
        for p in params:
            p.grad *= scale
    return total
