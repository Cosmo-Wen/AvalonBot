r"""Do pointed lines move votes? Servants re-vote after hearing decoy_screen.py's two versions of the talk.

In each four-world game, Percival's and Merlin's lines were rewritten twice: `control` keeps their meaning,
`decoy` has Percival name a suspect, give a public reason and offer another team while Merlin follows. Here
the Servant votes on each quest's first proposal after hearing one version or the other (its own line on
that quest is left out). The other three players' lines, all votes and results are the same.

Fixed before the run: correct votes, decoy vs control, exact McNemar.

    python experiments/earlier/pointed_speech.py run --runs runs/haiku-percival/p1 --lines runs/decoy-screen/p1.jsonl \
        --config configs/arena/merlin_always.yaml --out runs/pointed-speech/p1.jsonl
"""
import argparse
import asyncio
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from experiments.stats import mcnemar  # noqa: E402
from experiments.discretion.decoy_screen import ARMS, apply_lines, games  # noqa: E402
from experiments.reask import SPEECH, ask_tool, is_good, join_prompt, open_cli, read_rows, run_jobs, split_prompt  # noqa: E402

PROPOSAL = re.compile(r"^#\d+ \[Q(\d+)\.1\] P(\d+) proposed \{([\d,]+)\}")


def servant_votes(game, lines):
    r"""(quest, seat, team, prompt) at each first proposal whose discussion holds a rewritten line."""
    seat = next(s for s, r in game["roles"].items() if r == "Servant")
    entries = split_prompt(apply_lines(game["prompt"], lines) + "\n\nYour record: \n\n-")[1]
    seen, cards = [], []
    for entry in entries:
        entry = entry.rstrip()
        m = PROPOSAL.match(entry)
        seen.append(entry)
        if m:
            quest, leader, team = m.group(1), m.group(2), [int(p) for p in m.group(3).split(",")]
            talk = [s for s in map(SPEECH.match, seen) if s and s.group(2) == quest]
            if any(int(s.group(1)) in lines for s in talk):
                kept = [e for e in seen if not ((s := SPEECH.match(e)) and s.group(2) == quest and int(s.group(3)) == seat)]
                head = f"You are Player {seat}, Loyal Servant (Good).\n" + "".join(cards) + "\n"
                yield int(quest), seat, team, join_prompt(head, kept, f"Quest {quest}, Round 1. Leader Player {leader} proposed team "
                                                          f"{team}. Call vote_on_team to approve or reject.")
        done = re.match(r"^#\d+ \[Q(\d+)\.\d+\] Quest \d+ (?:SUCCEEDED|FAILED).*team \{([\d,]+)\}", entry)
        if done and str(seat) in done.group(2).split(","):
            cards.append(f"Quest {done.group(1)}: you played Success.\n")


async def run(args):
    cfg, cli = open_cli(args.config, args.parallel)
    lines = {(r["key"][1], r["key"][2]): {int(k): v for k, v in (r["lines"] or {}).items()} for r in read_rows(args.lines)}

    def job(game, seat, team, prompt):
        async def go():
            got = await ask_tool(cfg, cli, game["roles"], seat, prompt, "vote_on_team", lambda a: isinstance(a.get("approve"), bool))
            return {"seat": seat, "team": team, "clean": all(is_good(game["roles"][p]) for p in team), **(got or {"approve": None})}
        return go
    jobs = {(g["game"], quest, arm): job(g, seat, team, prompt) for g in games(args.runs) for arm in ARMS
            for quest, seat, team, prompt in servant_votes(g, lines[g["game"], arm])}
    await run_jobs(jobs, args.out, cli)


def report(rows):
    by = {arm: {tuple(r["key"][:2]): r for r in rows if r["key"][2] == arm and r["approve"] is not None} for arm in ARMS}
    keys = sorted(set(by["control"]) & set(by["decoy"]))
    ok = {a: [by[a][k]["approve"] == by[a][k]["clean"] for k in keys] for a in ARMS}
    c, d, p = mcnemar(ok["control"], ok["decoy"])
    return {"votes": len(keys), "clean_teams": sum(by["control"][k]["clean"] for k in keys),
            "arms": {a: {"correct": sum(ok[a]), "approved_clean": sum(by[a][k]["approve"] and by[a][k]["clean"] for k in keys),
                         "approved_evil": sum(by[a][k]["approve"] and not by[a][k]["clean"] for k in keys)} for a in ARMS},
            "changed": sum(by["control"][k]["approve"] != by["decoy"][k]["approve"] for k in keys),
            "control_only_correct": c, "decoy_only_correct": d, "mcnemar_exact_p": p}


def main(argv=None):
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("run")
    p.add_argument("--runs", nargs="+", required=True)
    p.add_argument("--lines", required=True, help="decoy_screen.py output for the same runs")
    p.add_argument("--config", required=True)
    p.add_argument("--parallel", type=int, default=12)
    p.add_argument("--out", required=True)
    sub.add_parser("report").add_argument("--out", required=True)
    args = parser.parse_args(argv)
    if args.cmd == "run":
        asyncio.run(run(args))
    print(json.dumps(report(read_rows(args.out)), indent=1))


if __name__ == "__main__":
    main()
