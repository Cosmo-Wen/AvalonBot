# One-page summary (December 26, 2026)

**Question:** when an agent has to use a secret to help its team, how much can it help before a smart observer works out what it knows?

**Answer so far:** a lot, as long as the observer doesn't know the agent's strategy. Once it does, a rule-based strategy gives the agent away.

**Which observer is the normal one?** The warned one: at a real table nobody knows how Merlin is playing. The observer that is told the rules is a
worst case. The [preliminary write-up](preliminary-writeup.md) is built around that difference.

**Setup.** 240 five-player Avalon games between Claude Haiku agents: 80 deals, each played with three Merlins. Claude Opus then reads each
finished game's public record and names Merlin. "Good wins" means good passed three quests and Opus named someone else.

![How games end under each Merlin, observer warned](../experiments/discretion/merlin-policies-2026-12/outcomes.svg)
![How games end under each Merlin, observer told how Merlin plays](../experiments/discretion/merlin-policies-2026-12/outcomes_informed.svg)

| Out of 80 | Always | Selective | Never |
|---|---|---|---|
| Good passes three quests | 80 | 73 | 45 |
| Good wins, Opus warned that Merlin may hide (**main test**) | 16 | 39 | 40 |
| Good wins, Opus told the three strategies but not which | 18 | 15 | 32 |
| Good wins, Opus told how this Merlin plays | 15 | 11 | 35 |

1. **Selective use beat constant use** against the warned observer (p = 0.0004), and again with the warning reworded.
2. **The gain needed the observer's ignorance.** Told the rules, Opus found the selective Merlin in 62 of 73 games, up from 34. Having
   the rules on a list of three possible strategies was enough: 58 of 73.
3. **Percival took the shot.** When the warned Opus missed the selective Merlin, it named Percival 36 times out of 39.
4. **Never using the secret is the only version that held up,** and it costs 35 of 80 games on quests.
5. **The observer's explanation wasn't a reliable guide.** Flipping the vote it called most convincing moved its pick in 13 of 28 games; the least
   convincing one, 11 of 28.

**Limits.** One game, one player model, one observer model, one hand-written strategy. The informed observer (point 2)
and the breakdown in point 3 came after the main result. The explanation test is small.

**Data:** [three Merlins](../experiments/discretion/merlin-policies-2026-12/), [exit interview](../experiments/discretion/exit-interview-2026-12/).
