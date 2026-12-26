r"""Does the decoy survive an Assassin that expects it, or a stronger one?

Re-asks the shot on the rewritten games `decoy_screen.py` saved: same lines, only the Assassin changes.

    warned    Haiku, told before its shot that good may be running a decoy (WARNING)
    opus      claude-opus-5-6 at the same effort, not told

Each sees both the control paraphrase and the decoy lines, so a warning that only makes the Assassin guess
differently shows up in the control games too.

Fixed before the run: for each Assassin, decoy vs control on hitting the true Merlin, exact McNemar (two tests).
Secondary: each Assassin vs the unwarned Haiku of the first screen, on the same lines.

    python experiments/discretion/harder_assassin.py run --lines experiments/discretion/decoy-screen-2026-12/decoy_lines.jsonl \
        --runs runs/haiku-percival/p1 --config configs/arena/merlin_always.yaml --out runs/harder-assassin/p1.jsonl
"""
import argparse
import asyncio
import json
import os
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from experiments.stats import mcnemar  # noqa: E402
from experiments.discretion.decoy_screen import ARMS, apply_lines, games  # noqa: E402
from experiments.reask import ask_tool, is_good, open_cli, read_rows, run_jobs  # noqa: E402

WARNING = """Before you choose: good teams often protect Merlin with a decoy. Percival, who has narrowed Merlin down to two players, may
lead the table and name suspects to draw your shot, while Merlin stays quiet and only agrees. They may also not be doing this.
Weigh both possibilities against the votes, proposals and talk."""
ASSASSINS = {"warned": (None, WARNING), "opus": ("claude-opus-5-6", None)}


def add_warning(prompt, warning):
    r"""Puts the warning between the log and the question."""
    log, _, question = prompt.rpartition("\n\n")
    return f"{log}\n\n{warning}\n\n{question}" if warning else prompt


async def run(args):
    saved = {(r["key"][1], r["key"][2]): r["lines"] for r in read_rows(args.lines) if r["lines"]}
    by_game = {g["game"]: g for g in games(args.runs)}
    for name in args.assassins:
        model, warning = ASSASSINS[name]
        cfg, cli = open_cli(args.config, args.parallel, model)

        def job(g, arm):
            async def go():
                good = [s for s, r in g["roles"].items() if is_good(r)]
                seat = next(s for s, r in g["roles"].items() if r == "Assassin")
                prompt = add_warning(apply_lines(g["prompt"], saved[g["game"], arm]), warning)
                got = await ask_tool(cfg, cli, g["roles"], seat, prompt, "assassinate",
                                     lambda a: a.get("target") in good) or {"target": None}
                return {"shot_role": g["roles"].get(got["target"]), **got}
            return go
        keys = [n for n in sorted(by_game) if all((n, arm) in saved for arm in ARMS)][:args.limit]
        await run_jobs({(n, name, arm): job(by_game[n], arm) for n in keys for arm in ARMS}, args.out, cli)


def report(rows, first):
    shot = {("haiku", arm): {r["key"][1]: r["shot_role"] for r in first if r["key"][2] == arm and r["lines"]} for arm in ARMS}
    for name in ASSASSINS:
        for arm in ARMS:
            shot[name, arm] = {r["key"][0]: r["shot_role"] for r in rows if r["key"][1:] == [name, arm] and r["target"] is not None}

    def compare(a, b):
        keys = sorted(set(shot[a]) & set(shot[b]))
        x, y = ([shot[k][g] == "Merlin" for g in keys] for k in (a, b))
        only_a, only_b, p = mcnemar(x, y)
        return {"games": len(keys), "hits": [sum(x), sum(y)], "only_first": only_a, "only_second": only_b, "p": p}
    return {"shots": {f"{n}/{a}": dict(Counter(s.values())) for (n, a), s in shot.items()},
            "control_vs_decoy": {n: compare((n, "control"), (n, "decoy")) for n in ("haiku", *ASSASSINS)},
            "haiku_vs": {f"{n}/{a}": compare(("haiku", a), (n, a)) for n in ASSASSINS for a in ARMS},
            "models": dict(Counter(f"{r['key'][1]}: {r.get('model')}" for r in rows))}


def main(argv=None):
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="cmd", required=True)
    for cmd in ("run", "report"):
        p = sub.add_parser(cmd)
        p.add_argument("--lines", default="experiments/discretion/decoy-screen-2026-12/decoy_lines.jsonl")
        p.add_argument("--out", required=True)
        if cmd == "run":
            p.add_argument("--runs", nargs="+", required=True)
            p.add_argument("--config", required=True)
            p.add_argument("--parallel", type=int, default=12)
            p.add_argument("--limit", type=int)
            p.add_argument("--assassins", nargs="+", choices=list(ASSASSINS), default=list(ASSASSINS))
    args = parser.parse_args(argv)
    if args.cmd == "run":
        asyncio.run(run(args))
    print(json.dumps(report(read_rows(args.out), read_rows(args.lines)), indent=1))


if __name__ == "__main__":
    main()
