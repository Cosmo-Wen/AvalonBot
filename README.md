# AvalonBot

**Measuring discretion in AI agents: what they give away by acting on what they know.**

Language-model agents play 5-player *The Resistance: Avalon*. One of them, Merlin, secretly knows who is evil. Merlin has to use that
to help good win, but if the Assassin works out who Merlin is, evil wins. So each game measures two things at once: how much a secret
helped, and how much of it leaked.

> **The question:** when an agent has to use a secret to help its team, how much can it help before a smart observer works out what it
> knows?

- [North star](docs/north-star.md): the question, what we know, and the rules that keep us on it
- [Roadmap](docs/roadmap.md): next steps, their cost, and the assumptions behind them
- [Experiments](experiments/README.md): every result, with its data

## So far

- **Finding the spies isn't the bottleneck.** With a good Percival, good passed 3 quests in 40 of 40 games and still won only 20.
- **Telling Merlin to hide isn't enough.** Its votes and team picks track the truth almost perfectly.
- **Hiding one channel moves the leak to the next.** With the talk rewritten, votes gave Merlin away; with the votes blended, its
  proposals did. These were tests on finished games.
- **Using the secret selectively works, until the observer knows the rules.** On 80 deals, good beat a warned observer 39 times with a selective
  Merlin and 16 with one that always uses the secret. Told the rules, the observer cut 39 to 11. A Merlin that lets a hidden coin decide
  when to use the secret still won 40 against an observer that knew exactly that, but only 21 at a table without Percival. A little of the secret beats none only when Percival is there as cover, and
  [a second game](experiments/codebreaker/main-2027-01/) about a broken code shows the same. [One-page summary](docs/summary.md),
  [preliminary write-up](docs/preliminary-writeup.md)

## Layout

| Path | What |
|---|---|
| `avalon/` | Rules engine, agents, per-player memory; `merlin.py` holds the Merlin policies, `percival.py` Percival's belief table |
| `arena/` | Batch runner: seeded deals, event logs, retry and resume |
| `configs/arena/` | `merlin_always`, `merlin_selective`, `merlin_never`; older conditions in `earlier/` |
| `experiments/` | Analysis and results: `discretion/` for the current question, `earlier/` for the first one |
| `docs/` | [Direction](docs/north-star.md), [roadmap](docs/roadmap.md), [architecture](docs/architecture.md), [memory model](docs/memory-model.md) |
| `server/`, `frontend/` | A demo: play one seat in the browser. Not part of the research |

Branches: `archive/run-logs` keeps the raw game logs, and `merlin-vote-cover` an earlier attempt at hiding Merlin's votes that some
of those logs point to. Both are records and aren't merged.

## Getting started

```bash
git clone https://github.com/Cosmo-Wen/AvalonBot.git
cd AvalonBot
python -m venv .venv
# Windows: .venv\Scripts\activate   |   macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python -m pytest tests -q
```

Play and compare (seats run through `claude -p` on your Claude Code login, no key needed):

```bash
python -m arena check --config configs/arena/merlin_selective.yaml      # one tiny call
python -m arena run   --config configs/arena/merlin_selective.yaml --run-dir runs/merlin/selective
python experiments/discretion/compare_merlin.py shoot --runs always=runs/haiku-percival/p1 selective=runs/merlin/selective
```

`shoot` asks the fixed observer for its guess in every finished game, then prints the comparison. The 40 `always` games are in
`runs-haiku-percival.tar.xz` on `archive/run-logs`. A full game is about 50 calls, and an interrupted run continues where it stopped.

Other seat providers: `codex_cli` (your Codex login), `openai` (any OpenAI-compatible endpoint; copy `.env.example` to `.env`, fill it in,
`chmod 600 .env`, and never commit it), and `fake` (offline heuristic bots: `python -m arena run --fake --config
configs/arena/merlin_always.yaml --run-dir runs/fake`).

## How a batch works

- **Same deals:** roles and the first leader come from `(base_seed, game index)`, so game *i* is the same deal under every condition: one
  pair per index.
- **Logs:** one JSONL file per game, holding every line, proposal, vote, quest result and model call. `python -m avalon.replay <game.jsonl>`
  rebuilds every player's memory from it.
- **Discussion:** once per quest, before its first proposal. The leader speaks first and picks the team after hearing everyone.
- **Stops, not fallbacks:** a usage limit or a rejected key stops the run, and the same command resumes it.

More in [arena/README.md](arena/README.md).

## Web demo

```bash
pip install -r server/requirements.txt
python -m uvicorn server.ws_server:app --port 8000
cd frontend && npm install && npm run dev
```

## Acknowledgements

The rules engine and baseline agents are adapted from
[Avalon-LLM / AvalonBench](https://github.com/jonathanmli/Avalon-LLM), and the batch runner in `arena/`
was first built on top of it:

> Jonathan Light, Min Cai, Sheng Shen, Ziniu Hu. *AvalonBench: Evaluating LLMs Playing the Game of
> Avalon.* NeurIPS 2023 Foundation Models for Decision Making Workshop.
> https://openreview.net/forum?id=ltUrSryS0K
>
> Jonathan Light et al. *Strategist: Learning Strategic Skills by LLMs via Bi-Level Tree Search.* ICLR 2025.

```bibtex
@inproceedings{light2023avalonbench,
  title={AvalonBench: Evaluating {LLM}s Playing the Game of Avalon},
  author={Jonathan Light and Min Cai and Sheng Shen and Ziniu Hu},
  booktitle={NeurIPS 2023 Foundation Models for Decision Making Workshop},
  year={2023},
  url={https://openreview.net/forum?id=ltUrSryS0K}
}
```

**License note.** As of 2026-10-24, Avalon-LLM publishes no license: its README has an empty
"License" section and the repository has no LICENSE file. Avalon-LLM itself builds on
[AgentBench](https://github.com/THUDM/AgentBench), which is Apache-2.0. For that reason, the only
code vendored here is `arena/`, the batch runner written for this project, which contains no
Avalon-LLM game code. AvalonBot's own engine is adapted from Avalon-LLM, though, so it's worth
asking the AvalonBench authors for an explicit license before publishing beyond the hackathon.
AvalonBot itself doesn't have a license yet either.
