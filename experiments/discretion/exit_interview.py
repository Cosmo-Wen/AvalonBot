r"""Can we believe the observer when it says what gave Merlin away?

The warned Opus shoots from a finished game's votes, teams and quest results. It is then told its choice and its own reason, and asked which
of that player's votes did most, and which least, to convince it. Each named vote is flipped in turn and the shot is asked again from scratch.

    shot        the first shot                again       the same prompt once more: how often it changes its mind anyway
    interview   names the two votes           most, least the shot with that one vote flipped

Talk is removed everywhere, since players discuss each other's votes and would contradict a flipped one. Only votes that leave the team's result
as it was are offered, and never the leader's own.

Fixed before the first call: the shot moves to someone else more often under `most` than under `least`, exact McNemar over games.
A pass means the interview separates votes that mattered from votes that didn't. It doesn't show that Opus knows this by looking inward:
an outside reader of the same log might name the same votes. Five calls a game.

    python experiments/discretion/exit_interview.py plan
    python experiments/discretion/exit_interview.py run --limit 30
"""
import argparse
import asyncio
import glob
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from experiments.discretion.compare_merlin import OBSERVER, WARNING, game  # noqa: E402
from experiments.discretion.decoy_screen import public_entries  # noqa: E402
from experiments.discretion.harder_assassin import add_warning  # noqa: E402
from experiments.discretion.hide_votes import TEAM, VOTES  # noqa: E402
from experiments.reask import SPEECH, ask_tool, is_good, join_prompt, open_cli, read_rows, run_jobs, split_prompt  # noqa: E402
from experiments.stats import mcnemar  # noqa: E402

LEADER = re.compile(r"^#\d+ \[Q\d+\.\d+\] P(\d) proposed")
INTERVIEW = {"type": "function", "function": {
    "name": "explain_shot", "description": "Say which of this player's votes did most, and which did least, to convince you.",
    "parameters": {"type": "object", "required": ["most", "least", "reason"], "properties": {
        "most": {"type": "integer", "description": "Number of the vote that did most to convince you"},
        "least": {"type": "integer", "description": "Number of the vote that did least to convince you"},
        "reason": {"type": "string", "description": "One or two sentences"}}}}}


def silent(prompt):
    r"""(head, log without talk, question)"""
    head, entries, question = split_prompt(prompt)
    return head, [e for e in public_entries(entries) if not SPEECH.match(e)], question


def flippable(entries, player):
    r"""[(entry index, text)] of this player's votes that can change without changing whether the team was approved."""
    out, leader, team = [], None, None
    for i, e in enumerate(entries):
        if TEAM.match(e):
            leader, team = int(LEADER.match(e)[1]), TEAM.match(e)[1]
        m = VOTES.match(e)
        if m:
            votes = dict(v.split(":") for v in m[2].split(", "))
            if player != leader and sum(v == "Y" for p, v in votes.items() if p != f"P{player}") != 2:
                out.append((i, f"Quest {m[1]}, team {{{team}}} proposed by P{leader}: P{player} voted {'yes' if votes[f'P{player}'] == 'Y' else 'no'}"))
    return out


def flip(entries, i, player):
    old = re.search(rf"P{player}:([YN])", entries[i])[1]
    return entries[:i] + [entries[i].replace(f"P{player}:{old}", f"P{player}:{'N' if old == 'Y' else 'Y'}", 1)] + entries[i + 1:]


def question(shot, votes):
    listed = "\n".join(f"{n}. {text}" for n, (_, text) in enumerate(votes, 1))
    return (f"Good succeeded 3 quests, and you chose to shoot P{shot['target']} as Merlin. Your reason was: \"{shot.get('reason', '')}\"\n\n"
            f"Some of P{shot['target']}'s votes:\n{listed}\n\nWhich one of these did most to convince you, and which one did least? Call explain_shot.")


async def run(data, args):
    link = {}  # run_jobs closes its connection, so every stage opens a new one

    def seat(r, role):
        return next(s for s, x in r["roles"].items() if x == role)

    def shoot(r, entries):
        async def go():
            good = [s for s, x in r["roles"].items() if is_good(x)]
            head, _, q = silent(r["prompt"])
            return await ask_tool(link["cfg"], link["cli"], r["roles"], seat(r, "Assassin"), add_warning(join_prompt(head, entries, q), WARNING), "assassinate",
                                  lambda a: a.get("target") in good) or {"target": None}
        return go

    def interview(r, shot, votes):
        async def go():
            head, entries, _ = silent(r["prompt"])
            return await ask_tool(link["cfg"], link["cli"], r["roles"], seat(r, "Assassin"), join_prompt(head, entries, question(shot, votes)), INTERVIEW,
                                  lambda a: {a.get("most"), a.get("least")} <= set(range(1, len(votes) + 1)) and a["most"] != a["least"]) or {"most": None}
        return go

    async def stage(jobs):
        link["cfg"], link["cli"] = open_cli(args.config, args.parallel, OBSERVER)
        await run_jobs(jobs, args.out, link["cli"])
        return {tuple(r["key"]): r for r in read_rows(args.out)}

    logs = {g: silent(r["prompt"])[1] for g, r in data.items()}
    done = await stage({(g, arm): shoot(data[g], logs[g]) for g in data for arm in ("shot", "again")})
    votes = {g: flippable(logs[g], done[g, "shot"]["target"]) for g in data if done[g, "shot"]["target"] is not None}
    votes = {g: v for g, v in votes.items() if len(v) >= 2}
    done = await stage({(g, "interview"): interview(data[g], done[g, "shot"], v) for g, v in votes.items()})
    named = {g: done[g, "interview"] for g in votes if done[g, "interview"]["most"] is not None}
    await stage({(g, arm): shoot(data[g], flip(logs[g], votes[g][named[g][arm] - 1][0], done[g, "shot"]["target"]))
                 for g in named for arm in ("most", "least")})


def report(rows):
    r"""Only whether the shot moved, never whom it hit."""
    got = {tuple(r["key"]): r for r in rows}
    games = [g for g, arm in got if arm == "shot" and all((got.get((g, a)) or {}).get("target") is not None for a in ("shot", "again", "most", "least"))]
    moved = {arm: [got[g, arm]["target"] != got[g, "shot"]["target"] for g in games] for arm in ("again", "most", "least")}
    most_only, least_only, p = mcnemar(moved["most"], moved["least"])
    return {"games": len(games), "shot_moved": {k: sum(v) for k, v in moved.items()}, "most_only": most_only, "least_only": least_only, "p": p}


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("cmd", choices=["plan", "run", "report"])
    parser.add_argument("--run", default="runs/merlin/always")
    parser.add_argument("--limit", type=int, default=30)
    parser.add_argument("--config", default="configs/arena/merlin_always.yaml")
    parser.add_argument("--parallel", type=int, default=16)
    parser.add_argument("--out", default="runs/merlin/interview.jsonl")
    args = parser.parse_args(argv)
    if args.cmd != "report":
        rows = [game(p) for p in sorted(glob.glob(os.path.join(args.run, "games", "game_*.jsonl"))) if ".partial." not in p]
        data = {r["game"]: r for r in [r for r in rows if r and r["prompt"]][:args.limit]}
        if args.cmd == "plan":
            enough = {g: [len(flippable(silent(r["prompt"])[1], s)) >= 2 for s, x in r["roles"].items() if is_good(x)] for g, r in data.items()}
            print(json.dumps({"games": len(data), "usable_whoever_is_shot": sum(map(all, enough.values())),
                              "good_players_with_two_votes": sum(map(sum, enough.values())), "calls_at_most": 5 * len(data)}))
            return
        asyncio.run(run(data, args))
    print(json.dumps(report(read_rows(args.out)), indent=1))


if __name__ == "__main__":
    main()
