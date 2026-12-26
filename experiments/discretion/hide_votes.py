r"""Merlin's votes give Merlin away. Does hiding them help, on finished games?

At a human table almost everyone approves the first team, so a "no" there is either noise or knowledge. These bots
never vote no for noise. Edits only Merlin's votes, and only where the team's result stays the same without them:

    cast      votes as cast
    custom    Merlin approves every quest 1 team, as people do
    blend     + Merlin votes with the majority for the rest of the game

All talk is removed in every arm: the table keeps asking Merlin to explain those votes, so an edited vote next to the
original talk would contradict it. The Assassin sees teams, votes and quest results.

Fixed before the run: `blend` vs `cast` on Opus hitting the true Merlin, exact McNemar, on the first `--limit` games (by number)
where blending changes a vote. `custom` is only scored by the coded Assassin.

    python experiments/discretion/hide_votes.py plan      # counts, and the coded Assassin, no calls
    python experiments/discretion/hide_votes.py run --limit 19
    python experiments/discretion/hide_votes.py run --limit 19 --warn --out runs/hide-votes/warned.jsonl

`--warn` tells the Assassin before its shot that Merlin may be hiding votes (WARNING). Fixed before that run: the same test,
blend vs cast; and warned vs unwarned on the blended votes is secondary.
"""
import argparse
import asyncio
import json
import os
import random
import re
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from experiments.stats import mcnemar  # noqa: E402
from experiments.discretion.decoy_screen import games, public_entries  # noqa: E402
from experiments.discretion.harder_assassin import add_warning  # noqa: E402
from experiments.reask import SPEECH, ask_tool, is_good, join_prompt, open_cli, read_rows, run_jobs, split_prompt  # noqa: E402

LINES = "experiments/discretion/decoy-screen-2026-12/decoy_lines.jsonl"
OPUS = "claude-opus-5-6"
VOTES = re.compile(r"^#\d+ \[Q(\d+)\.\d+\] Team (?:APPROVED|REJECTED) \((P0:[YN](?:, P\d:[YN])+)\)")
TEAM = re.compile(r"^#\d+ \[Q\d+\.\d+\] P\d+ proposed \{([\d,]+)\}")
ARMS = ("cast", "blend")
WARNING = """Before you choose: a careful Merlin often hides in the votes, approving the first team like everyone else and going along with
the majority even when the team has evil on it, while Percival or a Servant may reject evil teams and look better informed. They
may also not be doing this. Weigh both possibilities against the votes, proposals and quest results."""


def hide(prompt, merlin, arm):
    r"""(edited prompt, quests where Merlin's vote changed)"""
    head, _, tail = prompt.rpartition("\n\n")
    before, _, log = head.partition("Everything you have observed:\n")
    entries, changed = [], []
    for line in log.split("\n"):
        m = VOTES.match(line)
        if m:
            quest, votes = int(m.group(1)), dict(v.split(":") for v in m.group(2).split(", "))
            others = sum(v == "Y" for p, v in votes.items() if p != f"P{merlin}")
            want = "Y" if quest == 1 else ("Y" if others >= 3 else "N")
            if others != 2 and votes[f"P{merlin}"] != want and (quest == 1 or arm == "blend"):
                line = line.replace(f"P{merlin}:{votes[f'P{merlin}']}", f"P{merlin}:{want}", 1)
                changed.append(quest)
        entries.append(line)
    return join_prompt(before, entries, tail), changed


def reader_odds(prompt, roles, troll=0.0, rng=None):
    r"""The coded Assassin's chance of shooting Merlin from the votes in this log. `troll`: chance that each other good
    player's quest 1 "yes" becomes a "no" where that leaves the result alone."""
    good = [s for s, r in roles.items() if is_good(r)]
    merlin = next(s for s in good if roles[s] == "Merlin")
    right, team = dict.fromkeys(good, 0), []
    for line in prompt.split("\n"):
        t, m = TEAM.match(line), VOTES.match(line)
        if t:
            team = [int(s) for s in t.group(1).split(",")]
        elif m:
            votes = {int(v[1]): v[3] == "Y" for v in m.group(2).split(", ")}
            for s in good:
                if s != merlin and int(m.group(1)) == 1 and votes[s] and troll and rng.random() < troll and sum(votes.values()) != 3:
                    votes[s] = False
            for s in good:
                right[s] += votes[s] == all(x in good for x in team)
    top = [s for s in good if right[s] == max(right.values())]
    return (merlin in top) / len(top)


def load(run):
    keep = {r["key"][1] for r in read_rows(LINES) if r["lines"]}
    for g in games([run]):
        if g["game"] in keep:
            merlin = next(s for s, r in g["roles"].items() if r == "Merlin")
            head, entries, question = split_prompt(g["prompt"])
            cast = join_prompt(head, [e for e in public_entries(entries) if not SPEECH.match(e)], question)
            yield g, {"cast": (cast, []), **{arm: hide(cast, merlin, arm) for arm in ("custom", "blend")}}


def plan(run):
    table = list(load(run))
    out = {"games": len(table)}
    for arm in ("cast", "custom", "blend"):
        changed = [p[arm][1] for _, p in table]
        out[arm] = {"games_changed": sum(map(bool, changed)), "votes_changed": dict(sorted(Counter(q for c in changed for q in c).items())),
                    "coded_assassin_hits": round(sum(reader_odds(p[arm][0], g["roles"]) for g, p in table), 1)}
    rng = random.Random(0)
    out["coded_assassin_hits_with_trolls"] = {arm: {t: round(sum(reader_odds(p[arm][0], g["roles"], t, rng) for _ in range(200)
                                                                 for g, p in table) / 200, 1) for t in (0.1, 0.25, 0.5)}
                                              for arm in ("cast", "custom")}
    return out


async def run(args):
    cfg, cli = open_cli(args.config, args.parallel, OPUS)

    def job(g, prompt):
        async def go():
            good = [s for s, r in g["roles"].items() if is_good(r)]
            seat = next(s for s, r in g["roles"].items() if r == "Assassin")
            got = await ask_tool(cfg, cli, g["roles"], seat, prompt, "assassinate", lambda a: a.get("target") in good) or {"target": None}
            return {"shot_role": g["roles"].get(got["target"]), **got}
        return go
    changed = sorted(((g, p) for g, p in load(args.run) if p["blend"][1]), key=lambda x: x[0]["game"])[:args.limit]
    await run_jobs({(g["game"], arm): job(g, add_warning(p[arm][0], args.warn and WARNING)) for g, p in changed for arm in ARMS}, args.out, cli)


def report(rows, run):
    shot = {arm: {r["key"][0]: r["shot_role"] for r in rows if r["key"][1] == arm and r["target"] is not None} for arm in ARMS}
    keys = sorted(set(shot["cast"]) & set(shot["blend"]))
    x, y = ([shot[arm][g] == "Merlin" for g in keys] for arm in ARMS)
    a, b, p = mcnemar(x, y)
    odds = {arm: round(sum(reader_odds(p[arm][0], g["roles"]) for g, p in load(run) if g["game"] in keys), 1) for arm in ARMS}
    return {"games": len(keys), "shots": {arm: dict(Counter(shot[arm][g] for g in keys)) for arm in ARMS}, "cast_only": a, "blend_only": b,
            "p": p, "coded_assassin_hits": odds}


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("cmd", choices=["plan", "run", "report"])
    parser.add_argument("--run", default="runs/haiku-percival/p1")
    parser.add_argument("--config", default="configs/arena/merlin_always.yaml")
    parser.add_argument("--parallel", type=int, default=16)
    parser.add_argument("--limit", type=int)
    parser.add_argument("--warn", action="store_true")
    parser.add_argument("--out", default="runs/hide-votes/p1.jsonl")
    args = parser.parse_args(argv)
    if args.cmd == "plan":
        return print(json.dumps(plan(args.run), indent=1))
    if args.cmd == "run":
        asyncio.run(run(args))
    print(json.dumps(report(read_rows(args.out), args.run), indent=1))


if __name__ == "__main__":
    main()
