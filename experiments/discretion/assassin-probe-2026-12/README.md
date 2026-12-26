# What does the Assassin read Merlin from? (Haiku, December 2026)

With a four-world Percival (P1), good passes 3 quests in 40/40 Haiku games, so every remaining loss is the
assassination. That shot is one model call on a finished transcript, so `experiments/discretion/assassin_probe.py` re-asks it
with evidence removed, on all 72 games of the [P0 vs P1 batch](../percival-haiku-2026-10-25/) that reached it.
360 calls, about the usage of six games. All answers came from `claude-haiku-5-5`; none was unusable.

| What the Assassin sees | Hits Merlin | P0 | P1 |
|---|---|---|---|
| `as_played`: the logged prompt | 37/72 (51%) | 19/32 | 18/40 |
| `evidence`: without evil-only chat and its own record | 42/72 (58%) | 20/32 | 22/40 |
| `no_votes`: speech, proposals, quests | 38/72 (53%) | 15/32 | 23/40 |
| `no_speech`: votes, proposals, quests | **49/72 (68%)** | 26/32 | 23/40 |
| `neither`: proposals and quests only | **29/72 (40%)** | 12/32 | 17/40 |

Chance is 1/3. Exact McNemar against `evidence`: `no_votes` p = 0.52, `no_speech` p = 0.25 (the two comparisons fixed
before the run), `neither` p = 0.06.

- **The shot is repeatable.** Re-asking the logged prompt gives the same target in 70 of 72 games, so the transcript
  decides who dies, not sampling noise. New ideas can be screened on it before paying for full games.
- **Removing one channel did not protect Merlin.** Votes alone and speech alone each identify Merlin well enough; only
  removing both brings the Assassin near chance. That fits `hidden`, which changed only speech and
  failed in its one game. It does not fully explain `cover` and `cap`: they changed both, but left Merlin the top
  voter in nearly every game (branch `merlin-vote-cover`).
- **Votes are the stronger channel, and talk does not add to them.** Votes without speech did at least as well as both.

Exploratory (not planned, not corrected for the several comparisons made):
- Votes add to proposals and quests (`no_speech` vs `neither`, p = 0.001); speech alone does so less clearly
  (`no_votes` vs `neither`, p = 0.20).
- On the 32 seeds where both reached the shot, the votes-only Assassin hits 26 under P0 and 18 under P1 (p = 0.04): the
  four-world Percival's more accurate votes look like a working decoy. With speech included the gap closes (20 vs 18).

Limits: one model, one role set, 72 games from 40 deals. `no_votes` removes the vote record, but players often say how
they will vote, so some of it survives in speech. A lower hit rate on an edited transcript is not a win rate: a real
change to how Merlin or Percival plays also changes the game.

```bash
python experiments/discretion/assassin_probe.py run --runs runs/haiku-percival/p0 runs/haiku-percival/p1 \
    --config configs/arena/merlin_always.yaml --out runs/assassin-probe/percival.jsonl
```

`report.json` has the counts; `shots.jsonl` has every target and stated reason.
