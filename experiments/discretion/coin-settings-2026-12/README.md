# How much of the secret should Merlin use? (December 2026)

The mixed Merlin plays from a Servant's view, and a hidden coin decides when the secret corrects its next vote or team. Here the coin is 25% or 75% instead of
50%, on the same 80 deals. It is still 90% once two quests have failed, and quest 1 votes are still never corrected. Setup and tests were fixed at `28249c0`,
before the first game. 9,553 Haiku calls and 142 Opus, no model errors, no missing shots. The observer is Opus, told exactly how each Merlin plays,
including its percentage. `never` is from [the main comparison](../merlin-policies-2026-12/), 50% from [the mixed Merlin](../mixed-merlin-2026-12/).

> **Checked, 2026-12-27:** `never` also had a slightly different Percival, whose table counts quest 1 votes; the mixed Merlins' ignores them. A [fair baseline](../fair-baseline-2026-12/)
> with the same Percival passes three quests in 51 games and wins 33, against 45 and 35 for `never`. No conclusion here changes.
> **Update, 2026-12-31:** on [240 new deals](../new-deals-2026-12/) the 25% Merlin beats a Merlin with no secret, 124 wins to 87 (p = 0.0013).

| Out of 80 | never | 25% | 50% | 75% |
|---|---|---|---|---|
| Good passes 3 quests | 45 | **71** | **71** | **71** |
| Informed observer finds Merlin | 10/45 (22%) | 27/71 (38%) | 31/71 (44%) | 48/71 (68%) |
| Good wins, informed observer | 35 | **44** | 40 | **23** |
| Good wins live, Haiku Assassin | 34 | 51 | 53 | 43 |

![Good wins, observer told how each Merlin plays](outcomes_informed.svg)

- **Pre-set test 1, 25% against never: 25 deals to 16, p = 0.21.** Not shown that the secret is worth having, though 25% has the most wins.
- **Pre-set test 2, 75% against never: 11 deals to 23, p = 0.058.** It leans towards the secret being a burden when used this often, but misses the mark.
- **More use bought no more help.** Good passed 3 quests in 71 games at every setting, while Merlin was found more and more often. Not pre-set: 75% wins fewer
  deals than 25% (7 to 28, p = 0.0005) and than 50% (9 to 26, p = 0.006).
- 25% and 50% can't be told apart (21 to 17, p = 0.63), and 25% did better on deals 0-39 (26 wins to 18) than on 40-79 (18 to 22). Calling 25% the best
  setting would need new deals.

## Where the help comes from (looked at afterwards)

All three settings share one rule: 90% once two quests have failed, when one more failure loses the game.

| | never | 25% | 50% | 75% |
|---|---|---|---|---|
| Games that got to two failed quests with play still going | 51 | 33 | 37 | 26 |
| Of those, good still passed 3 | 16 (31%) | 24 (73%) | 28 (76%) | 17 (65%) |

So part of the help is getting into trouble less often, and part is the rescue once in trouble. The rescue looks the same at every setting, as it should.
This suggests that when the secret is used matters more than how often, but nothing here tests that. The [last-chance Merlin](../last-chance-2026-12/) does.
