from __future__ import annotations

from copy import deepcopy
from datetime import datetime
import json
from pathlib import Path
from typing import Any

from aqt import gui_hooks, mw
from aqt.qt import QTimer

from .card_safety import log_card_safety_event
from .common import card_id_search, create_or_update_filtered_deck, rebuild_filtered_deck, user_files_dir


_LEGACY_BATCHES_PATH = user_files_dir() / "no_image_restore_batches.json"
_profile_batches_path: Path | None = None
RECOVERY_DECK_NAME_PREFIX = "Recovered Pocket Knife Filtered Cards "
_HOOK_REGISTERED = False
_restore_timer: QTimer | None = None
_MAX_CARDS_PER_TERM = 250


def _read_batches(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return []
    if not isinstance(data, list):
        return []
    return [item for item in data if isinstance(item, dict)]


def _write_batches(path: Path, batches: list[dict[str, Any]]) -> None:
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(batches, indent=2, sort_keys=True), encoding="utf-8")
    temporary.replace(path)


def _load_batches() -> list[dict[str, Any]]:
    return _read_batches(_profile_batches_path) if _profile_batches_path else []


def _save_batches(batches: list[dict[str, Any]]) -> None:
    if _profile_batches_path is not None:
        _write_batches(_profile_batches_path, batches)


def _filtered_deck_exists(deck_id: int) -> bool:
    try:
        deck = mw.col.decks.get(int(deck_id), default=False)
    except Exception:
        return False
    return bool(deck and deck.get("dyn"))


def _migrate_legacy_batches() -> None:
    # The old shared file has no profile information. Even an exact name
    # can occur in several profiles, so only claim a live filtered deck ID.
    legacy = _read_batches(_LEGACY_BATCHES_PATH)
    if not legacy:
        return
    batches = _load_batches()
    known_ids = {batch.get("target_deck_id") for batch in batches}
    unclaimed = []
    for batch in legacy:
        target_id = batch.get("target_deck_id")
        if not isinstance(target_id, int) or not _filtered_deck_exists(target_id):
            unclaimed.append(batch)
        elif target_id not in known_ids:
            batches.append(batch)
            known_ids.add(target_id)
    if len(unclaimed) < len(legacy):
        # Write the destination first. A retry after interruption is safe.
        _save_batches(batches)
        _write_batches(_LEGACY_BATCHES_PATH, unclaimed)


def _clean_card_ids(raw_ids: Any) -> list[int]:
    if not isinstance(raw_ids, (list, tuple, set)):
        return []
    cleaned: list[int] = []
    seen: set[int] = set()
    for raw_id in raw_ids:
        try:
            card_id = int(raw_id)
        except Exception:
            continue
        if card_id <= 0 or card_id in seen:
            continue
        seen.add(card_id)
        cleaned.append(card_id)
    return cleaned


def _normalize_source_filtered_cards(raw_value: Any) -> dict[int, list[int]]:
    if not isinstance(raw_value, dict):
        return {}
    normalized: dict[int, list[int]] = {}
    for raw_deck_id, raw_card_ids in raw_value.items():
        try:
            deck_id = int(raw_deck_id)
        except Exception:
            continue
        if deck_id <= 0:
            continue
        card_ids = _clean_card_ids(raw_card_ids)
        normalized[deck_id] = card_ids
    return normalized


def _chunked(values: list[int], chunk_size: int) -> list[list[int]]:
    if chunk_size <= 0:
        return [values]
    return [values[index : index + chunk_size] for index in range(0, len(values), chunk_size)]


def _extra_terms_for_card_ids(existing_terms: Any, card_ids: list[int]) -> list[Any]:
    terms = deepcopy(existing_terms)
    if not isinstance(terms, list):
        terms = []

    use_dict_terms = bool(terms and isinstance(terms[0], dict))
    for chunk in _chunked(card_ids, _MAX_CARDS_PER_TERM):
        if not chunk:
            continue
        search = " or ".join(f"cid:{card_id}" for card_id in chunk)
        if use_dict_terms:
            terms.append({"search": search, "limit": len(chunk), "order": 0})
        else:
            terms.append([search, len(chunk), 0])
    return terms


def _restore_cards_to_filtered_deck(deck_id: int, card_ids: list[int]) -> bool:
    deck = mw.col.decks.get(int(deck_id))
    if not deck or not deck.get("dyn"):
        return False

    cleaned_card_ids = _clean_card_ids(card_ids)
    log_card_safety_event(
        "restore_tracker_restore_to_filtered_deck_before",
        card_ids=cleaned_card_ids,
        deck_id=int(deck_id),
    )
    if not cleaned_card_ids:
        rebuild_filtered_deck(int(deck_id))
        log_card_safety_event(
            "restore_tracker_rebuild_filtered_deck",
            deck_id=int(deck_id),
            details={"reason": "empty_card_restore_list"},
        )
        return True

    original_terms = deepcopy(deck.get("terms"))
    temporary_terms = _extra_terms_for_card_ids(original_terms, cleaned_card_ids)

    try:
        deck["terms"] = temporary_terms
        mw.col.decks.save(deck)
        rebuild_filtered_deck(int(deck_id))
    finally:
        try:
            current_deck = mw.col.decks.get(int(deck_id)) or deck
            current_deck["terms"] = original_terms
            mw.col.decks.save(current_deck)
        except Exception:
            pass

    log_card_safety_event(
        "restore_tracker_restore_to_filtered_deck_after",
        card_ids=cleaned_card_ids,
        deck_id=int(deck_id),
    )
    return True


def _recovery_deck_name(batch: dict[str, Any], source_deck_id: int) -> str:
    created_at = str(batch.get("created_at", "") or "").strip()
    date_part = created_at[:10] if len(created_at) >= 10 else datetime.now().strftime("%Y-%m-%d")
    target_name = str(batch.get("target_deck_name", "") or "").strip()
    if target_name:
        return f"{RECOVERY_DECK_NAME_PREFIX}{date_part}::{target_name}::Source {int(source_deck_id)}"
    return f"{RECOVERY_DECK_NAME_PREFIX}{date_part}::Source {int(source_deck_id)}"


def _restore_cards_to_recovery_deck(
    *,
    batch: dict[str, Any],
    source_deck_id: int,
    card_ids: list[int],
) -> bool:
    cleaned_card_ids = _clean_card_ids(card_ids)
    if not cleaned_card_ids:
        return False
    deck_name = _recovery_deck_name(batch, int(source_deck_id))
    try:
        recovery_deck_id = create_or_update_filtered_deck(
            deck_name,
            search=card_id_search(cleaned_card_ids, exclude_suspended=False),
            limit=len(cleaned_card_ids),
            resched=False,
        )
    except Exception as exc:
        log_card_safety_event(
            "restore_tracker_recovery_deck_failed",
            card_ids=cleaned_card_ids,
            details={
                "missing_source_deck_id": int(source_deck_id),
                "recovery_deck_name": deck_name,
                "error": str(exc),
            },
        )
        return False

    log_card_safety_event(
        "restore_tracker_recovery_deck_created",
        card_ids=cleaned_card_ids,
        deck_id=int(recovery_deck_id),
        deck_name=deck_name,
        details={
            "missing_source_deck_id": int(source_deck_id),
            "target_deck_id": int(batch.get("target_deck_id", 0) or 0),
            "target_deck_name": str(batch.get("target_deck_name", "") or ""),
        },
    )
    return True


def _target_deck_still_exists(batch: dict[str, Any]) -> bool:
    decks = mw.col.decks
    target_deck_id = int(batch.get("target_deck_id", 0) or 0)
    # DeckManager.get() otherwise substitutes Default for a deleted deck.
    if target_deck_id > 0 and decks.get(target_deck_id, default=False):
        return True
    target_name = str(batch.get("target_deck_name", "") or "").strip()
    return bool(target_name and decks.id_for_name(target_name))


def register_restore_batch(
    *,
    target_deck_id: int,
    target_deck_name: str,
    source_filtered_deck_ids: list[int],
    source_filtered_cards: dict[int, list[int]] | None = None,
) -> None:
    if _profile_batches_path is None:
        return
    normalized_source_cards = _normalize_source_filtered_cards(source_filtered_cards or {})
    source_ids = [
        int(deck_id)
        for deck_id in dict.fromkeys(int(deck_id) for deck_id in source_filtered_deck_ids if int(deck_id) > 0)
    ]
    for deck_id in source_ids:
        normalized_source_cards.setdefault(int(deck_id), [])
    source_ids = sorted(normalized_source_cards.keys())
    if not source_ids:
        return

    all_card_ids: list[int] = []
    for card_ids in normalized_source_cards.values():
        all_card_ids.extend(card_ids)
    log_card_safety_event(
        "restore_batch_registered",
        card_ids=all_card_ids,
        deck_id=int(target_deck_id),
        deck_name=str(target_deck_name),
        details={
            "target_deck_id": int(target_deck_id),
            "target_deck_name": str(target_deck_name),
            "source_filtered_deck_ids": source_ids,
            "source_filtered_cards": normalized_source_cards,
        },
    )

    batches = [
        batch
        for batch in _load_batches()
        if int(batch.get("target_deck_id", 0) or 0) != int(target_deck_id)
    ]
    batches.append(
        {
            "created_at": datetime.now().isoformat(timespec="seconds"),
            "source_filtered_cards": {
                str(deck_id): [int(card_id) for card_id in card_ids]
                for deck_id, card_ids in normalized_source_cards.items()
            },
            "source_filtered_deck_ids": source_ids,
            "target_deck_id": int(target_deck_id),
            "target_deck_name": str(target_deck_name),
        }
    )
    _save_batches(batches)
    _ensure_timer_running()


def consume_restore_assignments_for_target_decks(target_deck_ids: list[int]) -> dict[int, int]:
    target_ids = {
        int(deck_id)
        for deck_id in target_deck_ids
        if int(deck_id) > 0
    }
    if not target_ids:
        return {}

    assignments: dict[int, int] = {}
    remaining: list[dict[str, Any]] = []
    for batch in _load_batches():
        target_id = int(batch.get("target_deck_id", 0) or 0)
        if target_id not in target_ids:
            remaining.append(batch)
            continue
        for source_deck_id, card_ids in _normalize_source_filtered_cards(
            batch.get("source_filtered_cards")
        ).items():
            for card_id in card_ids:
                assignments[int(card_id)] = int(source_deck_id)

    _save_batches(remaining)
    if remaining:
        _ensure_timer_running()
    else:
        _stop_timer()
    return assignments


def exclude_restored_cards_for_target_deck(*, target_deck_id: int, card_ids: list[int]) -> None:
    excluded_ids = set(_clean_card_ids(card_ids))
    if not excluded_ids:
        return

    changed = False
    remaining_batches: list[dict[str, Any]] = []
    for batch in _load_batches():
        if int(batch.get("target_deck_id", 0) or 0) != int(target_deck_id):
            remaining_batches.append(batch)
            continue

        source_filtered_cards = _normalize_source_filtered_cards(batch.get("source_filtered_cards"))
        if not source_filtered_cards:
            remaining_batches.append(batch)
            continue

        pruned_cards: dict[int, list[int]] = {}
        for source_deck_id, source_card_ids in source_filtered_cards.items():
            kept_ids = [card_id for card_id in source_card_ids if card_id not in excluded_ids]
            if len(kept_ids) != len(source_card_ids):
                changed = True
            if kept_ids:
                pruned_cards[source_deck_id] = kept_ids

        if not pruned_cards:
            changed = True
            continue

        updated_batch = dict(batch)
        updated_batch["source_filtered_cards"] = {
            str(deck_id): [int(card_id) for card_id in card_ids]
            for deck_id, card_ids in pruned_cards.items()
        }
        updated_batch["source_filtered_deck_ids"] = sorted(pruned_cards.keys())
        remaining_batches.append(updated_batch)

    if not changed:
        return

    _save_batches(remaining_batches)
    if remaining_batches:
        _ensure_timer_running()
    else:
        _stop_timer()


def _restore_batch(batch: dict[str, Any]) -> None:
    restored_any = False
    source_filtered_cards = _normalize_source_filtered_cards(batch.get("source_filtered_cards"))
    if source_filtered_cards:
        for source_deck_id, card_ids in source_filtered_cards.items():
            try:
                if _filtered_deck_exists(source_deck_id):
                    did_restore = _restore_cards_to_filtered_deck(source_deck_id, card_ids)
                else:
                    did_restore = _restore_cards_to_recovery_deck(
                        batch=batch,
                        source_deck_id=source_deck_id,
                        card_ids=card_ids,
                    )
                if did_restore:
                    restored_any = True
            except Exception:
                continue

    for deck_id in batch.get("source_filtered_deck_ids", []) or []:
        try:
            source_deck_id = int(deck_id)
        except Exception:
            continue
        if source_deck_id in source_filtered_cards:
            continue
        if not _filtered_deck_exists(source_deck_id):
            continue
        try:
            rebuild_filtered_deck(source_deck_id)
            restored_any = True
        except Exception:
            continue
    if restored_any:
        mw.reset()


def check_pending_restores() -> None:
    if _profile_batches_path is None or mw.col is None:
        _stop_timer()
        return
    if mw.col.db is None:
        # A full sync temporarily closes the database within the same profile.
        return
    batches = _load_batches()
    if not batches:
        _stop_timer()
        return

    remaining: list[dict[str, Any]] = []
    for batch in batches:
        try:
            exists = _target_deck_still_exists(batch)
        except Exception:
            # Keep the batch pending when a lookup fails.
            exists = True
        if exists:
            remaining.append(batch)
            continue
        _restore_batch(batch)

    if remaining != batches:
        _save_batches(remaining)

    if remaining:
        _ensure_timer_running()
    else:
        _stop_timer()


def _ensure_timer_running() -> None:
    global _restore_timer
    if _restore_timer is None:
        return
    if not _restore_timer.isActive():
        _restore_timer.start()


def _stop_timer() -> None:
    if _restore_timer is not None and _restore_timer.isActive():
        _restore_timer.stop()


def _on_profile_will_close() -> None:
    global _profile_batches_path
    _stop_timer()
    _profile_batches_path = None


def _on_profile_did_open() -> None:
    global _restore_timer, _profile_batches_path
    if mw.col is None or mw.col.db is None:
        return
    _profile_batches_path = Path(mw.pm.profileFolder()) / "anki_pocket_knife_restore_batches.json"
    if _restore_timer is None:
        _restore_timer = QTimer(mw)
        _restore_timer.setInterval(2500)
        _restore_timer.timeout.connect(check_pending_restores)
    _migrate_legacy_batches()
    check_pending_restores()


def install() -> None:
    global _HOOK_REGISTERED
    if _HOOK_REGISTERED:
        return
    gui_hooks.profile_will_close.append(_on_profile_will_close)
    gui_hooks.profile_did_open.append(_on_profile_did_open)
    _HOOK_REGISTERED = True
