r"""Paired tests shared by the experiments."""
from math import comb


def mcnemar(x, y):
    r"""Exact two-sided McNemar p for paired booleans: (x-only, y-only, p)."""
    x_only = sum(a and not b for a, b in zip(x, y))
    y_only = sum(b and not a for a, b in zip(x, y))
    t = x_only + y_only
    p = 1.0 if t == 0 else min(1.0, 2 * sum(comb(t, j) for j in range(min(x_only, y_only) + 1)) / 2 ** t)
    return x_only, y_only, round(p, 4)
