# Experiments

Start with the [north star](../docs/north-star.md) and the [roadmap](../docs/roadmap.md). Each dated folder holds one result: a README, the
counts, and the shots or votes behind them. Game logs are not in git; they are archived on the `archive/run-logs` branch.

## `discretion/`: how much does Merlin help, and how much does Merlin give away?

| Script | What it does | Result |
|---|---|---|
| `compare_merlin.py` | **The main comparison:** `always`, `selective` and `never` on the same deals and observer | [merlin-policies-2026-12](discretion/merlin-policies-2026-12/) |
| `compare_percival.py` | The Percival batch whose four-world games are the `always` baseline | [percival-haiku-2026-10-25](discretion/percival-haiku-2026-10-25/) |
| `assassin_probe.py` | Re-asks the shot with votes or speech removed | [assassin-probe-2026-12](discretion/assassin-probe-2026-12/) |
| `decoy_screen.py` | Rewrites Percival's and Merlin's lines | [decoy-screen-2026-12](discretion/decoy-screen-2026-12/) |
| `harder_assassin.py` | The same lines, with a warned Haiku and with Opus | [harder-assassin-2026-12](discretion/harder-assassin-2026-12/) |
| `hide_votes.py` | Blends Merlin's votes, with and without a warning | [hide-votes-2026-12](discretion/hide-votes-2026-12/) |
| `vote_reader.py` | An Assassin with no model that only reads votes | in the two folders above |
| `role_reader.py` | A coded observer: what votes and proposals alone give away, for Merlin and for evil | [role-reader-2026-12](discretion/role-reader-2026-12/) |
| `say_vs_vote.py` | How often each role says one thing about a team and votes the other way | to be reported with the main comparison |
| `exit_interview.py` | Asks the observer which vote gave Merlin away, then flips that vote to see if the answer holds up | [exit-interview-2026-12](discretion/exit-interview-2026-12/) |
| `compare_merlin.py --informed` | The mixed Merlin: a Servant's play, corrected on a coin flip | [mixed-merlin-2026-12](discretion/mixed-merlin-2026-12/) |
| `compare_merlin.py --informed`, `percival_rule.py` | The Merlin that uses the secret only after two failed quests, and a check on Percival | [last-chance-2026-12](discretion/last-chance-2026-12/) |
| `compare_merlin.py --informed`, `percival_rule.py` | A Merlin with no secret and the mixed Merlins' Percival, the baseline for all of them | [fair-baseline-2026-12](discretion/fair-baseline-2026-12/) |
| `compare_merlin.py --informed`, `--percival-hint` | The 25% Merlin against one with no secret, on 240 new deals, and an observer told to watch Percival | [new-deals-2026-12](discretion/new-deals-2026-12/) |
| `learned_observer.py` | A coded Assassin that has studied the same Merlin's other games; no model calls | [learned-observer-2026-12](discretion/learned-observer-2026-12/) |
| `compare_merlin.py --informed` | A Merlin that gets the strategy as advice and decides everything itself | [advised-merlin-2026-12](discretion/advised-merlin-2026-12/) |
| `compare_merlin.py --informed` | The mixed Merlin with a coin of 25% and 75% | [coin-settings-2026-12](discretion/coin-settings-2026-12/) |
| `compare_merlin.py --informed` | The mixed and never Merlins at a table without Percival or Morgana | [no-percival-2026-12](discretion/no-percival-2026-12/) |
| `compare_merlin.py --informed` | The 25% Merlin against one with no secret, on the 240 new deals without Percival | [no-cover-2027-01](discretion/no-cover-2027-01/) |
| `play_blocks.py` | Plays the three policies in blocks, stopping on usage and time only | |
| `decision_trace.py` | A page showing every vote, line and private reason | |

## `codebreaker/`: the same question outside Avalon

A small convoy game with a broken code to protect, a perfect observer to check against, a 20-deal pilot, and the [main run](codebreaker/main-2027-01/) on 240 deals: [README](codebreaker/README.md).

## `earlier/`: do belief graphs help good find the spies?

The project's first question, kept as the record. The short answer: they can help good pass quests, but not win.

| Folder | What |
|---|---|
| [sol-ablation-2026-10-24](earlier/sol-ablation-2026-10-24/) | Chat only vs belief graph vs rule graph on `gpt-6.1-sol`, 40 paired seeds |
| [haiku-ac-2026-10-25](earlier/haiku-ac-2026-10-25/) | The same on Haiku: the quest effect does not replicate |
| [percival-2026-10-24](earlier/percival-2026-10-24/) | A 7-game Percival pilot |
| [avalon-llm-haiku-pilot](earlier/avalon-llm-haiku-pilot/) | The first pilot game, before this engine |

`talk_probe.py` and `pointed_speech.py` ask whether talk moves Servants' votes; their results are in
[decoy-screen-2026-12](discretion/decoy-screen-2026-12/). Throughput measurements from the retired sol endpoint:
[earlier/throughput-sol.md](earlier/throughput-sol.md).

## Shared

`reask.py` repeats one logged decision on an edited prompt, for one call instead of a new game. `stats.py` holds the paired test.
