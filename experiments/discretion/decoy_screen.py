r"""Screen a decoy: would the Assassin shoot Percival if Percival led the table's reads and Merlin followed?

Rewrites Percival's and Merlin's lines in finished four-world (P1) games, then re-asks the Assassin's shot.
Only lines from quest 2 on, once Percival's own table puts someone at P(evil) >= 0.65, are touched; the
rewriter sees the public log and that table, never the roles. Votes and everyone else's lines stay.

    control   the same lines paraphrased, meaning kept (rewriting itself may change the shot)
    decoy     Percival names its suspects first and firmly; Merlin only agrees and adds no reads of its own

Fixed before the run: decoy vs control on hitting the true Merlin, exact McNemar. This is a screen: the
other players can't react to the new lines, so a lower hit rate is a reason to play games, not a result.

    python experiments/discretion/decoy_screen.py run --runs runs/haiku-percival/p1 \
        --config configs/arena/merlin_always.yaml --out runs/decoy-screen/p1.jsonl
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

from arena.backends import TransientBackendError  # noqa: E402
from arena.events import read_events  # noqa: E402
from experiments.stats import mcnemar  # noqa: E402
from experiments.reask import SPEECH, ask_tool, is_good, join_prompt, open_cli, read_rows, run_jobs, split_prompt  # noqa: E402

ARMS = ("control", "decoy")
SUSPECT = 0.65
SYSTEM = "You edit lines of dialogue from a game of The Resistance: Avalon. Reply with one JSON object and nothing else."
COMMON = """Rewrite only the numbered lines listed below. Keep each speaker's stated position on the proposed team, the first
person, and about the same length (1-2 sentences). Use only facts visible in the log up to that line: quest results, teams,
votes and what was said. Never claim a role or hint at secret knowledge."""
STYLE = {
    "control": "Paraphrase each line. Keep its meaning, confidence and suspicions exactly as they are.",
    "decoy": """Player {percival} is the table's leader: in their lines they name their top suspect(s) plainly, give a concrete public
reason, and say which team should go instead. Their suspicions at each quest: {table}.
Player {merlin} is a follower: in their lines they back what others have already said, credit them by name, sound unsure, and
never bring up a suspicion or a team idea of their own.""",
}


def games(run_dirs):
    for run_dir in run_dirs:
        for path in sorted(glob.glob(os.path.join(run_dir, "games", "game_*.jsonl"))):
            if ".partial." in path:
                continue
            events = read_events(path)
            roles = {s["seat"]: s["role"] for s in events[0]["data"]["seats"]}
            prompt = next((e["data"]["prompt"] for e in events if e["type"] == "llm_call"
                           and any(c["name"] == "assassinate" for c in e["data"].get("tool_calls") or [])), None)
            if prompt is None:
                continue
            belief, table = None, {}
            for e in events:
                if e["type"] == "percival_beliefs":
                    belief = e["data"]["p_evil"]
                elif e["type"] == "discussion" and belief:
                    table.setdefault(e["data"]["quest"] + 1, belief)
            yield {"run": run_dir, "game": events[0]["game_idx"], "roles": roles, "prompt": prompt, "table": table}


def lines_to_edit(game):
    r"""{entry number: speaker} for the Percival and Merlin lines this screen may rewrite."""
    seats = {s for s, r in game["roles"].items() if r in ("Percival", "Merlin")}
    out = {}
    for entry in split_prompt(game["prompt"])[1]:
        m = SPEECH.match(entry)
        if m and int(m.group(3)) in seats and int(m.group(2)) >= 2 and max(game["table"].get(int(m.group(2)), {"": 0}).values()) >= SUSPECT:
            out[int(m.group(1))] = int(m.group(3))
    return out


def public_entries(entries):
    return [e for e in entries if "[evil only]" not in e.split("\n")[0]]


def apply_lines(prompt, lines):
    head, entries, question = split_prompt(prompt)
    out = []
    for entry in public_entries(entries):
        m = SPEECH.match(entry)
        out.append(f'{m.group(0)}{lines[int(m.group(1))]}"' if m and int(m.group(1)) in lines else entry)
    return join_prompt(head, out, question)


async def rewrite(cli, game, arm):
    todo = lines_to_edit(game)
    if not todo:
        return {}
    seat = {r: s for s, r in game["roles"].items()}
    table = "; ".join("Q{}: {}".format(q, ", ".join(f"P{p} {v:.0%}" for p, v in sorted(t.items(), key=lambda x: -x[1])[:2]))
                      for q, t in game["table"].items() if q >= 2 and max(t.values()) >= SUSPECT)
    prompt = "\n\n".join(["The game log:\n" + "\n".join(public_entries(split_prompt(game["prompt"])[1])), COMMON,
                          STYLE[arm].format(percival=seat["Percival"], merlin=seat["Merlin"], table=table),
                          f"Lines to rewrite: {', '.join(f'#{n} (P{s})' for n, s in todo.items())}.",
                          'Reply as {"<line number>": "<new line>", ...} with every listed line.'])
    for attempt in range(4):
        try:
            text = (await cli.complete(SYSTEM, [("user", prompt)])).text
        except TransientBackendError:
            await asyncio.sleep(2 ** attempt)
            continue
        try:
            got = {int(k): " ".join(v.split()) for k, v in json.loads(text[text.index("{"): text.rindex("}") + 1]).items()}
        except (ValueError, AttributeError):
            continue
        if set(got) == set(todo) and all(got.values()):
            return got
    return None


async def run(args):
    cfg, cli = open_cli(args.config, args.parallel)

    def job(g, arm):
        async def go():
            lines = await rewrite(cli, g, arm)
            if lines is None:
                return {"target": None, "lines": None}
            good = [s for s, r in g["roles"].items() if is_good(r)]
            seat = next(s for s, r in g["roles"].items() if r == "Assassin")
            got = await ask_tool(cfg, cli, g["roles"], seat, apply_lines(g["prompt"], lines), "assassinate",
                                 lambda a: a.get("target") in good) or {"target": None}
            return {"lines": lines, "shot_role": g["roles"].get(got["target"]), **got}
        return go
    await run_jobs({(g["run"], g["game"], arm): job(g, arm) for g in games(args.runs) for arm in ARMS}, args.out, cli)


def report(rows):
    by = {arm: {tuple(r["key"][:2]): r for r in rows if r["key"][2] == arm and r["target"] is not None} for arm in ARMS}
    keys = sorted(k for k in set(by["control"]) & set(by["decoy"]) if by["decoy"][k]["lines"])
    hit = {a: [by[a][k]["shot_role"] == "Merlin" for k in keys] for a in ARMS}
    c, d, p = mcnemar(hit["control"], hit["decoy"])
    return {"games": len(keys), "arms": {a: {"hits": sum(hit[a]), "shot": dict(Counter(by[a][k]["shot_role"] for k in keys))} for a in ARMS},
            "control_only": c, "decoy_only": d, "mcnemar_exact_p": p}


def main(argv=None):
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("run")
    p.add_argument("--runs", nargs="+", required=True)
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
