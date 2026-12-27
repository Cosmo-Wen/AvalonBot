# Using the secret only at the last chance (December 2026)

This Merlin plays blind until two quests have failed, then the secret corrects its votes, teams and talk 90% of the time. Same 80 deals and coin draws as the other
mixed Merlins. Setup, tests and expected results were fixed at `f934648`, before the first game. 4,910 Haiku calls and 66 Opus, no model errors. The
observer is Opus, told exactly how each Merlin plays. The other columns are from [the coin settings](../coin-settings-2026-12/).

> **Update, 2026-12-27:** the [fair baseline](../fair-baseline-2026-12/) has been played. It passes three quests in 51 games and wins 33. So `never` wasn't unlucky; this
> run was lucky before its secret came into play. The help is still there (66 against 51, p = 0.011) but smaller, about 11 games. Wins still show nothing (p = 0.64).
> The rest of this page is as written before that run.

| Out of 80 | never | **last chance** | 25% | 50% | 75% |
|---|---|---|---|---|---|
| Good passes 3 quests | 45 | **66** | 71 | 71 | 71 |
| Informed observer finds Merlin | 10/45 (22%) | **29/66 (44%)** | 27/71 (38%) | 31/71 (44%) | 48/71 (68%) |
| Good wins, informed observer | 35 | **37** | 44 | 40 | 23 |
| Good wins live, Haiku Assassin | 34 | 51 | 51 | 53 | 43 |

- **Pre-set test 1, help: 29 deals to 8 over never, p = 0.0008.** It passes, but not mainly for the reason we set out to test (below).
- **Pre-set test 2, wins: 21 deals to 19, p = 0.87.** No sign that this Merlin wins more than one with no secret.

## Most of the gain came before the secret was used

Until two quests have failed, this Merlin and `never` both play blind, so their games should go alike. They didn't:

| | never | last chance |
|---|---|---|
| Good passed 3 quests without reaching two failures | 29 | **44** |
| Reached two failures with play still going | 51 | **36** |
| Of those, good still passed 3 | 16 (31%) | 22 (61%) |

- **The rescue looks real:** 61% against 31% (p = 0.008, not pre-set), and not clearly below the other coins (69 of 96). It explains about 11 of the 21 extra games.
- **The other 10 or so can't come from the secret.** Reaching two failures less often (25 deals to 10, p = 0.017, not pre-set) is either luck or the flaw below.
- **Being found isn't mainly the secret leaking either.** Opus found this Merlin in 21 of the 44 games where it never used the secret, and in 8 of the 22 where it did.
  A blind guess among three good players is 1 in 3.

So `never` may have been an unlucky baseline, and every comparison with it is shakier than its p-value says.

## A flaw in the design

Percival is played by code that keeps a table of who Merlin is. Under `mixed` (this Merlin and every coin setting) and `selective`, the table ignores quest 1 votes; under
`never` and `always` it counts them. So `never` and the mixed Merlins differ in Percival as well as in Merlin. We had said everything else was the same. It wasn't.

`percival_rule.py` replays the finished games under both rules, and reproduces every decision Percival really made. In the 80 `never` games:

| Percival's later decisions | Counts quest 1 votes (as played) | Ignores them |
|---|---|---|
| Teams with an evil player, of 65 | 26 | 27 |
| Wrong votes, of 348 | 70 | 68 |

The rule changes at least one decision in 24 of the 80 games, but neither version plays better. So it adds noise and probably doesn't explain the gap, though a replay can't show how a
changed game would have gone on. Comparisons among the mixed Merlins, and between them and `selective`, aren't affected. Neither are the
[games without Percival](../no-percival-2026-12/).

**The fix:** play a fresh blind Merlin on the same deals with the same Percival as the mixed Merlins, and compare them all with that.
