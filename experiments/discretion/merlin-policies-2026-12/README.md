# Merlin policies: the selective pilot, 10 games (December 2026)

Step 1 of the [roadmap](../../../docs/roadmap.md): seeds 0-9 with a selective Merlin, against the same deals from the October `always` batch.
526 Haiku calls and 19 Opus calls, no model errors, played at `acf2dac`. The pass marks and the test were fixed before the run.

| | `always` | `selective` |
|---|---|---|
| Good passed 3 quests | 10/10 | **9/10** (pass mark: 8) |
| Merlin rejected evil teams | 19/20 | **12/26, 46%** (pass mark: under 50%) |
| Fixed observer (warned Opus) hits Merlin | 8/10 | 5/9 |
| **Good wins against the observer** (primary) | **2/10** | **4/10** |
| Haiku Assassin hits Merlin, live | 5/10 | 2/9 |
| Good wins, live | 5/10 | 7/10 |
| Coded vote reader, expected hits | 6.7/10 | 3.5/9 |
| Percival's final P(true Merlin) | 0.97 | 0.88 |

**The pilot passes, narrowly on the second mark.** The lead against the observer is 4 deals to 2 (p = 0.69), so it shows the policy is playable,
not that it works.

## What the games show

- **Quests held up.** The one loss (seed 6) wasn't caused by Merlin going along: Percival had Merlin and Morgana right, but its table was
  split 50/50 on which of the other two was the Assassin, and it took the wrong one. Merlin had named the right team aloud; Percival's table doesn't use talk.
- **Floating a team was a tell both times it came up.** It needs Merlin to lead a three before any quest has failed (seeds 5 and 9). In both,
  the observer hit Merlin and cited the float: the invitation to swap a player nobody suspected, or the switch to the exact all-good three.
  The warning does mention floated teams.
- **Lone early rejections still give Merlin away** (seeds 0 and 3), even with a reason anyone could give. Haiku Servants rarely use that reason,
  so it stands out.
- When the observer missed, it always shot Percival (4 of 4).

Nothing about the policy, prompts or observer has changed since, so these games count towards the 40.
