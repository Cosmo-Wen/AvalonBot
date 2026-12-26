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

    python experiments/assassin_probe.py run --runs runs/haiku-percival/p0 runs/haiku-percival/p1 \
        --config configs/arena/haiku_percival_p1.yaml --out runs/assassin-probe/percival.jsonl
    python experiments/assassin_probe.py report --out runs/assassin-probe/percival.jsonl
"""
import argparse
import asyncio
import glob
import json
import os
import re
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from arena.backends import ClaudeCLIBackend, FatalBackendError, TransientBackendError, UsageLimitReached  # noqa: E402
from arena.config import load_config  # noqa: E402
from arena.events import read_events  # noqa: E402
from avalon.arena_adapter import ARENA_ROLES  # noqa: E402
from avalon.arena_play import ClaudeCLITransport  # noqa: E402
from avalon.engine import ROLE_SIDES  # noqa: E402
from avalon.tools import get_tool  # noqa: E402
from experiments.compare_conditions import mcnemar  # noqa: E402

ARMS = ("as_played", "evidence", "no_votes", "no_speech", "neither")
ENTRY = re.compile(r"^#\d+ \[")
SPEECH = re.compile(r'^#\d+ \[Q\d+\.\d+\] P\d+: "')
EVIL_CHAT = re.compile(r"^#\d+ \[evil only\]")
VOTES = re.compile(r"^(#\d+ \[Q\d+\.\d+\] Team (?:APPROVED|REJECTED)) \(P0:[YN].*\)$")


def edit_prompt(prompt, arm):
    r"""The Assassin's prompt with this arm's evidence removed. A log entry may span several lines."""
    if arm == "as_played":
        return prompt
    head, _, rest = prompt.partition("Everything you have observed:\n")
    log, _, tail = rest.partition("\n\nYour record:")
    question = tail.rpartition("\n\n")[2]
    if not (rest and tail and question.startswith("Good succeeded 3 quests!")):
        raise ValueError("unexpected Assassin prompt layout")
    entries = []
    for line in log.split("\n"):
        if ENTRY.match(line) or not entries:
            entries.append(line)
        else:
            entries[-1] += "\n" + line
    kept = []
    for entry in entries:
        if EVIL_CHAT.match(entry) or (SPEECH.match(entry) and arm in ("no_speech", "neither")):
            continue
        if arm in ("no_votes", "neither"):
            entry = VOTES.sub(r"\1", entry)
        kept.append(entry)
    return f"{head}Everything you have observed:\n" + "\n".join(kept) + f"\n\n{question}"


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


def assassin(cfg, cli, roles):
    seat = next(s for s, r in roles.items() if r == "Assassin")
    evil = [s for s, r in roles.items() if not ROLE_SIDES[ARENA_ROLES[r]] and s != seat]
    agent = ClaudeCLITransport(player_id=seat, role=ARENA_ROLES["Assassin"], condition="chat_only",
                               model=cfg.seats[0].model, api_key="claude-cli", cli=cli)
    agent.set_private_info({"role": ARENA_ROLES["Assassin"], "side": False, "seen_evil": evil,
                            "percival_game": "Percival" in roles.values()})
    return agent


async def ask(cfg, cli, shot, arm):
    agent = assassin(cfg, cli, shot["roles"])
    good = [s for s, r in shot["roles"].items() if ROLE_SIDES[ARENA_ROLES[r]]]
    payload = {"messages": [{"role": "system", "content": agent._build_system_prompt()},
                            {"role": "user", "content": edit_prompt(shot["prompt"], arm)}],
               "tools": [get_tool("assassinate")],
               "tool_choice": {"type": "function", "function": {"name": "assassinate"}}}
    for attempt in range(4):
        try:
            data = await agent._post(payload)
        except TransientBackendError:
            await asyncio.sleep(2 ** attempt)
            continue
        for call in data["choices"][0]["message"]["tool_calls"]:
            args = json.loads(call["function"]["arguments"])
            if args.get("target") in good:
                return {"target": args["target"], "reason": args.get("reason", ""), "model": data["model"], **data["usage"]}
    return {"target": None}


async def run(args):
    cfg = load_config(args.config)
    cfg.cli_max_parallel = args.parallel
    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    done = {(r["run"], r["game"], r["arm"]) for r in read_rows(args.out)} if os.path.exists(args.out) else set()
    todo = [(s, arm) for s in shots(args.runs) for arm in args.arms if (s["run"], s["game"], arm) not in done]
    print(f"{len(done)} done, {len(todo)} to ask", flush=True)
    cli = ClaudeCLIBackend(cfg.seats[0].model, cfg, effort=cfg.seats[0].effort)
    with open(args.out, "a", encoding="utf-8") as f:
        async def one(shot, arm):
            answer = await ask(cfg, cli, shot, arm)
            target = answer["target"]
            f.write(json.dumps({"run": shot["run"], "game": shot["game"], "arm": arm, "played": shot["played"],
                                "shot_role": shot["roles"].get(target), **answer}) + "\n")
            f.flush()
        tasks = [asyncio.ensure_future(one(s, arm)) for s, arm in todo]
        try:
            await asyncio.gather(*tasks)
        except (UsageLimitReached, FatalBackendError) as e:  # re-run the same command to resume
            for t in tasks:
                t.cancel()
            await asyncio.gather(*tasks, return_exceptions=True)
            sys.exit(f"stopped: {e}")
        finally:
            cli.close()


def read_rows(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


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
