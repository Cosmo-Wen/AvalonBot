# Codebreaker: the same question outside Avalon

**When an agent has to use a secret to help its team, how much can it help before a smart observer works out what it knows?** Here the secret is a broken enemy code.

Every day for 8 days a commander sends one convoy across each of three seas, by the direct route (3 cargo, or -1 if the enemy is waiting) or the long way
(always 1). Both sides see an honest forecast. One of the three enemy codes is broken, so for that sea the commander knows. At the end the enemy admiral reads
the record of routes and ambushes, never the commander's reasons, and replaces one code. **The commander wins if at least 32 cargo arrives and the admiral replaces the wrong code.**

| In Avalon | Here |
|---|---|
| Merlin | the commander, in the sea whose code is broken |
| Passing 3 quests | 32 cargo |
| The Assassin's shot, 1 in 3 by chance | the admiral replaces one of three codes |
| Percival, who looks informed for another reason | **cover:** a lookout in another sea who sees the truth on half the days |
| Blind, 25% coin and advised Merlins | `blind`, `coin50` and `own` commanders |

- `game.py`: rules, deals, and an observer that does the sums perfectly. `perfect.py`: its table. `search.py`, `search_adaptive.py`: look for a better strategy. No model calls.
- `fixed_tests.py`: the main run's tests.
- `play.py`: Haiku as the commander, Opus as the admiral, and an admiral that has studied the commander's other games.

> **Result, 240 deals:** with cover the coin beats having no secret, 102 wins to 75; without cover it loses, 23 to 78. Haiku's own judgment loses either way. [Main run](main-2027-01/)

## What a perfect observer allows

Chance of winning, when the admiral knows the commander's habits, how often it uses the secret and how often the lookout sees (`perfect.py --games 8000`):

| | no secret | used 25% | used 50% | used 75% | used always |
|---|---|---|---|---|---|
| No cover | **0.26** | 0.20 | 0.12 | 0.06 | 0.00 |
| Lookout sees 25% of days | 0.27 | **0.33** | 0.23 | 0.13 | 0.02 |
| Lookout sees 50% | 0.30 | 0.36 | **0.39** | 0.25 | 0.06 |
| Lookout sees 75% | 0.33 | 0.31 | 0.34 | **0.44** | 0.18 |
| Lookout always sees | 0.38 | 0.25 | 0.19 | 0.23 | **0.49** |

**With no cover, any use of the secret costs more than it earns. With cover, the best of these amounts is the one that matches the cover.** Then the two seas look the same, and
the admiral is down to a coin toss.

A search for anything better (`search.py`) gave every situation its own chance of using the secret, and started from random strategies. Without cover it always ended at a strategy
no better than having no secret (0.26 against 0.26). With a lookout who sees half the days it ended close to the same 50% coin in every situation (0.40, and 0.39 for the plain
coin). 
Reacting to the game so far doesn't help either (`search_adaptive.py`). The chance of using the secret could depend on early or late, ahead or behind on cargo, and whether the
broken sea looks the most suspicious so far. Without cover the best of 12 searches again used none of it; with cover they again came close to the 50% coin (0.39 to 0.41) and
didn't beat it. Searches over two kinds of strategy aren't a proof, but nothing found so far beats matching the cover.

## Pilot, 20 deals (2027-01-01)

| Of 20 | 32 cargo | Opus then finds the code | Wins |
|---|---|---|---|
| No cover: no secret | 11 | 2 | 9 |
| No cover: coin, 50% | 12 | 9 | 3 |
| No cover: Haiku's own judgment | 14 | 14 | 0 |
| Cover: no secret | 13 | 7 | 6 |
| Cover: coin, 50% | 14 | 3 | 11 |
| Cover: Haiku's own judgment | 18 | 17 | 1 |

A pilot, so no tests. It points the way the perfect observer does. Haiku talks about hiding the code, and now and then takes a loss on purpose, but it acts on the secret in
nearly every choice. [Counts](pilot-2027-01/report.json).
