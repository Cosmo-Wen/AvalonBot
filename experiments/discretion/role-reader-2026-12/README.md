# What do votes and proposals alone give away? (December 2026)

Step 5 of the [roadmap](../../../docs/roadmap.md): 280 finished games, a coded observer (`role_reader.py`), no talk and no model calls.
The observer learned how each role votes and proposes from other games of the same batch, so it knows these players' habits.
"Redrawn" means that side's votes were replaced with votes at the Servants' rate, and the observer relearned.

**Finding Merlin**, by an Assassin who knows the evil pair (chance 33%), games that reached the shot, results and votes only:

| Batch | As played | Merlin's votes redrawn |
|---|---|---|
| sol, 120 games | 85% | 32% |
| Haiku, 80 games | 90% | 34% |
| Haiku with Percival, chat only, 40 games | 69% | 30% |
| Haiku with Percival, belief table, 40 games | 78% | 32% |

**Finding the evil pair**, by an outsider who knows nothing (chance 10%), from everything but talk:

| Batch | After quest 2: results only | as played | evil votes redrawn | Whole game: results only | as played | evil votes redrawn |
|---|---|---|---|---|---|---|
| sol | 40% | 86% | 64% | 92% | 98% | 98% |
| Haiku | 40% | 63% | 61% | 66% | 94% | 90% |
| Haiku with Percival, chat only | 29% | 38% | 28% | 68% | 92% | 83% |
| Haiku with Percival, belief table | 44% | 62% | 49% | 64% | 85% | 83% |

## What it says

- **Votes are where Merlin leaks.** Redraw only those and an observer reading votes is back to guessing.
- **Evil's votes are a smaller leak.** Over a whole game the drop is 0 to 9 points, within the noise. Early on it is clear for sol (22 points)
  and unclear for Haiku (2 to 13 points, overlapping intervals).
- **Merlin's votes also point at evil.** With them redrawn, naming the evil pair in the Haiku batch falls from 94% to 83%. That is the help a
  quiet Merlin gives up.

## Limits

- Teams and results stay as played, so this is about reading votes, not about how a game with those votes would have gone.
- 40-game batches have intervals about 25 to 30 points wide. The intervals are in the JSON files.
- Proposals can't be redrawn without changing the game, so their share is only seen by adding them.
- A first version hid everyone's votes but the evil pair's. It was thrown out: that alone singles them out.
