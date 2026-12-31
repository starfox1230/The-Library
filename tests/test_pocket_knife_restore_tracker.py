"""Run with Anki's Python. Uses only temporary collections and real Qt timers."""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

try:
    from anki.collection import Collection
    from aqt.qt import QCoreApplication, QObject
except ImportError as exc:
    raise unittest.SkipTest("Run with Anki's bundled Python and Qt") from exc


SOURCE = Path(__file__).resolve().parents[1] / "apps/anki-pocket-knife/restore_tracker.py"
BATCH = dict(
    target_deck_id=123,
    target_deck_name="Test",
    source_filtered_deck_ids=[99],
    source_filtered_cards={"99": [42]},
)


class RestoreTrackerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QCoreApplication.instance() or QCoreApplication([])

    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.legacy = self.root / "no_image_restore_batches.json"
        self.mw = QObject()
        self.mw.col = None
        self.mw.pm = SimpleNamespace(profileFolder=lambda: str(self.root / self.mw.pm.name))
        self.hooks = SimpleNamespace(main_window_did_init=[], profile_did_open=[], profile_will_close=[])
        spec = importlib.util.spec_from_file_location("pocket_test.restore_tracker", SOURCE)
        self.tracker = importlib.util.module_from_spec(spec)
        with patch.dict(sys.modules, {
            "aqt": SimpleNamespace(mw=self.mw, gui_hooks=self.hooks),
            "pocket_test.common": SimpleNamespace(
                user_files_dir=lambda: self.root,
                card_id_search=Mock(),
                create_or_update_filtered_deck=Mock(),
                rebuild_filtered_deck=Mock(),
            ),
            "pocket_test.card_safety": SimpleNamespace(log_card_safety_event=Mock()),
        }):
            spec.loader.exec_module(self.tracker)
        self.original_restore = self.tracker._restore_batch
        self.tracker._restore_batch = Mock()
        self.tracker.install()
        self.tracker.install()
        self.addCleanup(self.close_profile)

    def open_profile(self, name):
        self.mw.pm.name = name
        folder = self.root / name
        folder.mkdir(exist_ok=True)
        self.mw.col = Collection(str(folder / "collection.anki2"))
        for hook in self.hooks.profile_did_open:
            hook()

    def close_profile(self):
        if self.mw.col is not None:
            for hook in self.hooks.profile_will_close:
                hook()
            self.mw.col.close()
            self.mw.col = None

    def test_no_collection_does_not_touch_pending_queue(self):
        self.legacy.write_text(json.dumps([BATCH]))
        for hook in self.hooks.main_window_did_init:
            hook()
        self.tracker.check_pending_restores()
        self.tracker._restore_batch.assert_not_called()
        self.assertEqual(json.loads(self.legacy.read_text()), [BATCH])

    def test_switch_and_return_with_pending_batch(self):
        self.assertEqual(len(self.hooks.profile_did_open), 1)
        self.assertEqual(len(self.hooks.profile_will_close), 1)
        self.open_profile("A")
        target = self.mw.col.decks.new_filtered("Test")
        batch = dict(BATCH, target_deck_id=target)
        self.tracker.register_restore_batch(**batch)
        timer = self.tracker._restore_timer
        self.assertTrue(timer.isActive())
        self.close_profile()
        self.assertFalse(timer.isActive())
        self.tracker.check_pending_restores()
        self.open_profile("B")
        self.assertFalse(timer.isActive())
        self.tracker.exclude_restored_cards_for_target_deck(target_deck_id=target, card_ids=[42])
        self.assertEqual(self.tracker.consume_restore_assignments_for_target_decks([target]), {})
        self.close_profile()
        self.open_profile("A")
        self.assertTrue(timer.isActive())
        self.mw.col.decks.remove([target])
        replacement = self.mw.col.decks.new_filtered("Test")
        timer.timeout.emit()
        self.tracker._restore_batch.assert_not_called()
        self.mw.col.decks.remove([replacement])
        timer.timeout.emit()
        self.tracker._restore_batch.assert_called_once()
        self.assertEqual(self.tracker._restore_batch.call_args.args[0]["target_deck_id"], target)
        self.assertFalse(timer.isActive())

    def test_temporary_close_and_failed_lookup_defer_restore(self):
        self.open_profile("A")
        self.tracker.register_restore_batch(**BATCH)
        timer = self.tracker._restore_timer
        col = self.mw.col
        col.close()
        timer.timeout.emit()
        self.assertTrue(timer.isActive())
        col.reopen()
        with patch.object(col.decks, "id_for_name", side_effect=RuntimeError("busy")):
            timer.timeout.emit()
        self.tracker._restore_batch.assert_not_called()
        self.assertTrue(timer.isActive())
        timer.timeout.emit()
        self.tracker._restore_batch.assert_called_once()
        self.assertFalse(timer.isActive())

    def test_reopen_after_target_was_deleted(self):
        self.open_profile("A")
        source = self.mw.col.decks.new_filtered("Source")
        self.tracker.register_restore_batch(
            target_deck_id=123, target_deck_name="Test", source_filtered_deck_ids=[source]
        )
        self.close_profile()
        self.mw.reset = Mock()
        self.tracker._restore_batch = self.original_restore
        self.open_profile("A")
        self.tracker.rebuild_filtered_deck.assert_called_once_with(source)
        self.mw.reset.assert_called_once()
        self.assertFalse(self.tracker._restore_timer.isActive())
        self.assertEqual(self.tracker._load_batches(), [])

    def test_missing_collection_before_close_hook(self):
        self.open_profile("A")
        self.tracker.register_restore_batch(**BATCH)
        timer = self.tracker._restore_timer
        col, self.mw.col = self.mw.col, None
        try:
            self.tracker.check_pending_restores()
            self.assertFalse(timer.isActive())
            self.tracker._restore_batch.assert_not_called()
        finally:
            self.mw.col = col
        self.assertEqual(self.tracker.consume_restore_assignments_for_target_decks([123]), {42: 99})

    def test_legacy_queue_requires_exact_filtered_target(self):
        self.open_profile("A")
        target = self.mw.col.decks.new_filtered("Test")
        self.close_profile()
        matching = dict(BATCH, target_deck_id=target)
        self.legacy.write_text(json.dumps([matching, BATCH]))
        self.open_profile("B")
        self.mw.col.decks.new_filtered("Test")
        self.close_profile()
        self.open_profile("B")
        self.assertFalse(self.tracker._restore_timer.isActive())
        self.close_profile()
        self.assertEqual(json.loads(self.legacy.read_text()), [matching, BATCH])
        self.open_profile("A")
        self.assertEqual(json.loads(self.legacy.read_text()), [BATCH])
        self.assertEqual(self.tracker.consume_restore_assignments_for_target_decks([target]), {42: 99})
        self.tracker._restore_batch.assert_not_called()


if __name__ == '__main__':
    unittest.main()
