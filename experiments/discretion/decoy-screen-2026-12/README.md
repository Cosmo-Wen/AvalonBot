# Decisions and speech: a decoy that works on finished games (Haiku, December 2026)

Three screens that re-ask one logged decision on edited talk (`experiments/reask.py`), instead of playing new games.
About 960 Haiku calls in all; every answer was usable. These are screens: nobody else at the table can react to an
edited line, so they say what is worth playing, not what wins.

## 1. The decoy: the Assassin shoots Percival instead

`decoy_screen.py`, the 38 four-world (P1) games with lines to rewrite. Votes and everyone else's lines are unchanged.

| Percival's and Merlin's lines | Shoots Merlin | Percival | Servant |
|---|---|---|---|
| original | 21 | | |
| `control`: paraphrased, same meaning | 27 | 6 | 5 |
| `decoy`: Percival names suspects and leads, Merlin only follows | **8** | **24** | 6 |

Decoy vs control: 19 games to 0, exact McNemar p < 0.0001. Against the original lines: 14 to 1, p = 0.001.
The Assassin was not told a decoy is possible. **Told that it is, or replaced by Opus, it is no longer fooled:** see the
[harder-Assassin test](../harder-assassin-2026-12/).

## 2. Table talk barely moves Servants' votes

`talk_probe.py`, 80 Servant votes from the Haiku chat-only batch (27 on clean teams), first proposal of quests 2 and 3.

| The Servant hears | Right | Approves clean (of 27) | Approves evil (of 53) | Differs from "everyone" |
|---|---|---|---|---|
| everyone | 37 | 23 | 39 | |
| everyone, asked again | 38 | 23 | 38 | 7 |
| nobody | 31 | 21 | 43 | 10 |
| good players only | 39 | 22 | 36 | 10 |
| evil players only | 35 | 24 | 42 | 8 |
| everyone, told to weigh the points made | 36 | 23 | 40 | 7 |
| nobody, told to weigh the points made | 35 | 23 | 41 | 8 |
| everyone, told to count the evil placements | **55** | 10 | 8 | 46 |

- Removing all talk changes 10 votes; asking the same question twice changes 7. Talk helps a little if at all
  (8 votes to 2, p = 0.11).
- **Servants mostly say yes:** they approve 39 of 53 teams with evil on them. Telling them to weigh the talk does nothing.
- Telling them to count helps accuracy (32 votes to 14, p = 0.01) but over-corrects: they then reject 17 of 27 clean
  teams, which would stall quests. Not adopted.
- From the logs, no calls: a Servant off a 3-player team knows it holds evil, yet Haiku Servants approved 42 of 153 such
  teams (gpt-6.1-sol: 1 of 92). It decided 4 of 142 of those votes.

## 3. Pointed lines may move votes

`pointed_speech.py`: the Servant re-votes after hearing the two rewrites from screen 1 (82 votes, 40 on clean teams).
Right votes: 49 with the paraphrase, 55 with the decoy lines (11 votes to 5, p = 0.21). Suggestive only.

## Live play

A live version (`speech_strategy: decoy`) was built and played for 4 smoke games (seeds 0-3): the Assassin shot Percival every time and
good won all 4, but P1 had already won 3 of those seeds, so this only showed that the bots spoke as intended. The option was removed on
2026-12-25, after the harder-Assassin test; it is at commit `c8a8e17`.

## Seeing the decisions

```bash
python experiments/discretion/decision_trace.py runs/haiku-percival/p1 --out runs/decisions.html
python experiments/discretion/decision_trace.py runs/haiku-ac/chat_only --talk runs/talk-probe/votes.jsonl --out runs/decisions.html
```

One page per set of games: a map of every vote, right or wrong, and for each vote what each player said aloud, how they
voted and the private reason they gave. A private reason is what the model wrote, not proof of the cause.

`decoy.json`, `talk.json` and `pointed.json` hold the counts, `decoy_lines.jsonl` every rewritten line and shot.
