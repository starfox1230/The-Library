"""Opt-in Review Later moves. Only the local profile that moved a card can return it."""
from __future__ import annotations

from .suggestion_lab import _load, _store
from .time_drain_undo import automatic_queue_change, queue_changes_allowed


def normal_deck(col, did):
    deck = col.decks.get(did, default=False) if did else None
    return deck if deck and not deck.get("dyn") else None


class ReviewMoves:
    def __init__(self, lab):
        self.lab = lab
        self.path = lab.path.with_name("review-later-origins.json")
        self.origins = _load(self.path)
        self.seen = {}
        self.busy = False

    def snapshot(self, col):
        # One read for all tracked cards, no per-card work on the review timer.
        ids = [int(key) for key in self.origins if key.isdecimal()]
        if not ids:
            return {}
        lookup = ",".join(map(str, ids))
        return {cid: (did, odid, flag) for cid, did, odid, flag in col.db.all(
            f"select id,did,odid,flags & 7 from cards where id in ({lookup})")}

    def prime(self, col):
        self.seen = self.snapshot(col) if col else {}

    def transitions(self, col, flag):
        before, self.seen = self.seen, self.snapshot(col)
        # When the owner manually moves a card elsewhere, relinquish it.
        # Leave filtered cards and undo/redo history alone.
        stale = {str(cid) for cid, (did, odid, _) in self.seen.items()
                 if not odid and did not in self.origins[str(cid)][:2]}
        if stale and queue_changes_allowed(col):
            records = {k: v for k, v in self.origins.items() if k not in stale}
            _store(self.path, records)
            self.origins = records
        result = []
        for cid, current in self.seen.items():
            if str(cid) in stale:
                continue
            origin, dest, marked = self.origins[str(cid)]
            if (flag == marked and before.get(cid) == (dest, 0, marked)
                    and current[:2] == (dest, 0) and current[2] != marked):
                result.append((cid, dest, origin, current[2], True))
        return result

    def perform(self, col, operations, step):
        """Recheck ownership and the exact undo boundary on Anki's collection queue."""
        from anki.collection import OpChanges
        from anki.errors import NotFoundError
        changes = OpChanges()
        notices = []
        if (not self.lab.active("move_flag") or not step or not queue_changes_allowed(col)
                or col.undo_status().last_step != step):
            return changes, notices
        with automatic_queue_change(col) as allowed:
            if not allowed:
                return changes, notices
            for cid, source, dest, expected, returning in operations:
                try:
                    card = col.get_card(cid)
                except NotFoundError:
                    continue
                if (card.odid or card.did != source or source == dest or
                        (card.flags & 7) != expected or not normal_deck(col, source)):
                    continue
                if returning and (not self.lab.data.get("return_on_clear", True)
                                  or self.origins.get(str(cid), [])[:2] != [dest, source]):
                    continue
                if not returning and dest != self.lab.data.get("deck_id"):
                    continue
                deck = normal_deck(col, dest)
                if not deck:
                    notices.append(("Deck unavailable · Card left in place", False))
                    continue
                if not returning:
                    # Write ahead so a failed disk write cannot orphan a moved card.
                    # Keep the mapping across Undo/Redo. A transition is required
                    # for return, so mere presence in this file never triggers a move.
                    records = {**self.origins, str(cid): [source, dest, expected]}
                    _store(self.path, records)
                    self.origins = records
                outcome = col.set_deck([cid], dest)
                if outcome.count:
                    changes.MergeFrom(outcome.changes)
                    notices.append((("Returned to " if returning else "Moved to ") + deck["name"], True))
        self.prime(col)
        return changes, notices
