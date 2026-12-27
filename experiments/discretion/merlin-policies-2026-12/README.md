# Three Merlins on the same 80 deals (December 2026)

240 Haiku games, no model errors, 80 matching deals. The observer is Opus, shooting from the finished game's public log.
The test and the stopping rule were fixed before the wins were opened ([roadmap](../../../docs/roadmap.md)). Seeds 0-39 of `always` are the October games.

> **Note, 2026-12-27:** Percival's table ignores quest 1 votes under `selective` and counts them under `always` and `never`, so `selective` differs from both in two seats.
> For `always` this was planned (see the roadmap's assumptions); for `never` we hadn't said so. Replays show no bias either way ([details](../last-chance-2026-12/)).

| | `always` | `selective` | `never` |
|---|---|---|---|
| Good passes 3 quests | 80 | 73 | 45 |
| Warned observer finds Merlin | 64/80 | 34/73 | 5/45 |
| **Good wins, warned observer (primary)** | **16** | **39** (p = 0.0004) | **40** (p = 0.0002) |
| Good wins, second warning wording | 14 | 34 (p = 0.0005) | 37 (p = 0.0002) |
| **Observer told how this Merlin plays, finds Merlin** | 65/80 | **62/73** | 10/45 |
| **Good wins, informed observer** | 15 | **11** (p = 0.56) | **35** (p = 0.003) |
| Observer told the three strategies but not which, finds Merlin | 62/80 | 58/73 | 13/45 |
| Good wins, that observer | 18 | **15** (p = 0.69) | 32 (p = 0.034) |
| Good wins live, Haiku Assassin | 37 | 56 (p = 0.003) | 34 (p = 0.76) |

p-values are exact McNemar against `always`. `outcomes.svg` and `outcomes_informed.svg` draw the primary and informed rows.

## What it says

- **Using the secret selectively keeps most of the quests and hides Merlin from an observer that doesn't know the rules.**
- **Tell the observer the rules and the whole gain is gone:** 34 hits become 62 on the same 73 games. Fixed rules are a signature.
- **The observer needn't know which Merlin it faces.** With the exact rules as one of three equally likely strategies, it finds the selective Merlin
  58 times. That is a short, exact list, so it says little about an observer with a vague idea of many strategies.
- `never` ties with `selective` against the warned observer (17 deals to 18) by losing quests instead of losing Merlin, and is the only one
  that holds up against the informed observer (27 deals to 3 over `selective`). These two comparisons were not pre-set.

## Limits

- One game, one player model, one observer model. The informed and three-strategies observers were added after the primary result, each
  before any of its shots.
- The informed text differs by policy, because the policies do. Only `selective` has rules to hand over.
- `never`'s lead over `always` against the three-strategies observer comes from seeds 0-39 (21 to 8); seeds 40-79 give 11 to 10.
- A few secondary outcomes were seen before the end; the roadmap lists them. Pilot seeds 0-9 are included; seeds 40-79 alone give 10, 19, 17.
