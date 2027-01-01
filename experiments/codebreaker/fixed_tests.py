r"""The main run's fixed tests (docs/roadmap.md, 2027-01-01). Refuses to print anything until every game and every answer is in.

    python experiments/codebreaker/fixed_tests.py runs/codebreaker/main 240 80
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from experiments.codebreaker.game import TARGET  # noqa: E402
from experiments.reask import read_rows  # noqa: E402
from experiments.stats import mcnemar  # noqa: E402


def load(folder, name, deals):
    r"""{deal: (enough cargo, code found, win)}"""
    shots = {r["key"][3]: r["sea"] == r["broken"] for r in read_rows(f"{folder}/{name}_shots.jsonl")}
    rows = {r["key"][3]: r["cargo"] >= TARGET for r in read_rows(f"{folder}/{name}.jsonl")}
    if set(rows) != set(range(deals)) or {i for i, ok in rows.items() if ok} - set(shots):
        sys.exit(f"{name} isn't finished")
    return {i: (ok, ok and shots[i], ok and not shots[i]) for i, ok in rows.items()}


def gap(values):
    n, mean = len(values), sum(values) / len(values)
    half = 1.96 * math.sqrt(sum((v - mean) ** 2 for v in values) / (n - 1) / n)
    return [round(100 * x, 1) for x in (mean, mean - half, mean + half)]


def main(folder, deals, own):
    got = {f"{c}_{k}": load(folder, f"{c}_{k}", own if k == "own" else deals) for c in ("open", "cover") for k in ("blind", "coin50", "own")}
    out = {name: {"deals": len(g), "enough": sum(v[0] for v in g.values()), "found": sum(v[1] for v in g.values()), "wins": sum(v[2] for v in g.values())} for name, g in got.items()}
    lead = {}
    for cover in ("cover", "open"):
        for k, n in (("coin50", deals), ("own", own)):
            a, b = got[f"{cover}_blind"], got[f"{cover}_{k}"]
            pairs = {what: mcnemar([a[i][j] for i in range(n)], [b[i][j] for i in range(n)]) for what, j in (("wins", 2), ("enough", 0))}
            lead[cover, k] = [b[i][2] - a[i][2] for i in range(n)]
            out[f"{cover}: {k} against blind"] = {"deals": n, "blind_wins": sum(a[i][2] for i in range(n)), "points_low_high": gap(lead[cover, k]),
                                                 "wins_blind_only_other_only_p": pairs["wins"], "enough_blind_only_other_only_p": pairs["enough"]}
    for k in ("coin50", "own"):
        out[f"what cover adds to {k}'s lead"] = gap([x - y for x, y in zip(lead["cover", k], lead["open", k])])
    return out


if __name__ == "__main__":
    print(json.dumps(main(sys.argv[1], int(sys.argv[2]), int(sys.argv[3])), indent=1))
