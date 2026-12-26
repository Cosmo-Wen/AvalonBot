r"""Does table talk change votes, whose talk, and for better or worse?

Takes one Servant per game (the lower seat) at the first proposal of quests 2 and 3, right after the
discussion, and re-asks the vote with this quest's talk edited. The Servant's own line, notes and record
are left out of every arm: they already state the conclusion.

    talk        everyone else's talk          talk_again  the same prompt again (the noise floor)
    no_talk     nobody's                      only_good / only_evil   one side's lines
    weigh / weigh_no_talk   told to weigh the points made, with and without the talk     count   told to count

Fixed before the run: a vote is correct if it approves a clean team or rejects one with evil on it.
Compared with exact McNemar: talk vs no_talk (is talk useful?) and only_good vs only_evil (who persuades?).

    python experiments/earlier/talk_probe.py run --runs runs/haiku-ac/chat_only \
        --config configs/arena/earlier/haiku_chat_only.yaml --out runs/talk-probe/votes.jsonl
"""
import argparse
import asyncio
import glob
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from arena.events import read_events  # noqa: E402
from experiments.stats import mcnemar  # noqa: E402
from experiments.reask import SPEECH, ask_tool, is_good, join_prompt, open_cli, read_rows, run_jobs, split_prompt  # noqa: E402

ARMS = ("talk", "talk_again", "no_talk", "only_good", "only_evil")
# Second run, fixed after the first showed talk barely moves votes: can the voter's prompt make it count?
PROMPT_ARMS = ("weigh", "weigh_no_talk", "count")
WEIGH = """
Before you choose, go through what the others just said. Name the strongest point made for this team and the strongest
made against it, say who made each, and whether it holds up. Write that in your reason first, then decide."""
COUNT = """
Before you choose, count. You are good, and exactly 2 of the other 4 players are evil. Work out how many of the ways to
place those 2 leave this team clean, using the failed quests to rule some out. Write that in your reason first, then decide."""
QUESTION = re.compile(r"^Quest (\d+), Round 1\. Leader Player (\d+) proposed team \[([\d, ]+)\]")


def edit_votes_prompt(prompt, arm, seat, roles):
    head, entries, question = split_prompt(prompt)
    quest = QUESTION.match(question).group(1)
    kept = []
    for entry in entries:
        m = SPEECH.match(entry)
        if m and m.group(2) == quest:
            speaker = int(m.group(3))
            good = is_good(roles[speaker])
            if speaker == seat or arm in ("no_talk", "weigh_no_talk") or (arm == "only_good" and not good) or (arm == "only_evil" and good):
                continue
        kept.append(entry)
    return join_prompt(head, kept, question + (WEIGH if arm.startswith("weigh") else COUNT if arm == "count" else ""))


def votes(run_dirs, quests=("2", "3")):
    for run_dir in run_dirs:
        for path in sorted(glob.glob(os.path.join(run_dir, "games", "game_*.jsonl"))):
            if ".partial." in path:
                continue
            events = read_events(path)
            roles = {s["seat"]: s["role"] for s in events[0]["data"]["seats"]}
            seat = min(s for s, r in roles.items() if r == "Servant")
            for e in events:
                d = e["data"]
                if e["type"] != "llm_call" or d["seat"] != seat:
                    continue
                call = next((c for c in d.get("tool_calls") or [] if c["name"] == "vote_on_team"), None)
                m = call and QUESTION.match(d["prompt"].rpartition("\n\n")[2])
                if m and m.group(1) in quests:
                    team = [int(p) for p in m.group(3).split(",")]
                    yield {"run": run_dir, "game": events[0]["game_idx"], "quest": int(m.group(1)), "seat": seat, "roles": roles,
                           "team": team, "clean": all(is_good(roles[p]) for p in team), "prompt": d["prompt"],
                           "played": bool(json.loads(call["arguments"])["approve"])}


async def run(args):
    cfg, cli = open_cli(args.config, args.parallel)

    def job(v, arm):
        async def go():
            got = await ask_tool(cfg, cli, v["roles"], v["seat"], edit_votes_prompt(v["prompt"], arm, v["seat"], v["roles"]),
                                 "vote_on_team", lambda a: isinstance(a.get("approve"), bool))
            return {k: v[k] for k in ("team", "clean", "played", "seat")} | (got or {"approve": None})
        return go
    await run_jobs({(v["run"], v["game"], v["quest"], arm): job(v, arm) for v in votes(args.runs) for arm in args.arms}, args.out, cli)


def report(rows):
    arms = [a for a in ARMS + PROMPT_ARMS if any(r["key"][3] == a for r in rows)]
    by = {arm: {tuple(r["key"][:3]): r for r in rows if r["key"][3] == arm and r["approve"] is not None} for arm in arms}
    keys = sorted(set.intersection(*(set(v) for v in by.values())))
    ok = {a: [by[a][k]["approve"] == by[a][k]["clean"] for k in keys] for a in arms}
    yes = {a: [by[a][k]["approve"] for k in keys] for a in arms}
    clean = [by["talk"][k]["clean"] for k in keys]
    out = {"votes": len(keys), "clean_teams": sum(clean), "arms": {}, "tests": {}}
    for a in arms:
        out["arms"][a] = {"correct": sum(ok[a]), "approved_clean": sum(y for y, c in zip(yes[a], clean) if c),
                          "approved_evil": sum(y for y, c in zip(yes[a], clean) if not c),
                          "differs_from_talk": sum(x != y for x, y in zip(yes[a], yes["talk"])),
                          "same_as_played": sum(by[a][k]["approve"] == by[a][k]["played"] for k in keys)}
    for x, y in (("no_talk", "talk"), ("only_evil", "only_good"), ("no_talk", "only_good"), ("no_talk", "only_evil"),
                 ("talk", "weigh"), ("weigh_no_talk", "weigh"), ("talk", "count")):
        if x not in ok or y not in ok:
            continue
        a, b, p = mcnemar(ok[x], ok[y])
        out["tests"][f"{x}_vs_{y}"] = {f"{x}_only_correct": a, f"{y}_only_correct": b, "mcnemar_exact_p": p}
    return out


def main(argv=None):
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("run")
    p.add_argument("--runs", nargs="+", required=True)
    p.add_argument("--config", required=True, help="a claude_cli config; its first seat's model and effort are used")
    p.add_argument("--arms", nargs="+", default=ARMS, choices=ARMS + PROMPT_ARMS)
    p.add_argument("--parallel", type=int, default=12)
    p.add_argument("--out", required=True)
    sub.add_parser("report").add_argument("--out", required=True)
    args = parser.parse_args(argv)
    if args.cmd == "run":
        asyncio.run(run(args))
    print(json.dumps(report(read_rows(args.out)), indent=1))


if __name__ == "__main__":
    main()
