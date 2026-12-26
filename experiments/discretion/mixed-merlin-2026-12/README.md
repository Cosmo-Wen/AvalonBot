# The mixed Merlin: a 10-game pilot (December 2026)

Merlin plays from a Servant's view, and a private coin decides when the secret corrects its next vote or team (`avalon/merlin.py`). Rules, pass marks
and the informed text were fixed at `ca87eec`, before the first game. Seeds 0-9; the other three are the same deals from
[the main comparison](../merlin-policies-2026-12/). 592 Haiku calls, 18 Opus, no model errors.

| Seeds 0-9 | always | selective | never | **mixed** |
|---|---|---|---|---|
| Good passes 3 quests | 10 | 9 | 7 | **9** (pass mark: 7) |
| Informed observer finds Merlin | 7/10 | 6/9 | 1/7 | **2/9** (pass mark: half) |
| Good wins, informed observer | 3 | 3 | 6 | **7** |
| Warned observer finds Merlin | 8/10 | 5/9 | 1/7 | **1/9** |
| Good wins, warned observer | 2 | 4 | 6 | **8** |
| Good wins live, Haiku Assassin | 5 | 7 | 6 | 6 |

**Both marks are passed. Ten games can't rank the policies:** `mixed` is one win ahead of `never` against the informed observer.

- The coin was obeyed in every vote it covered.
- When either observer missed, it named Percival 10 times and the Servant 5. Its reasons cite the same things as before (a lone "no", an all-good team), but
  now other players do them too.
- Luck helped: several teams with evil on them passed because evil chose not to fail the quest.
