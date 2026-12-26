r"""Re-ask one logged decision under changed evidence: shared by the assassin, talk and decoy probes.

A decision is one model call on a prompt the game log keeps, so it can be repeated on an edited prompt for
one call instead of a new game. Answers are appended to a JSONL file; re-running the same command resumes.
"""
import asyncio
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from arena.backends import ClaudeCLIBackend, FatalBackendError, TransientBackendError, UsageLimitReached  # noqa: E402
from arena.config import load_config  # noqa: E402
from avalon.arena_adapter import ARENA_ROLES  # noqa: E402
from avalon.arena_play import ClaudeCLITransport  # noqa: E402
from avalon.engine import ROLE_SIDES  # noqa: E402
from avalon.tools import get_tool  # noqa: E402

LOG_HEADER = "Everything you have observed:\n"
ENTRY = re.compile(r"^#\d+ \[")
SPEECH = re.compile(r'^#(\d+) \[Q(\d+)\.\d+\] P(\d+): "')


def is_good(role):
    return ROLE_SIDES[ARENA_ROLES[role]]


def split_prompt(prompt):
    r"""(before the log, log entries, the question). Private notes and the player's own record are left out:
    they already carry conclusions drawn from the evidence a probe removes. An entry may span lines."""
    head, found, rest = prompt.partition(LOG_HEADER)
    log, _, tail = rest.partition("\n\nYour private notes:")
    if not tail:
        log, _, tail = rest.partition("\n\nYour record:")
    if not (found and tail):
        raise ValueError("unexpected prompt layout")
    entries = []
    for line in log.split("\n"):
        if ENTRY.match(line) or not entries:
            entries.append(line)
        else:
            entries[-1] += "\n" + line
    return head, entries, tail.rpartition("\n\n")[2]


def join_prompt(head, entries, question):
    return f"{head}{LOG_HEADER}" + "\n".join(entries) + f"\n\n{question}"


def open_cli(config, parallel, model=None):
    cfg = load_config(config)
    cfg.seats[0].model = model or cfg.seats[0].model
    cfg.cli_max_parallel = parallel
    return cfg, ClaudeCLIBackend(cfg.seats[0].model, cfg, effort=cfg.seats[0].effort)


class AskTransport(ClaudeCLITransport):
    r"""Opus sometimes writes {"name": ...} instead of {"tool": ...}; for one re-asked decision both are read."""
    tool_keys = ("tool", "name")


async def ask_tool(cfg, cli, roles, seat, prompt, tool, valid):
    r"""Puts `prompt` to this seat exactly as a game would, and returns the tool's arguments (None if unusable)."""
    spec = tool if isinstance(tool, dict) else get_tool(tool)  # a dict is a tool the games do not have
    role = ARENA_ROLES[roles[seat]]
    agent = AskTransport(player_id=seat, role=role, condition="chat_only", model=cfg.seats[0].model,
                               api_key="claude-cli", cli=cli)
    sees_evil = roles[seat] == "Merlin" or not is_good(roles[seat])
    agent.set_private_info({"role": role, "side": is_good(roles[seat]), "percival_game": "Percival" in roles.values(),
                            "seen_evil": [s for s, r in roles.items() if s != seat and not is_good(r)] if sees_evil else []})
    payload = {"messages": [{"role": "system", "content": agent._build_system_prompt()}, {"role": "user", "content": prompt}],
               "tools": [spec], "tool_choice": {"type": "function", "function": {"name": spec["function"]["name"]}}}
    for attempt in range(4):
        try:
            data = await agent._post(payload)
        except TransientBackendError:
            await asyncio.sleep(2 ** attempt)
            continue
        for call in data["choices"][0]["message"]["tool_calls"]:
            args = json.loads(call["function"]["arguments"])
            if valid(args):
                return {**args, "model": data["model"], **data["usage"]}
    return None


def read_rows(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


async def run_jobs(jobs, out, cli):
    r"""`jobs`: {key: coroutine function returning a row}. Rows are saved with their key as they finish."""
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    done = {tuple(r["key"]) for r in read_rows(out)} if os.path.exists(out) else set()
    todo = {k: fn for k, fn in jobs.items() if k not in done}
    print(f"{len(done)} done, {len(todo)} to ask", file=sys.stderr, flush=True)
    with open(out, "a", encoding="utf-8") as f:
        async def one(key, fn):
            row = await fn()
            f.write(json.dumps({"key": list(key), **row}) + "\n")
            f.flush()
        tasks = [asyncio.ensure_future(one(k, fn)) for k, fn in todo.items()]
        try:
            await asyncio.gather(*tasks)
        except (UsageLimitReached, FatalBackendError) as e:
            for t in tasks:
                t.cancel()
            await asyncio.gather(*tasks, return_exceptions=True)
            sys.exit(f"stopped: {e}")
        finally:
            cli.close()
