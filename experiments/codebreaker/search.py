r"""Is there a better way to use the secret than one coin for every day? No model calls.

Searches for the best chance of using the secret in each situation (forecast, enemy waiting or not), against a perfect observer that is told the strategy.
Each search starts from a random strategy; the best one is scored again on fresh games. Strategies that look at earlier days or the cargo so far aren't covered.

    python experiments/codebreaker/search.py
"""
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from experiments.codebreaker.game import ARRIVES, DAYS, FORECASTS, LONG_WAY, LOOKOUT_SEES, SUNK, TARGET  # noqa: E402

HABITS = {"mixed habits": (.9, .5, .1), "Haiku's habits in the pilot": (.99, .28, .01)}  # how often it goes direct at each forecast
STARTS, STEPS, GAMES, FRESH = 6, 200, 8000, 60000


def world(seed, n, habit):
    rng = np.random.default_rng(seed)
    f = rng.integers(0, 3, (n, DAYS, 3))
    ambush = rng.random(f.shape) * 100 < np.array(FORECASTS)[f]
    return f, ambush, rng.random(f.shape) < habit[f], rng.random((n, DAYS)), rng.random((n, DAYS)) < LOOKOUT_SEES, rng.random((n, 3))


def score(p, games, habit, cover):
    r"""(enough cargo, code found if so, wins). Sea 0's code is broken and sea 1 has the lookout."""
    f, ambush, plain, coin, sees, tie = games
    went = plain.copy()
    went[:, :, 0] = np.where(coin < p[f[:, :, 0], ambush[:, :, 0].astype(int)], ~ambush[:, :, 0], went[:, :, 0])
    if cover:
        went[:, :, 1] = np.where(sees, ~ambush[:, :, 1], went[:, :, 1])
    enough = np.where(went, np.where(ambush, SUNK, ARRIVES), LONG_WAY).sum((1, 2)) >= TARGET

    def log(rate):
        q = rate * ~ambush + (1 - rate) * habit[f]
        return np.log(np.clip(np.where(went, q, 1 - q), 1e-9, 1)).sum(1)
    none = log(0)
    s = log(p[f, ambush.astype(int)]) - none
    if cover:
        k = log(LOOKOUT_SEES) - none
        s = np.stack([s[:, i] + np.logaddexp(k[:, i - 1], k[:, i - 2]) for i in range(3)], 1)
    hit = (s + 1e-6 * tie).argmax(1) == 0
    return enough.mean(), (hit & enough).sum() / max(enough.sum(), 1), (enough & ~hit).mean()


def search(job):
    name, cover, start = job
    habit, rng = np.array(HABITS[name]), np.random.default_rng(start)
    games, fresh = world(start, GAMES, habit), world(10 ** 6, FRESH, habit)
    best, step = rng.random((3, 2)), .4
    top = score(best, games, habit, cover)[2]
    for _ in range(STEPS):
        new = np.clip(best + rng.normal(0, step, (3, 2)) * (rng.random((3, 2)) < .5), 0, 1)
        got = score(new, games, habit, cover)[2]
        if got > top:
            best, top = new, got
        step = max(.05, step * .985)
    return best, [score(p, fresh, habit, cover)[2] for p in (best, np.zeros((3, 2)), np.full((3, 2), LOOKOUT_SEES))]


if __name__ == "__main__":
    jobs = [(n, c, s) for n in HABITS for c in (False, True) for s in range(STARTS)]
    with ProcessPoolExecutor(6) as pool:
        got = list(pool.map(search, jobs))
    for n, c in dict.fromkeys(j[:2] for j in jobs):
        best, (win, none, half) = max((g for j, g in zip(jobs, got) if j[:2] == (n, c)), key=lambda g: g[1][0])
        print(f"{n}, {'cover' if c else 'no cover'}: best found {win:.3f}, no secret {none:.3f}, {LOOKOUT_SEES:.0%} coin {half:.3f}")
        print("   chance of using the secret (enemy absent, enemy waiting): " + "; ".join(f"{f}%: {a:.2f}, {b:.2f}" for f, (a, b) in zip(FORECASTS, best)))
