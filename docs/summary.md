# One-page summary (updated January 1, 2027)

**Question:** when an agent has to use a secret to help its team, how much can it help before a smart observer works out what it knows?

**Answer so far:** a lot, if the observer doesn't know the agent's strategy. Once it does, fixed rules give the agent away, but a strategy with
some chance in it holds up much better.

**Which observer is the normal one?** The warned one: at a real table nobody knows how Merlin is playing. The observer that is told the rules is a
worst case. The [preliminary write-up](preliminary-writeup.md) is built around that difference.

**Setup.** 320 five-player Avalon games between Claude Haiku agents: 80 deals, each played with four Merlins (points 6 and 7 add 160 more each, point 8 adds 80). Claude Opus then reads each
finished game's public record and names Merlin. "Good wins" means good passed three quests and Opus named someone else.

![How games end under each Merlin, observer warned](../experiments/discretion/mixed-merlin-2026-12/outcomes_warned.svg)
![How games end under each Merlin, observer told how Merlin plays](../experiments/discretion/mixed-merlin-2026-12/outcomes_informed.svg)

| Out of 80 | Always | Selective | Never | Mixed |
|---|---|---|---|---|
| Good passes three quests | 80 | 73 | 45 | 71 |
| Good wins, Opus warned that Merlin may hide (**main test**) | 16 | 39 | 40 | 52 |
| Good wins, Opus told the three strategies but not which | 18 | 15 | 32 | not tested |
| Good wins, Opus told how this Merlin plays | 15 | 11 | 35 | 40 |

1. **Selective use beat constant use** against the warned observer (p = 0.0004), and again with the warning reworded.
2. **The gain needed the observer's ignorance.** Told the rules, Opus found the selective Merlin in 62 of 73 games, up from 34. Having
   the rules on a list of three possible strategies was enough: 58 of 73.
3. **Percival took the shot.** When the warned Opus missed the selective Merlin, it named Percival 36 times out of 39.
4. **Never using the secret also held up,** but it costs 35 of 80 games on quests.
5. **A strategy with chance in it survives being known.** Mixed plays like a Servant and lets a hidden coin decide when the secret corrects a move: 40
   wins against 11 for the fixed rules (p < 0.000001). Its lead over a Merlin with no secret, 40 to 33, is not significant (p = 0.37).
6. **It leans on the table around it.** With a Servant and a Minion in place of Percival and Morgana, the mixed Merlin won 21 instead of 40 against the
   observer that knows how it plays, and never won 27. Good passed three quests less often (56 games, not 71), and Merlin was found more often (63%, not
   44%; p = 0.049, only suggestive). **On the 240 new deals the 25% Merlin's gain vanished too:** 69 wins against 83 with no secret (p = 0.19), where it led 124 to 87 with Percival.
   The difference, 21 points (9 to 34), is what cover is worth.
7. **More use wasn't more help.** With the coin at 25%, 50% and 75%, good passed three quests in 71 games each time, but the same observer found Merlin in 38%, 44% and
   68% of them. Wins: 44, 40, 23, against 33 with no secret. None of them differs clearly from that (25% p = 0.12, 75% p = 0.13, before correcting for four tests).
   **On 240 new deals, 25% did beat no secret:** 124 wins against 87 (p = 0.0013), by getting through more quests (205 against 161) without being found more often. It held
   when the observer was also told to watch Percival for clues: 130 against 94 (p = 0.0009).
   **But it vanished against a coded observer that had studied this Merlin's other games:** 55 against 64.5 (p = 0.33). About 40 games of study were enough.
8. **Saving the secret for the last chance** got good through the quests in 66 games against 51 with no secret (p = 0.011), but won only 37 against 33 (p = 0.64). Part of
   that help was luck before the secret was used; about 11 extra games is a steadier estimate.
   (Points 5, 7 and 8 use a [fairer no-secret baseline](../experiments/discretion/fair-baseline-2026-12/): never had a slightly different Percival. It came out much the same, 35 wins.)
9. **The observer's explanation wasn't a reliable guide.** Flipping the vote it called most convincing moved its pick in 13 of 28 games; the least
   convincing one, 11 of 28.
10. **The model's own judgment isn't enough.** Given the 25% coin's strategy as advice, Haiku won 28 of 80: better than being told only to blend in (15, p = 0.024), no better than having no secret (33,
   p = 0.49). Its reasons never mention the secret, but every team it led was all good.

11. **A secret is worth what its cover can explain, outside Avalon too.** In [a convoy game](../experiments/codebreaker/main-2027-01/) with a broken enemy code, a commander that used the code on half the days won 102 of 240, against 75
   without it (p = 0.006), when a lookout elsewhere could explain its luck. With no lookout it won 23 against 78. Left to its own judgment, Haiku won 8 of 80, against 22 without the secret (p = 0.009).

**Limits.** Two games, one of them our own, one player model, one observer model, two hand-written strategies. The informed observer (point 2)
and the breakdown in point 3 came after the main result. The explanation test is small.

**Data:** [three Merlins](../experiments/discretion/merlin-policies-2026-12/), [no Percival](../experiments/discretion/no-percival-2026-12/), [no cover](../experiments/discretion/no-cover-2027-01/), [coin settings](../experiments/discretion/coin-settings-2026-12/), [last chance](../experiments/discretion/last-chance-2026-12/), [fair baseline](../experiments/discretion/fair-baseline-2026-12/), [new deals](../experiments/discretion/new-deals-2026-12/), [learned observer](../experiments/discretion/learned-observer-2026-12/), [advised Merlin](../experiments/discretion/advised-merlin-2026-12/),
[exit interview](../experiments/discretion/exit-interview-2026-12/).
