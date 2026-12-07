from __future__ import annotations

import importlib.util
from pathlib import Path
import sys
from datetime import date, datetime
import os
import sqlite3
import time
from types import ModuleType, SimpleNamespace


ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = ROOT / "apps" / "anki-pocket-knife" / "due_today_core.py"
DUE_TODAY_PATH = ROOT / "apps" / "anki-pocket-knife" / "due_today.py"


def _load_module():
    spec = importlib.util.spec_from_file_location("due_today_core", MODULE_PATH)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def test_rendered_question_image_detection():
    module = _load_module()
    assert module.rendered_question_has_image("<div>Question<img src='x.png'></div>")
    assert module.rendered_question_has_image("<IMG SRC='x.png' />")
    assert not module.rendered_question_has_image("<div>Text only</div>")


def test_parent_selection_wins_and_expands_to_subdecks():
    module = _load_module()
    names = {
        1: "Medicine",
        2: "Medicine::Cardiology",
        3: "Medicine::Cardiology::ECG",
        4: "Physics",
    }
    assert module.normalize_deck_selection([1, 2, 4], names) == [1, 4]
    assert module.expand_deck_selection([1, 2], names) == [1, 2, 3]


def test_deleted_remembered_decks_are_ignored():
    module = _load_module()
    assert module.normalize_deck_selection([1, 99], {1: "Existing"}) == [1]


def test_scheduler_day_and_labels():
    module = _load_module()
    selected = date(2026, 6, 18)
    assert module.selected_scheduler_day(500, 3) == 497
    assert module.days_ago_for_date(selected, date(2026, 6, 21)) == 3
    assert module.days_ago_for_date(date(2026, 6, 24), date(2026, 6, 21)) == -3
    assert module.selected_scheduler_day(500, -3) == 503
    assert module.deck_date_label(0, date(2026, 6, 21)) == "Today 2026-06-21"
    assert module.deck_date_label(1, date(2026, 6, 20)) == "Yesterday 2026-06-20"
    assert module.deck_date_label(-1, date(2026, 6, 22)) == "Tomorrow 2026-06-22"
    assert module.deck_date_label(3, selected) == "2026-06-18"
    assert module.deck_date_range_label(date(2026, 6, 19), date(2026, 6, 21), date(2026, 6, 21)) == "2026-06-19 to 2026-06-21"
    assert module.deck_date_range_label(date(2026, 6, 21), date(2026, 6, 21), date(2026, 6, 21)) == "Today 2026-06-21"
    assert module.target_deck_names(0, date(2026, 6, 21)) == {
        "audio": "..Due Today 2026-06-21 Audio",
        "visual": "..Due Today 2026-06-21 Visual",
        "combined": "..Due Today 2026-06-21 Combined",
    }
    assert module.target_deck_names_for_range(date(2026, 6, 19), date(2026, 6, 21), date(2026, 6, 21)) == {
        "audio": "..Due 2026-06-19 to 2026-06-21 Audio",
        "visual": "..Due 2026-06-19 to 2026-06-21 Visual",
        "combined": "..Due 2026-06-19 to 2026-06-21 Combined",
    }


def test_relative_date_range_rolls_forward_with_today():
    module = _load_module()
    original_today = date(2026, 6, 21)
    offsets = module.relative_day_offsets(
        date(2026, 6, 15),
        date(2026, 6, 22),
        original_today,
    )
    assert offsets == (-6, 1)
    assert module.date_range_from_relative_offsets(date(2026, 6, 22), *offsets) == (
        date(2026, 6, 16),
        date(2026, 6, 23),
    )


def test_rollover_boundaries_preserve_dst_day_length():
    module = _load_module()
    if not hasattr(time, "tzset"):
        return
    previous_tz = os.environ.get("TZ")
    try:
        os.environ["TZ"] = "America/Chicago"
        time.tzset()
        cutoff = int(time.mktime((2026, 3, 9, 4, 0, 0, 0, 0, -1)))
        start, end = module.rollover_boundaries(cutoff, 0)
        assert end - start == 23 * 60 * 60
        future_start, future_end = module.rollover_boundaries(cutoff, -1)
        assert datetime.fromtimestamp(future_start).date() == date(2026, 3, 9)
        assert datetime.fromtimestamp(future_end).date() == date(2026, 3, 10)
    finally:
        if previous_tz is None:
            os.environ.pop("TZ", None)
        else:
            os.environ["TZ"] = previous_tz
        time.tzset()


def test_added_card_id_bounds_use_anki_card_millisecond_ids():
    module = _load_module()
    assert module.added_card_id_bounds(100, 105) == (100000, 105000)


def test_due_day_added_card_sql_requires_still_new_cards():
    source = DUE_TODAY_PATH.read_text(encoding="utf-8")
    assert "? AND c.type = 0 AND c.queue = 0 AND c.id >= ? AND c.id < ?" in source
    assert "? AND c.queue >= 0 AND c.id >= ? AND c.id < ?" not in source


def test_creation_range_filters_review_learning_and_new_cards_before_applying_cap(monkeypatch):
    today = date(2026, 12, 7)
    scheduler_cutoff = int(datetime(2026, 12, 8, 4).timestamp())
    first = int(datetime(2026, 12, 6, 4).timestamp() * 1000)
    after_last = int(datetime(2026, 12, 7, 4).timestamp() * 1000)

    with sqlite3.connect(":memory:") as db:
        db.execute("CREATE TABLE cards (id INTEGER, did INTEGER, odid INTEGER, due INTEGER, odue INTEGER, queue INTEGER, type INTEGER)")
        db.executemany(
            "INSERT INTO cards VALUES (?, ?, ?, ?, ?, ?, ?)",
            [
                (first - 1, 1, 0, 500, 0, 2, 2),  # Due but too old.
                (first, 1, 0, 500, 0, 2, 2),  # Due at the inclusive creation boundary.
                (first + 1, 9, 1, 0, 500, 3, 3),  # Relearning, currently in another filtered deck.
                (first + 2, 1, 0, 503, 0, 2, 2),  # Creation matches, due date does not.
                (first + 3, 1, 0, 500, 0, -1, 2),  # Suspended.
                (first + 4, 2, 0, 500, 0, 2, 2),  # Different home deck.
                (first + 5, 1, 0, 1, 0, 0, 0),  # Older qualifying new card.
                (after_last - 1, 1, 0, 1, 0, 0, 0),  # Newest qualifying new card.
                (after_last, 1, 0, 1, 0, 0, 0),  # New card outside the creation range.
                (first + 6, 9, 1, 0, 1, 4, 0),  # Still new in a preview filtered deck.
                (first + 7, 1, 0, 1, 0, -2, 0),  # Buried new card.
                (first + 8, 1, 0, 1, 0, -1, 0),  # Suspended new card.
                (first + 9, 2, 0, 1, 0, 0, 0),  # Still new, another home deck.
            ],
        )
        collection = SimpleNamespace(
            db=SimpleNamespace(all=lambda sql, *args: db.execute(sql, args).fetchall()),
            sched=SimpleNamespace(today=500, day_cutoff=scheduler_cutoff),
        )
        package = ModuleType("due_day_test_addon")
        package.__path__ = [str(DUE_TODAY_PATH.parent)]
        monkeypatch.setitem(sys.modules, package.__name__, package)
        for name, attributes in {
            "aqt": {"gui_hooks": SimpleNamespace(), "mw": SimpleNamespace(col=collection)},
            "aqt.qt": dict.fromkeys(
                "QAbstractItemView QCheckBox QComboBox QDialog QDate QDateEdit QHBoxLayout "
                "QLabel QLineEdit QListWidget QListWidgetItem QPushButton QSpinBox QVBoxLayout QWidget Qt".split(),
                object,
            ),
            "aqt.utils": dict.fromkeys(("showInfo", "showWarning")),
            "due_day_test_addon.common": dict.fromkeys(
                "FILTERED_DECK_ORDER_RANDOM build_shared_deck_action_item card_id_search "
                "create_or_update_filtered_deck get_card inject_shared_deck_action_html".split()
            ),
            "due_day_test_addon.restore_tracker": dict.fromkeys(
                ("consume_restore_assignments_for_target_decks", "register_restore_batch")
            ),
            "due_day_test_addon.settings": {"get_setting": lambda key: True, "set_setting": None},
        }.items():
            stub = ModuleType(name)
            vars(stub).update(attributes)
            monkeypatch.setitem(sys.modules, name, stub)
        module = importlib.import_module("due_day_test_addon.due_today")
        monkeypatch.setattr(module, "time", SimpleNamespace(time=lambda: scheduler_cutoff - 1))

        due_start = date(2026, 12, 6)
        created_day = (due_start, due_start)
        results = module.qualifying_card_ids_for_range
        assert set(results([1], due_start, today, include_added_cards=True)) == {
            first - 1, first, first + 1, first + 5, after_last - 1, after_last,
        }
        assert set(results([1], due_start, today, include_added_cards=False, created_range=created_day)) == {
            first, first + 1,
        }
        assert set(results(
            [1], due_start, today, include_added_cards=True, added_cards_limit=1, created_range=created_day,
        )) == {first, first + 1, after_last - 1}
        assert results([1], today, today, include_added_cards=False, created_range=(today, today)) == []
        # Yesterday's new cards are eligible even when only today's due date is selected.
        assert results(
            [1], today, today, include_added_cards=False, created_range=created_day, new_only=True,
        ) == [first + 6, first + 5]
        assert results(
            [1], due_start, due_start, created_range=(today, today), new_only=True,
        ) == [after_last, after_last - 1]
        assert results([1], today, today, new_only=True) == [
            after_last, after_last - 1, first + 6, first + 5,
        ]
        assert results([1], today, today, new_only=True, added_cards_limit=2) == [
            after_last, after_last - 1,
        ]


def test_due_day_date_pickers_allow_future_dates():
    source = DUE_TODAY_PATH.read_text(encoding="utf-8")
    assert "setMaximumDate(today_qdate)" not in source
    assert "selected_date = _today_calendar_date() - timedelta(days=int(days_ago))" in source
    assert 'self.next_button = QPushButton("Next Range")' in source
    assert 'CUSTOM_RELATIVE_PRESET = "custom_relative"' in source
