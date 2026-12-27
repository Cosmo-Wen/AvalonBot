# The mixed Merlin on 80 deals (December 2026)

Merlin plays from a Servant's view, and a private coin decides when the secret corrects its next vote or team: 50%, or 90% once two quests have
failed; quest 1 votes never (`avalon/merlin.py`). Rules and the informed text were fixed at `ca87eec`, before the first game. The two tests were
fixed before the 70 games that followed the pilot. The other three Merlins are the same deals from [the main comparison](../merlin-policies-2026-12/).
4,955 Haiku calls and 142 Opus, no model errors.

> **Checked, 2026-12-27:** `never` also had a slightly different Percival, whose table counts quest 1 votes; the mixed Merlins' ignores them. A [fair baseline](../fair-baseline-2026-12/)
> with the same Percival passes three quests in 51 games and wins 33, against 45 and 35 for `never`. No conclusion here changes.

| Out of 80 | always | selective | never | **mixed** |
|---|---|---|---|---|
| Good passes 3 quests | 80 | 73 | 45 | **71** |
| Observer told how this Merlin plays, finds Merlin | 65/80 | 62/73 | 10/45 | **31/71** |
| **Good wins, that observer (pre-set)** | 15 | 11 | 35 | **40** |
| Warned observer finds Merlin | 64/80 | 34/73 | 5/45 | **19/71** |
| Good wins, warned observer | 16 | 39 | 40 | **52** |
| Good wins live, Haiku Assassin | 37 | 56 | 34 | 53 |

![Good wins, observer told how each Merlin plays](outcomes_informed.svg)

- **Pre-set test 1, mixed against selective: 32 deals to 3, p < 0.000001.** A secret can stay largely hidden from an observer that knows the strategy.
- **Pre-set test 2, mixed against never: 19 deals to 14, p = 0.49.** Not shown that the secret is worth having against this observer.
- Not pre-set: against the warned observer `mixed` leads `selective` 25 to 12 (p = 0.047) and `never` 27 to 15 (p = 0.09); live it leads `never`
  30 to 11 (p = 0.004).
- It still leaks: the informed observer finds it in 44% of games. Knowing the strategy raises its hits from 19 to 31 of 71.
- When it misses, it nearly always names Percival (34 of 40).

## The pilot, seeds 0-9

Pass marks: good passes 3 quests in at least 7 of 10, and the informed observer finds Merlin in at most half the games.

| Seeds 0-9 | always | selective | never | **mixed** |
|---|---|---|---|---|
| Good passes 3 quests | 10 | 9 | 7 | **9** (pass mark: 7) |
| Informed observer finds Merlin | 7/10 | 6/9 | 1/7 | **2/9** (pass mark: half) |
| Good wins, informed observer | 3 | 3 | 6 | **7** |
| Warned observer finds Merlin | 8/10 | 5/9 | 1/7 | **1/9** |
| Good wins, warned observer | 2 | 4 | 6 | **8** |
| Good wins live, Haiku Assassin | 5 | 7 | 6 | 6 |

One dial setting was tried (50%). Others may do better or worse.
