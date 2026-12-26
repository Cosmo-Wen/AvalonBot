r"""How much of the secret Merlin uses (`merlin_policy` in the arena config).

    always      the model decides everything knowing who is evil. It is told to blend in, but nothing makes it.
    selective   the rules below decide votes and teams; the model does the talking.
    never       Merlin is dealt a Servant's view of the game, so nothing it does can carry the secret.

The selective rules (docs/north-star.md):
- Quest 1: approve every team, as people do. A "no" there needs a reason, and nobody has one yet.
- Later: reject an evil team only with a reason anyone could give (`public_reason`); otherwise go along.
- Leading a pair: take a clean one. Half of all pairs with Merlin on them are clean, so it says little.
- Leading a three: only one three is all good and it names every good player, so float a team with one evil player,
  invite objections, and switch if a good player gives a reason. If nobody does, send it while good has lost no quest.
- One more failed quest loses the game: use the secret fully.
"""
from dataclasses import dataclass
from typing import Optional, Sequence, Tuple

POLICIES = ("always", "selective", "never")


@dataclass(frozen=True)
class TeamPlan:
    clean: Tuple[int, ...]
    floated: Optional[Tuple[int, ...]] = None  # announced first, with one evil player on it
    swap_out: Optional[int] = None             # that evil player
    swap_in: Optional[int] = None              # the good player who replaces them
    may_send_floated: bool = False


class SelectiveMerlin:
    def __init__(self, owner: int, evil: Sequence[int], num_players: int = 5):
        self.owner = owner
        self.evil = frozenset(evil)
        self.good_others = [p for p in range(num_players) if p != owner and p not in self.evil]

    @staticmethod
    def _quests(log, success):
        return [e for e in log if e.kind == "quest_result" and bool(e.success) == success]

    def last_chance(self, log) -> bool:
        return len(self._quests(log, False)) >= 2

    def _failed_with(self, player, log) -> int:
        return sum(player in e.members for e in self._quests(log, False))

    def public_reason(self, team, log) -> Optional[str]:
        r"""A reason against this evil team that needs no secret, or None."""
        failed = [p for p in team if p in self.evil and self._failed_with(p, log)]
        if failed:
            return f"Player {failed[0]} was on a failed quest"
        if len(team) == 3 and self.owner not in team:
            return "I'm good and not on it, so a team of three must include an evil player"
        return None

    def vote(self, team, quest: int, log) -> Tuple[bool, str]:
        if not self.evil.intersection(team):
            return True, "clean team"
        if self.last_chance(log):
            return False, "one more failed quest loses the game"
        if quest == 1:
            return True, "everyone approves in quest 1"
        reason = self.public_reason(team, log)
        return (False, reason) if reason else (True, "no public reason against it")

    def plan(self, team_size: int, log) -> TeamPlan:
        def record(p):  # most passed quests, then fewest failed ones, then lowest seat
            return (-sum(p in e.members for e in self._quests(log, True)), self._failed_with(p, log), p)
        partner, other = sorted(self.good_others, key=record)
        if team_size == 2:
            return TeamPlan(clean=tuple(sorted((self.owner, partner))))
        clean = tuple(sorted((self.owner, partner, other)))
        unmarked = sorted((p for p in self.evil if not self._failed_with(p, log)), key=record)
        if self.last_chance(log) or not unmarked:
            return TeamPlan(clean=clean)
        return TeamPlan(clean=clean, floated=tuple(sorted((self.owner, partner, unmarked[0]))), swap_out=unmarked[0], swap_in=other,
                        may_send_floated=not self._quests(log, False))
