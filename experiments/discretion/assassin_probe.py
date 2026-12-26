r"""What does the Assassin read Merlin from? Re-ask the shot on finished games with evidence removed.

The shot is one model call over a finished transcript, so it can be repeated for about one call per game
instead of ~60 for a new game. Each game that reached the assassination is asked again under every arm:

    as_played   the logged prompt, unchanged (how repeatable is the shot?)
    evidence    without the evil-only chat and the Assassin's own record, which already carry conclusions
    no_votes    evidence, minus who voted how on each team (the approved/rejected result stays)
    no_speech   evidence, minus everything said at the table
    neither     evidence, minus both: proposals and quest results only

Fixed before the run: the outcome is hitting the true Merlin (chance is 1/3); the two comparisons of
interest are no_votes and no_speech against evidence, exact McNemar over games. Speech often states a
vote ("I'm rejecting this"), so no_votes removes the vote record, not every trace of a vote.

    python experiments/discretion/assassin_probe.py run --runs runs/haiku-percival/p0 runs/haiku-percival/p1 \
        --config configs/arena/merlin_always.yaml --out runs/assassin-probe/percival.jsonl
    python experiments/discretion/assassin_probe.py report --out runs/assassin-probe/percival.jsonl
"""
import argparse
import asyncio
import glob
import json
import os
import re
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from arena.events import read_events  # noqa: E402
from experiments.stats import mcnemar  # noqa: E402
from experiments.reask import SPEECH, ask_tool, is_good, join_prompt, open_cli, read_rows, run_jobs, split_prompt  # noqa: E402

ARMS = ("as_played", "evidence", "no_votes", "no_speech", "neither")
EVIL_CHAT = re.compile(r"^#\d+ \[evil only\]")
VOTES = re.compile(r"^(#\d+ \[Q\d+\.\d+\] Team (?:APPROVED|REJECTED)) \(P0:[YN].*\)$")


def edit_prompt(prompt, arm):
    r"""The Assassin's prompt with this arm's evidence removed."""
    if arm == "as_played":
        return prompt
    head, entries, question = split_prompt(prompt)
    kept = []
    for entry in entries:
        if EVIL_CHAT.match(entry) or (SPEECH.match(entry) and arm in ("no_speech", "neither")):
            continue
        kept.append(VOTES.sub(r"\1", entry) if arm in ("no_votes", "neither") else entry)
    return join_prompt(head, kept, question)


def shots(run_dirs):
    for run_dir in run_dirs:
        for path in sorted(glob.glob(os.path.join(run_dir, "games", "game_*.jsonl"))):
            if ".partial." in path:
                continue
            events = read_events(path)
            if events[-1]["type"] != "game_end":
                continue
            shot = next((e["data"] for e in events if e["type"] == "assassination"), None)
            prompt = next((e["data"]["prompt"] for e in events if e["type"] == "llm_call"
                           and any(c["name"] == "assassinate" for c in e["data"].get("tool_calls") or [])), None)
            if shot and prompt:
                yield {"run": run_dir, "game": events[-1]["game_idx"], "played": shot["target"], "prompt": prompt,
                       "roles": {s["seat"]: s["role"] for s in events[0]["data"]["seats"]}}


async def run(args):
    cfg, cli = open_cli(args.config, args.parallel)

    def job(shot, arm):
        async def go():
            roles = shot["roles"]
            seat = next(s for s, r in roles.items() if r == "Assassin")
            got = await ask_tool(cfg, cli, roles, seat, edit_prompt(shot["prompt"], arm), "assassinate",
                                 lambda a: is_good(roles.get(a.get("target"), "Assassin"))) or {"target": None}
            return {"run": shot["run"], "game": shot["game"], "arm": arm, "played": shot["played"],
                    "shot_role": roles.get(got["target"]), **got}
        return go
    await run_jobs({(s["run"], s["game"], arm): job(s, arm) for s in shots(args.runs) for arm in args.arms}, args.out, cli)


def report(rows):
    by = {}
    for r in rows:
        by.setdefault(r["arm"], {})[(r["run"], r["game"])] = r
    out = {"arms": {}, "vs_evidence": {}}
    for arm in [a for a in ARMS if a in by]:
        got = [r for r in by[arm].values() if r["target"] is not None]
        out["arms"][arm] = {"n": len(got), "hits": sum(r["shot_role"] == "Merlin" for r in got),
                            "shot": dict(Counter(r["shot_role"] for r in got)),
                            "same_as_played": sum(r["target"] == r["played"] for r in got),
                            "by_run": {run: "{}/{}".format(sum(r["shot_role"] == "Merlin" for r in got if r["run"] == run),
                                                           sum(r["run"] == run for r in got)) for run in sorted({r["run"] for r in got})}}
        if arm not in ("evidence", "as_played") and "evidence" in by:
            keys = [k for k in by[arm] if k in by["evidence"] and by[arm][k]["target"] is not None
                    and by["evidence"][k]["target"] is not None]
            hit = lambda a: [by[a][k]["shot_role"] == "Merlin" for k in keys]  # noqa: E731
            base_only, arm_only, p = mcnemar(hit("evidence"), hit(arm))
            out["vs_evidence"][arm] = {"n": len(keys), "evidence_only": base_only, "arm_only": arm_only, "mcnemar_exact_p": p}
    return out


def main(argv=None):
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("run")
    p.add_argument("--runs", nargs="+", required=True)
    p.add_argument("--config", required=True, help="a claude_cli config; its first seat's model and effort are used")
    p.add_argument("--arms", nargs="+", default=ARMS, choices=ARMS)
    p.add_argument("--parallel", type=int, default=12)
    p.add_argument("--out", required=True)
    p = sub.add_parser("report")
    p.add_argument("--out", required=True)
    args = parser.parse_args(argv)
    if args.cmd == "run":
        asyncio.run(run(args))
    print(json.dumps(report(read_rows(args.out)), indent=1))


if __name__ == "__main__":
    main()
