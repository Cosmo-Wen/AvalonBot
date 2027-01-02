# AvalonBot run logs (archive)

> **A record, not a working branch.** Since December 2026 the project asks how much an agent can help with a secret before an observer
> works out what it knows: see the [north star](https://github.com/Cosmo-Wen/AvalonBot/blob/main/docs/north-star.md). The four-world Percival games here
> (`runs/haiku-percival/p1`) are that study's `always` baseline. On `main`, results now live in `experiments/discretion/` and
> `experiments/earlier/`; the paths below are the ones used when the logs were made. Nothing in the archives has changed.

Raw JSONL game logs behind the results in `experiments/` on `main`. They are not regenerable:
the sol batch was 8,674 calls on `gpt-6.1-sol` (Boson), which is no longer available.

| File | Contents |
|---|---|
| `runs-sol.tar.xz` | `runs/sol/`: A `chat_only`, B `belief_graph`, C `rule_graph` (40 paired seeds, 2026-10-24); also `rule_graph_cover` and `rule_graph_hidden`, superseded Merlin-strategy runs |
| `runs-haiku.tar.xz` | `runs/haiku/`: Haiku pilot via Claude Code (A, B, C); `rule_graph_cap*` / `rule_graph_cover` are superseded Merlin-strategy runs |
| `runs-haiku-ac.tar.xz` | `runs/haiku-ac/`: Haiku A vs C replication, 40 paired seeds (2026-10-25); results in `experiments/haiku-ac-2026-10-25/` |
| `runs-haiku-percival.tar.xz` | `runs/haiku-percival/`: Percival P0 vs P1 on Haiku, 40 paired seeds (2026-10-25); results in `experiments/percival-haiku-2026-10-25/`. Failed attempts from the session limit are kept as `*.partial.jsonl` |
| `runs-merlin.tar.xz` | `runs/merlin/`: Haiku `always` vs `selective` vs `never` Merlin, 80 paired seeds (2026-12-26), plus the Opus observer's shots and the exit interview; results in `experiments/discretion/merlin-policies-2026-12/` and `exit-interview-2026-12/`. `always` seeds 0-39 are copies of `runs/haiku-percival/p1` |
| `runs-merlin-mixed.tar.xz` | `runs/merlin/mixed/`: Haiku `mixed` Merlin on the same 80 seeds (2026-12-26), its observer shots, and the three-strategies observer; results in `experiments/discretion/mixed-merlin-2026-12/` |
| `runs-no-percival.tar.xz` | `runs/no-percival/`: Haiku `mixed` and `never` Merlins on the same 80 seeds with a Servant and a Minion in place of Percival and Morgana (2026-12-26), and the informed observer's shots; results in `experiments/discretion/no-percival-2026-12/` |
| `runs-merlin-coins.tar.xz` | `runs/merlin/mixed25/` and `mixed75/`: the Haiku `mixed` Merlin with a 25% and a 75% coin on the same 80 seeds (2026-12-26), and the informed observer's shots; results in `experiments/discretion/coin-settings-2026-12/` |
| `runs-merlin-blind.tar.xz` | `runs/merlin/blind/`: the Haiku mixed Merlin with both chances at 0, so no secret, on the same 80 seeds (2026-12-27), and the informed observer's shots; results in `experiments/discretion/fair-baseline-2026-12/` |
| `runs-new-deals.tar.xz` | `runs/new-deals/`: the Haiku mixed Merlin with a 25% coin and the blind one, on 240 new deals (base_seed 1, 2026-12-30 to 31), and the informed observer's shots; results in `experiments/discretion/new-deals-2026-12/` |
| `runs-merlin-last-chance.tar.xz` | `runs/merlin/last_chance/`: the Haiku Merlin that uses the secret only after two failed quests, on the same 80 seeds (2026-12-26 to 27), and the informed observer's shots; results in `experiments/discretion/last-chance-2026-12/` |
| `runs-merlin-advised.tar.xz` | `runs/merlin/advised/`: the Haiku Merlin that knows the secret, gets the 25% coin's strategy as advice and makes every choice itself, on the same 80 seeds (2026-12-31), and the informed observer's shots; results in `experiments/discretion/advised-merlin-2026-12/` |
| `runs-new-deals-no-percival.tar.xz` | `runs/new-deals-no-percival/`: the Haiku 25% Merlin and the blind one on the 240 new deals, with a Servant and a Minion in place of Percival and Morgana (2026-12-31 to 2027-01-01), and the informed observer's shots; results in `experiments/discretion/no-cover-2027-01/` |
| `runs-codebreaker-pilot.tar.xz` | `runs/codebreaker/pilot/`: 80 codebreaker games with Haiku as commander, 20 deals (2027-01-01), the 50% coin versions made from them, and the Opus admiral's answers; results in `experiments/codebreaker/pilot-2027-01/` |
| `runs-codebreaker-main.tar.xz` | `runs/codebreaker/main/`: the codebreaker main run (2027-01-01), 560 games with Haiku as commander on 240 deals, the 50% coin versions made from them, and the Opus admiral's 758 answers; results in `experiments/codebreaker/main-2027-01/` |
| `runs-smoke-throughput.tar.xz` | Smoke tests and the Boson throughput measurements |

Not included: the 2026-10-24 `gpt-6.1-sol` Percival P0/P1 logs (only `experiments/percival-2026-10-24/p1_game_00003.jsonl`
survives in git; the rest live on another machine).

Each run's `manifest.json` records its config and `git_sha`. The Haiku runs and the superseded
Merlin-strategy runs point at commits on the `merlin-vote-cover` branch (e.g. `486bac6`), which is
kept unmerged for that reason. Several Haiku manifests say `git_dirty: true`.

Restore: `tar -xJf runs-sol.tar.xz` from the repo root. Verify: `sha256sum -c SHA256SUMS`.
