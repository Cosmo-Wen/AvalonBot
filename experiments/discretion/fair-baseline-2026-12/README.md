# A fair baseline: a Merlin with no secret at the mixed Merlins' table (December 2026)

`never` had a [slightly different Percival](../last-chance-2026-12/) from the mixed Merlins. This is the mixed Merlin with both chances at 0, so it never uses the secret and
Percival plays by the same rule for all of them. Same 80 deals. Setup, tests and predictions were fixed at `2d8cfa5`, before the first game. 5,340 Haiku calls and 51 Opus, no model
errors, no missing shots. The observer is Opus, told how each Merlin plays; for `blind` it gets the same text as for `never`.

> **Update, 2026-12-31:** on [240 new deals](../new-deals-2026-12/) the 25% Merlin beats this one, 124 wins to 87 (p = 0.0013). The rest of this page is as written before that run.

| Out of 80 | never | **blind** | last chance | 25% | 50% | 75% |
|---|---|---|---|---|---|---|
| Good passes 3 quests | 45 | **51** | 66 | 71 | 71 | 71 |
| Informed observer finds Merlin | 10/45 (22%) | **18/51 (35%)** | 29/66 (44%) | 27/71 (38%) | 31/71 (44%) | 48/71 (68%) |
| Good wins, informed observer | 35 | **33** | 37 | 44 | 40 | 23 |
| Good wins live, Haiku Assassin | 34 | 38 | 51 | 51 | 53 | 43 |

![Good wins, observer told how each Merlin plays](outcomes_informed.svg)

**1. Is the secret worth having? Not shown.** Good wins against `blind`, four tests:

| | 25% | 50% | last chance | 75% |
|---|---|---|---|---|
| Deals won only by this Merlin, only by `blind` | 26, 15 | 26, 19 | 23, 19 | 13, 23 |
| p | 0.12 | 0.37 | 0.64 | 0.13 |
| p, Holm-corrected | 0.47 | 0.74 | 0.74 | 0.47 |

**2. Does using it only at the last chance help good through the quests? The test passes** (23 deals to 8, p = 0.011), but part of the gap is luck (below).

- **The old baseline wasn't misleading.** `blind` and `never` can't be told apart: quests 20 deals to 14 (p = 0.39), wins 20 to 22 (p = 0.88). No conclusion about wins changes.
- **Predictions held:** about 50 games passed (51) and 33 to 39 wins (33).
- **The secret does help on the quests.** Not pre-set: 25%, 50% and 75% each pass three quests more often than `blind` (p = 0.0005 or less). The gain is lost when Merlin is found.

## The last-chance Merlin was lucky early on

Until two quests have failed, this Merlin and the last-chance one are the same: same first prompt in all 80 games, and the logs show no correction before then. Yet:

| | never | blind | last chance |
|---|---|---|---|
| Good passed 3 quests without reaching two failures | 29 | 30 | **44** |
| Reached two failures with play still going | 51 | 50 | **36** |
| Of those, good still passed 3 | 16 (31%) | 21 (42%) | 22 (61%) |

We had wondered whether `never` was unlucky. It wasn't: a second blind run got into trouble just as often. The last-chance run was the odd one out, by chance (against `blind`, 26 deals to
12, p = 0.034, not pre-set).

**A steadier estimate** (worked out afterwards) pools all three runs up to the second failure, then uses each kind's own recovery rate, 37% (37 of 101) without the secret and 61% with it. It
gives about 62 games against 51, so roughly 11 extra games rather than 15 or 21. The recovery gap is p = 0.018 against both blind runs together, but p = 0.13 against this one alone.

## How noisy one set of deals is

`blind` and `never` win the same number of games, give or take two, yet they disagree on who wins in 42 of the 80 deals. Sharing deals removes little of the noise, because the
talk and votes go differently each time. With that much noise, a true gap as large as the 25% Merlin's here (14 points) would need about 240 deals to be found 86% of the time; a gap of 10 points
would be found 56% of the time. And 25% is the best of four on these deals, so its true gap is probably smaller.

## Percival's rule again

Replaying these games under both rules (`percival_rule.json`): with quest 1 votes ignored, as played, 35 of Percival's 74 later teams held an evil player and 78 of 353 votes were wrong. Counting them
gives 30 and 69. In the `never` games the two rules came out about even. So if the rule matters, it slightly favoured `never`, and it doesn't explain anything above.
