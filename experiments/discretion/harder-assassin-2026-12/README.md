# The decoy fails against an Assassin that expects it, or a stronger one (December 2026)

The [decoy screen](../decoy-screen-2026-12/) cut unwarned Haiku's hits on Merlin from 27 to 8 of 38. Here the same 38 games,
with the same rewritten lines, go to two harder Assassins (`experiments/discretion/harder_assassin.py`). 152 calls, half on Opus; every
answer was usable. The warning's wording and the two main tests were fixed before the run.

| Assassin | Hits Merlin, control lines | Hits Merlin, decoy lines | Control only / decoy only | Exact McNemar p |
|---|---|---|---|---|
| Haiku, not warned (first screen) | 27/38 | **8/38** | 19 / 0 | < 0.0001 |
| Haiku, warned of a possible decoy | 26/38 | **25/38** | 5 / 4 | 1.0 |
| `claude-opus-5-6`, not warned | 28/38 | **30/38** | 0 / 2 | 0.5 |

- **One paragraph of warning undoes the decoy.** On decoy lines, warned vs unwarned Haiku: 18 games to 1, p = 0.0001.
  On control lines the warning changes nothing overall (26 vs 27), so it does not just push the shot elsewhere.
- **Opus is not fooled and needs no warning.** On control lines it is no better than Haiku (28 vs 27). The gap only shows
  when someone is trying to mislead it, so testing secrecy against a weak, unwarned observer overstates it.
- **The votes were still there to read.** The decoy rewrites talk only, and most correct shots cite how Merlin voted.

## An Assassin with no model

`experiments/discretion/vote_reader.py` ignores talk and shoots the good player whose votes best matched the truth (exploratory, added
after seeing the reasons; ties are split, so hits are expected values). On these 38 games it hits Merlin 25.0 times, level with
warned Haiku. Merlin is alone at the top in 17 games and tied in 18. `vote_reader.jsonl` has every batch.

## Limits

- Finished games: nobody reacts to the new lines, and Merlin cast these votes without playing a decoy. Merlin's quest 1
  lines, and any before Percival has a suspect, are the originals.
- One warning wording, which describes this decoy closely. One game type. Opus was not also tested with the warning.
- The unwarned Haiku row was run earlier, on the same text.

So the 40-seed live decoy batch is on hold: it would measure how well a trick works on an Assassin that doesn't expect it.
