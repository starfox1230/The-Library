from __future__ import annotations

from .review_moves import ReviewMoves
from .time_drain_undo import automatic_queue_change, queue_changes_allowed, is_review_undo

from .request_preferences import deck_rules, matches_deck

import json
import platform
import re
import sys
import threading
import time
import traceback
from pathlib import Path
from urllib.parse import unquote
from typing import Any, Optional

from anki.cards import Card
from aqt import gui_hooks, mw
from aqt.reviewer import Reviewer
from aqt.webview import AnkiWebView
from aqt.utils import tooltip
from aqt.qt import QAction, QApplication, QByteArray, QDialog, QEvent, QHBoxLayout, QInputDialog, QKeySequence, QLabel, QMenu, QMessageBox, QObject, QPlainTextEdit, QPushButton, QSizePolicy, Qt, QTimer, QVBoxLayout, QWidget

from .addon_meta import ensure_meta_json
from .anki_flag_colors import get_anki_flag_palette
from .audio_feedback import AudioFeedbackController, native_audio_enabled
from .build_info import BUILD_ID
from .countdown_audio import (
    DEFAULT_COUNTDOWN_AUDIO_ALIGNMENT_MS,
    DEFAULT_COUNTDOWN_AUDIO_ENABLED,
    DEFAULT_COUNTDOWN_AUDIO_FILE,
    DEFAULT_COUNTDOWN_WARNING_SECONDS,
    CountdownCueSchedule,
    next_countdown_cue,
    normalize_countdown_alignment_ms,
    normalize_countdown_warning_seconds,
)
from . import light_theme
from .suggestion_lab import SuggestionLab
from .data_paths import speed_streak_data_root
from .crystal_color_mode import CRYSTAL_COLOR_MODE_CORE, normalize_crystal_color_mode
from .display_mode import (
    DISPLAY_MODE_COMPATIBILITY,
    DISPLAY_MODE_INLINE,
    normalize_display_mode,
)
from .feedback_catalog import (
    AUDIO_TRIMMED_DIRECTORY_NAME,
    DEFAULT_AUDIO_ENABLED,
    DEFAULT_AUDIO_FILE,
    DEFAULT_AUDIO_VOLUME_PERCENT,
    HAPTIC_CONTROLLER_PROFILE_STEAM,
    default_audio_event_files,
    default_audio_event_volumes,
    default_haptic_event_patterns,
    default_haptic_event_patterns_for_profile,
    haptic_pattern_sequences,
    normalize_audio_event_files,
    normalize_audio_event_volumes,
    normalize_audio_volume_percent,
    normalize_haptic_event_patterns,
)
from .game_state import (
    CompanionGameEngine,
    GAMEPLAY_MODE_LEGACY,
    GAMEPLAY_MODE_TIME_BOOST,
    TIMER_POLICY_EXTRA_TIME,
    TIMER_POLICY_NORMAL,
    TIMER_POLICY_NO_TIMEOUT,
    review_entry_allowance_after_state_change,
)
from .haptics import HapticsController
from .review_later import (
    REVIEW_LATER_TODAY_OPEN_MESSAGE,
    build_review_later_today_button_html,
    inject_shared_deck_action_html,
    open_review_later_manager,
    review_later_today_count,
    sync_review_later_membership,
)
from .run_history import (
    RunHistoryTracker,
    SCOREBOARD_LAYOUT_BEST_ONLY,
    SCOREBOARD_LAYOUT_LADDER,
    SCOREBOARD_LIST_BEST,
    SCOREBOARD_LIST_RECENT,
    SCOREBOARD_ORDER_RANKED,
    SCOREBOARD_PURITY_ALL,
    normalize_scoreboard_layout,
    normalize_scoreboard_list_mode,
    normalize_scoreboard_order,
    normalize_scoreboard_purity,
    scoreboard_list_mode_for_layout,
)
from .scoreboard_colors import normalize_scoreboard_colors, resolved_scoreboard_colors
from .render_mode import (
    RENDER_MODE_ULTRA_LOW_RESOURCE,
    RENDER_MODE_WEBGL,
    normalize_render_mode,
)
from .settings_dialog import cleanup_settings_dialog, open_settings_dialog, settings_dialog_is_visible
from .shortcuts import (
    PAUSE_SHORTCUT_MODE_COMBINED,
    PAUSE_SHORTCUT_MODE_SPLIT,
    default_shortcut_bindings,
    normalize_pause_shortcut_mode,
    normalize_shortcut_bindings,
)
from .sphere_mode import SPHERE_MODE_DEFAULT, normalize_sphere_mode
from .stats_dialog import open_stats_dialog
from .stats_store import StatsStore
from .sprint_time import SprintTimeTracker
from .visual_mode import (
    VISUAL_MODE_CRYSTAL_REACTOR,
    VISUAL_MODE_LIGHTWEIGHT_ROWS,
    VISUAL_MODE_NUMBER_ONLY,
    VISUAL_MODE_SINGULARITY,
    VISUAL_MODE_PRISM_GATE,
    VISUAL_MODE_SPHERE,
    normalize_visual_mode,
)
from .visual_colors import (
    normalize_visual_color_palettes,
    palette_for_visual,
)
from .web_assets import WEB_ASSETS


ADDON_PACKAGE = mw.addonManager.addonFromModule(__name__)
ADDON_ROOT = Path(__file__).resolve().parent
ADDON_DISPLAY_NAME = "Speed Streak"
SIDEBAR_EXPANDED_WIDTH = 316
SIDEBAR_COLLAPSED_WIDTH = 16
INLINE_CONTAINER_OBJECT_NAME = "speedStreakInlineContainer"
INLINE_SIDEBAR_OBJECT_NAME = "speedStreakInlineSidebar"
BROWSER_HAPTIC_PATTERN_SEQUENCES = haptic_pattern_sequences()
SYNC_AUDIO_SUPPRESSION_SECONDS = 0.4
WEBVIEW_AUDIO_EVENT_KEYS = {
    "sync",
    "reveal",
    "again",
    "hard",
    "good",
    "easy",
    "skip",
    "reset",
    "timeout",
}
# The reviewer_did_show_answer hook runs before Qt/Chromium is guaranteed to
# have painted the newly revealed answer. Returning from that hook immediately
# prevents panel rendering or audio startup from delaying the card itself.
ANSWER_SHOWN_POST_PAINT_DELAY_MS = 24
ANSWER_SHOWN_PANEL_UPDATE_DELAY_MS = 32
COMPATIBILITY_LAYOUT_VERSION = 3
TIME_DRAIN_FETCH_BATCH_SIZES = (32, 128, 512, 2048, 8192, 32768)
WHATS_NEW_VERSION = "2.10"
def _export_widget_geometry(widget: QWidget) -> str:
    try:
        encoded = widget.saveGeometry().toBase64()
        return bytes(encoded).decode("ascii") if encoded else ""
    except Exception:
        return ""


def _restore_widget_geometry(widget: QWidget, encoded: str) -> bool:
    text = str(encoded or "").strip()
    if not text:
        return False
    try:
        geometry = QByteArray.fromBase64(text.encode("ascii"))
        return bool(geometry) and widget.restoreGeometry(geometry)
    except Exception:
        return False


def _frame_margins(widget: QWidget) -> tuple[int, int, int, int]:
    try:
        geometry = widget.geometry()
        frame = widget.frameGeometry()
        left = max(0, int(geometry.x() - frame.x()))
        top = max(0, int(geometry.y() - frame.y()))
        right = max(0, int(frame.right() - geometry.right()))
        bottom = max(0, int(frame.bottom() - geometry.bottom()))
        return left, top, right, bottom
    except Exception:
        return 0, 0, 0, 0


def _ensure_window_frame_metrics(widget: QWidget) -> None:
    if widget.isVisible():
        return
    try:
        widget.show()
        QApplication.processEvents()
    except Exception:
        return


def _set_window_frame_geometry(widget: QWidget, x: int, y: int, width: int, height: int) -> None:
    left, top, right, bottom = _frame_margins(widget)
    min_width = max(1, int(getattr(widget, "minimumWidth", lambda: 0)() or 0))
    min_height = max(1, int(getattr(widget, "minimumHeight", lambda: 0)() or 0))
    content_width = max(min_width, int(width) - left - right)
    content_height = max(min_height, int(height) - top - bottom)
    widget.setGeometry(int(x) + left, int(y) + top, content_width, content_height)


class WindowGeometryTracker(QObject):
    def __init__(self, widget: QWidget, on_geometry_changed: Any) -> None:
        super().__init__(widget)
        self._widget = widget
        self._on_geometry_changed = on_geometry_changed
        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.timeout.connect(self._emit_geometry_changed)
        widget.installEventFilter(self)

    def eventFilter(self, watched: QObject, event: Any) -> bool:
        if watched is self._widget and event is not None:
            if event.type() in (
                QEvent.Type.Move,
                QEvent.Type.Resize,
                QEvent.Type.WindowStateChange,
            ):
                self._timer.start(200)
        return False

    def _emit_geometry_changed(self) -> None:
        if not self._widget.isMinimized() and callable(self._on_geometry_changed):
            self._on_geometry_changed()


class PausedAnswerKeyBlocker(QObject):
    def __init__(self, owner: "ReviewerOverlayController") -> None:
        super().__init__(mw)
        self._owner = owner

    def eventFilter(self, watched: QObject, event: Any) -> bool:
        if event is None:
            return False
        try:
            event_type = event.type()
        except Exception:
            return False
        if event_type not in (QEvent.Type.KeyPress, QEvent.Type.ShortcutOverride):
            return False
        if not self._owner.should_block_answer_key_while_paused(watched):
            return False
        try:
            key = event.key()
        except Exception:
            return False
        blocked_keys = {
            Qt.Key.Key_Space,
            Qt.Key.Key_Return,
            Qt.Key.Key_Enter,
            Qt.Key.Key_1,
            Qt.Key.Key_2,
            Qt.Key.Key_3,
            Qt.Key.Key_4,
        }
        try:
            blocked = key in blocked_keys or int(key) in {int(blocked_key) for blocked_key in blocked_keys}
        except Exception:
            blocked = key in blocked_keys
        if not blocked:
            return False
        try:
            event.accept()
        except Exception:
            pass
        return True


class FloatingSidebarWindow(QWidget):
    def __init__(self, on_geometry_changed: Any, on_request_review_focus: Any) -> None:
        super().__init__(mw, Qt.WindowType.Window)
        self._on_geometry_changed = on_geometry_changed
        self._on_request_review_focus = on_request_review_focus
        self._geometry_timer = QTimer(self)
        self._geometry_timer.setSingleShot(True)
        self._geometry_timer.timeout.connect(self._emit_geometry_changed)
        self.setWindowTitle(ADDON_DISPLAY_NAME)
        self.setAttribute(Qt.WidgetAttribute.WA_QuitOnClose, False)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating, True)
        self.setWindowFlag(Qt.WindowType.WindowTitleHint, True)
        self.setWindowFlag(Qt.WindowType.WindowSystemMenuHint, True)
        self.setWindowFlag(Qt.WindowType.WindowMinimizeButtonHint, True)
        self.setWindowFlag(Qt.WindowType.WindowMaximizeButtonHint, True)
        self.setWindowFlag(Qt.WindowType.WindowCloseButtonHint, True)
        try:
            self.setWindowFlag(Qt.WindowType.WindowDoesNotAcceptFocus, True)
        except AttributeError:
            pass
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.setMinimumSize(260, 420)
        self.resize(340, 700)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self.web = AnkiWebView(self)
        self.web.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.web.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        layout.addWidget(self.web, 1)
        # Keep the Anki owner for stacking, but give the owned window its
        # own native taskbar entry so users can undo a manual minimize.
        if sys.platform == "win32":
            import ctypes
            from ctypes import wintypes
            user32 = ctypes.WinDLL("user32", use_last_error=True)
            hwnd = wintypes.HWND(int(self.winId()))
            style = user32.GetWindowLongW(hwnd, -20)
            user32.SetWindowLongW(hwnd, -20, (style | 0x40000) & ~0x80)

    def export_geometry(self) -> str:
        return _export_widget_geometry(self)

    def restore_exported_geometry(self, encoded: str) -> bool:
        return _restore_widget_geometry(self, encoded)

    def moveEvent(self, event: Any) -> None:
        super().moveEvent(event)
        self._schedule_geometry_emit()

    def resizeEvent(self, event: Any) -> None:
        super().resizeEvent(event)
        self._schedule_geometry_emit()

    def _schedule_geometry_emit(self) -> None:
        if not self.isMinimized():
            self._geometry_timer.start(200)

    def _emit_geometry_changed(self) -> None:
        if not self.isMinimized() and callable(self._on_geometry_changed):
            self._on_geometry_changed(self.export_geometry())

    def showEvent(self, event: Any) -> None:
        super().showEvent(event)
        self._request_review_focus_soon()

    def focusInEvent(self, event: Any) -> None:
        super().focusInEvent(event)
        self._request_review_focus_soon()

    def mousePressEvent(self, event: Any) -> None:
        super().mousePressEvent(event)
        self._request_review_focus_soon()

    def _request_review_focus_soon(self) -> None:
        if callable(self._on_request_review_focus):
            QTimer.singleShot(0, self._on_request_review_focus)


def _read_web_asset(*parts: str) -> str:
    asset_path = ADDON_ROOT.joinpath(*parts)
    try:
        return asset_path.read_text(encoding="utf-8")
    except FileNotFoundError:
        asset_name = "/".join(parts[-2:]) if len(parts) >= 2 else parts[-1]
        fallback = WEB_ASSETS.get(str(parts[-1]))
        if fallback is not None:
            print(f"{ADDON_DISPLAY_NAME}: using embedded fallback asset for {asset_name}")
            return fallback
        print(f"{ADDON_DISPLAY_NAME}: missing web asset {asset_path}")
        return ""


def _web_asset_exists(*parts: str) -> bool:
    return ADDON_ROOT.joinpath(*parts).exists()


def _web_asset_url(*parts: str) -> str:
    return f"/_addons/{ADDON_PACKAGE}/{'/'.join(parts)}"


def _is_deck_browser_context(context: Any) -> bool:
    if context is getattr(mw, "deckBrowser", None):
        return True
    return getattr(getattr(context, "__class__", None), "__name__", "") == "DeckBrowser"


class ReviewerOverlayController:
    def __init__(self) -> None:
        self.engine = CompanionGameEngine()
        self.haptics = HapticsController()
        self.data_root = speed_streak_data_root(ADDON_ROOT)
        self.lab = SuggestionLab(self.data_root, (ADDON_ROOT / "user_files" / "enable-suggestion-lab").is_file())
        self._trial_previous_sound = {}
        self.moves = ReviewMoves(self.lab)
        self._trial_observed_flag = None
        self._trial_queue_empty = False
        self.audio_feedback = AudioFeedbackController(
            ADDON_ROOT / AUDIO_TRIMMED_DIRECTORY_NAME,
            self.data_root,
        )
        self.stats_store = StatsStore(self.data_root)
        self.sprint_tracker = SprintTimeTracker(self.data_root)
        self.run_history = RunHistoryTracker(self.stats_store)
        self.scoreboard_layout = SCOREBOARD_LAYOUT_BEST_ONLY
        self.scoreboard_list_mode = SCOREBOARD_LIST_BEST
        self.scoreboard_order = SCOREBOARD_ORDER_RANKED
        self.scoreboard_purity = SCOREBOARD_PURITY_ALL
        self.scoreboard_celebration_enabled = True
        self.scoreboard_show_best_label = True
        self.scoreboard_text_size = 100
        self.sprint_enabled = False
        self.sprint_record_mode = "today"
        self.sprint_show_record = True
        self.sprint_show_prior = False
        self.sprint_show_title = False
        self.sprint_text_size = 100
        self.sprint_show_record_label = False
        self.sprint_tracker.set_undo_allowed(True)
        self.sprint_tracker.reset()
        self.scoreboard_colors: dict[str, str] = {}
        self._scoreboard_color_preview: dict[str, str] | None = None
        self.display_mode = DISPLAY_MODE_INLINE
        self.inline_side = "left"
        self.side_panel_enabled = True
        self.visual_mode = VISUAL_MODE_SPHERE
        self.sphere_mode = SPHERE_MODE_DEFAULT
        self.render_mode = RENDER_MODE_WEBGL
        self.crystal_rotation_enabled = True
        self.crystal_color_mode = CRYSTAL_COLOR_MODE_CORE
        self.visual_color_palettes: dict[str, dict[str, str]] = {}
        self._last_nonce_sent = -1
        self._wrapped = False
        self._timer = None
        self._sidebar_container = None
        self._floating_window: Optional[FloatingSidebarWindow] = None
        self._floating_geometry = ""
        self._compatibility_main_geometry = ""
        self._window_position_presets: list[dict[str, str]] = []
        self._window_position_default_preset_id = ""
        self._pre_compatibility_main_geometry = ""
        self._compatibility_review_layout_active = False
        self._geometry_persistence_suspended = False
        self._menu: Optional[QMenu] = None
        self._settings_action: Optional[QAction] = None
        self._review_later_action: Optional[QAction] = None
        self._whats_new_action: Optional[QAction] = None
        self._mac_haptics_diagnostics_action: Optional[QAction] = None
        self._whats_new_seen_version = ""
        self._whats_new_prompt_scheduled = False
        self._whats_new_prompt_open = False
        self._sidebar_web = None
        self._last_inline_sidebar_web = None
        self._last_inline_sidebar_hidden: Optional[bool] = None
        self._review_web = None
        self._auto_paused_for_non_review = False
        self._review_entry_free_card_pending = True
        self._sprint_free_question_card_id = ""
        self._sprint_time_drain_end_phase = False
        self._last_reviewer_signature = ""
        self._recorded_review_event_ids: list[int] = []
        self._pending_review_undo_snapshot = None
        self._pending_review_card_id = 0
        self._undo_action_guarded = False
        self._display_mode_prompt_pending = False
        self._display_mode_prompt_scheduled = False
        self._display_mode_prompt_open = False
        self._pending_review_later_sync: Optional[dict[str, int]] = None
        self._last_reduced_live_update_bucket: Optional[int] = None
        self._pause_overview_start_ms = 0
        self._card_timer_bootstrap = self._build_card_timer_bootstrap()
        self._audio_feedback_bootstrap = _read_web_asset("web", "audio_feedback.js")
        self._sidebar_background = self._default_sidebar_background()
        self._last_audio_feedback_started_at = 0.0
        self._last_audio_feedback_event = ""
        self._pending_answer_feedback_event = ""
        self.shortcut_bindings = default_shortcut_bindings()
        self.pause_shortcut_mode = PAUSE_SHORTCUT_MODE_COMBINED
        self.block_answer_keys_while_paused = False
        self.developer_mode_enabled = False
        self._developer_mode_previous_settings: dict[str, Any] = {}
        self._paused_answer_key_blocker = PausedAnswerKeyBlocker(self)
        self._answer_key_blocker_web: Optional[AnkiWebView] = None
        self._answer_key_blocker_app_installed = False
        self._last_timer_display_signature = ""
        self._last_timer_display_remaining_ms = -1
        self._last_timer_display_anchor_ms = 0
        self._boost_shortcut_healthy = False
        self._boost_shortcut_claim_count = 0
        self._boost_shortcut_last_key = ""
        self._non_review_surface_applied = False
        self._deferred_time_drain_card_ids: list[int] = []
        self._pause_overview_visible = False
        self.resume_run_after_restart_enabled = False
        self.review_later_today_deck_button_enabled = False
        self.special_timing_anking_mode = TIMER_POLICY_NORMAL
        self.special_timing_anking_question_extra_ms = 0
        self.special_timing_anking_answer_extra_ms = 15_000
        self.special_timing_typed_mode = TIMER_POLICY_NORMAL
        self.special_timing_typed_question_extra_ms = 15_000
        self.special_timing_typed_answer_extra_ms = 0
        self.special_timing_tag = ""
        self.special_timing_tag_mode = TIMER_POLICY_NORMAL
        self.special_timing_tag_question_extra_ms = 15_000
        self.special_timing_tag_answer_extra_ms = 15_000
        self.special_timer_rules: dict[str, Any] = {
            "anking_one_by_one": {},
            "typed_answer": {},
            "time_drain_flag": {},
            "note_types_enabled": False,
            "note_types": [],
            "tags_enabled": False,
            "tags": [],
        }
        self._deck_browser_refresh_pending = False
        self._persist_settings_timer = QTimer(mw)
        self._persist_settings_timer.setSingleShot(True)
        self._persist_settings_timer.timeout.connect(self._flush_scheduled_persisted_settings_save)
        self._countdown_cue_timer = QTimer(mw)
        self._countdown_cue_timer.setSingleShot(True)
        try:
            self._countdown_cue_timer.setTimerType(Qt.TimerType.PreciseTimer)
        except Exception:
            pass
        self._countdown_cue_timer.timeout.connect(self._on_countdown_cue_due)
        self._countdown_cue_pending: tuple[str, CountdownCueSchedule, int] | None = None
        self._countdown_cue_phase_key = ""
        self._countdown_cue_fired_seconds: set[int] = set()
        self._countdown_warning_cycle_active = False
        self._last_saved_config_signature = ""
        self._main_window_geometry_tracker = WindowGeometryTracker(mw, self._on_main_window_geometry_changed)
        self._load_persisted_settings()
        self.apply_suggestion_trials()

    def install(self) -> None:
        self._install_reviewer_queue_wrapper()
        self._install_reviewer_answer_guard_wrapper()
        self._register_web_exports()
        self._install_menu()
        gui_hooks.webview_did_receive_js_message.append(self.on_js_message)
        gui_hooks.webview_will_set_content.append(self.on_webview_will_set_content)
        deck_browser_hook = getattr(gui_hooks, "deck_browser_will_render_content", None)
        if deck_browser_hook is not None:
            deck_browser_hook.append(self.on_deck_browser_will_render_content)
        gui_hooks.reviewer_did_show_question.append(self.on_reviewer_did_show_question)
        gui_hooks.reviewer_did_show_answer.append(self.on_reviewer_did_show_answer)
        gui_hooks.reviewer_will_answer_card.append(self.on_reviewer_will_answer_card)
        gui_hooks.reviewer_did_answer_card.append(self.on_reviewer_did_answer_card)
        gui_hooks.reviewer_will_bury_card.append(self.on_reviewer_will_bury_card)
        gui_hooks.reviewer_will_bury_note.append(self.on_reviewer_will_bury_note)
        gui_hooks.state_did_undo.append(self.on_state_did_undo)
        if self.lab.authorized:
            gui_hooks.operation_did_execute.append(self._trial_flag_operation)
        gui_hooks.state_shortcuts_will_change.append(self.on_state_shortcuts_will_change)
        state_did_change_hook = getattr(gui_hooks, "state_did_change", None)
        if state_did_change_hook is not None:
            state_did_change_hook.append(self.on_state_did_change)
        profile_will_close_hook = getattr(gui_hooks, "profile_will_close", None)
        if profile_will_close_hook is not None:
            profile_will_close_hook.append(self.on_profile_will_close)
            profile_will_close_hook.append(cleanup_settings_dialog)
        profile_did_open_hook = getattr(gui_hooks, "profile_did_open", None)
        if profile_did_open_hook is not None:
            profile_did_open_hook.append(self.on_profile_did_open)
        # Normal add-on loading happens before this hook fires, but calling the
        # idempotent rebind once also covers reload/debug installs performed
        # after a profile is already open.
        self.on_profile_did_open()
        self._start_timer()
        self._install_paused_answer_key_blocker()
        self._sync_paused_answer_key_blocker()
        self._sync_no_undo_guard()
        self._schedule_whats_new_if_needed()

    def _install_reviewer_queue_wrapper(self) -> None:
        if self._wrapped:
            return
        original = getattr(Reviewer, "_get_next_v3_card", None)
        if not callable(original) or getattr(original, "__speed_streak_time_drain_wrapper__", False):
            self._wrapped = True
            return

        def wrapped(reviewer: Reviewer) -> None:
            active_controller = controller
            if active_controller is None:
                original(reviewer)
                return
            active_controller._get_next_v3_card_with_time_drain_reordering(reviewer, original)
            active_controller._trial_queue_empty = getattr(reviewer, "card", None) is None

        setattr(wrapped, "__speed_streak_time_drain_wrapper__", True)
        Reviewer._get_next_v3_card = wrapped
        self._wrapped = True

    def _install_reviewer_answer_guard_wrapper(self) -> None:
        show_answer = getattr(Reviewer, "_showAnswer", None)
        if callable(show_answer) and not getattr(show_answer, "__speed_streak_pause_guard_wrapper__", False):
            def guarded_show_answer(reviewer: Reviewer, *args: Any, **kwargs: Any) -> Any:
                active_controller = controller
                if active_controller is not None and active_controller.should_block_answer_key_while_paused():
                    active_controller._push_bottom_bar_pause_guard()
                    return None
                return show_answer(reviewer, *args, **kwargs)

            setattr(guarded_show_answer, "__speed_streak_pause_guard_wrapper__", True)
            Reviewer._showAnswer = guarded_show_answer

        answer_card = getattr(Reviewer, "_answerCard", None)
        if callable(answer_card) and not getattr(answer_card, "__speed_streak_pause_guard_wrapper__", False):
            def guarded_answer_card(reviewer: Reviewer, *args: Any, **kwargs: Any) -> Any:
                active_controller = controller
                if active_controller is not None and active_controller.should_block_answer_key_while_paused():
                    active_controller._push_bottom_bar_pause_guard()
                    return None
                return answer_card(reviewer, *args, **kwargs)

            setattr(guarded_answer_card, "__speed_streak_pause_guard_wrapper__", True)
            Reviewer._answerCard = guarded_answer_card

    def _get_next_v3_card_with_time_drain_reordering(self, reviewer: Reviewer, original: Any) -> None:
        # Undo must be allowed to present restored cards without re-burying
        # them. Redo remains available until the next deliberate collection edit.
        if not queue_changes_allowed(getattr(mw, "col", None)):
            original(reviewer)
            return

        if not self._time_drain_review_last_enabled():
            if self._sprint_time_drain_end_phase and self.sprint_enabled:
                self.sprint_tracker.reset()
            self._sprint_time_drain_end_phase = False
            self._restore_deferred_time_drain_cards()
            original(reviewer)
            return

        for _attempt in range(512):
            if not self._defer_top_time_drain_card_if_needed(reviewer):
                break

        original(reviewer)

    def _time_drain_review_last_enabled(self) -> bool:
        state = self.engine.state
        return not self._time_drain_timer_override_enabled() and bool(
            getattr(state, "time_drain_review_last", False)
        ) and int(
            getattr(state, "time_drain_flag", 0) or 0
        ) > 0

    def _time_drain_timer_override_enabled(self) -> bool:
        rule = dict(self.special_timer_rules.get("time_drain_flag", {}) or {})
        return bool(rule.get("enabled", False)) and int(
            getattr(self.engine.state, "time_drain_flag", 0) or 0
        ) > 0

    def _defer_top_time_drain_card_if_needed(self, reviewer: Reviewer) -> bool:
        if not self._time_drain_review_last_enabled():
            return False

        state = self.engine.state
        time_drain_flag = int(getattr(state, "time_drain_flag", 0) or 0)
        scheduler = getattr(getattr(getattr(reviewer, "mw", None), "col", None), "sched", None)
        get_queued_cards = getattr(scheduler, "get_queued_cards", None)
        bury_cards = getattr(scheduler, "bury_cards", None)
        if not callable(get_queued_cards) or not callable(bury_cards):
            return False

        for fetch_limit in TIME_DRAIN_FETCH_BATCH_SIZES:
            output = get_queued_cards(fetch_limit=fetch_limit)
            cards = list(getattr(output, "cards", []))
            if not cards:
                return self._restore_deferred_time_drain_cards()
            if self._flag_for_queued_card(reviewer, cards[0]) != time_drain_flag:
                return False
            first_non_time_drain_index = next(
                (
                    index
                    for index, queued_card in enumerate(cards)
                    if self._flag_for_queued_card(reviewer, queued_card) != time_drain_flag
                ),
                None,
            )
            if first_non_time_drain_index is None:
                if len(cards) < fetch_limit:
                    if self.sprint_enabled:
                        self._sprint_time_drain_end_phase = True
                        self.sprint_tracker.finish_for_time_drain_review()
                    return False
                continue
            if first_non_time_drain_index == 0:
                return False
            return self._bury_queued_time_drain_card(bury_cards, cards[0])
        return False

    def _queued_card_id(self, queued_card: Any) -> int:
        backend_card = getattr(queued_card, "card", None)
        if backend_card is None:
            return 0
        try:
            return int(getattr(backend_card, "id", 0) or 0)
        except Exception:
            return 0

    def _bury_queued_time_drain_card(self, bury_cards: Any, queued_card: Any) -> bool:
        card_id = self._queued_card_id(queued_card)
        if card_id <= 0:
            return False
        with automatic_queue_change(getattr(mw, "col", None)) as allowed:
            if not allowed:
                return False
            try:
                bury_cards([card_id], manual=False)
            except TypeError:
                try:
                    bury_cards([card_id])
                except Exception:
                    return False
            except Exception:
                return False
            self._remember_deferred_time_drain_card(card_id)
            return True

    def _remember_deferred_time_drain_card(self, card_id: int) -> None:
        if int(card_id or 0) <= 0:
            return
        target_id = int(card_id)
        self._deferred_time_drain_card_ids = [
            existing_id
            for existing_id in self._deferred_time_drain_card_ids
            if int(existing_id or 0) != target_id
        ]
        self._deferred_time_drain_card_ids.append(target_id)

    def _restore_deferred_time_drain_cards(self) -> bool:
        if not self._deferred_time_drain_card_ids:
            return False
        if not queue_changes_allowed(getattr(mw, "col", None)):
            return False
        scheduler = getattr(getattr(mw, "col", None), "sched", None)
        unbury_cards = getattr(scheduler, "unbury_cards", None)
        if not callable(unbury_cards):
            return False

        deferred_ids = [
            int(card_id)
            for card_id in dict.fromkeys(int(card_id or 0) for card_id in self._deferred_time_drain_card_ids)
            if int(card_id) > 0
        ]
        self._deferred_time_drain_card_ids = []
        restored = False
        for card_id in deferred_ids:
            try:
                # Undo may already have restored this card. Never unbury a
                # card subsequently buried manually or suspended by the user.
                if mw.col.get_card(card_id).queue != -2:
                    continue
                with automatic_queue_change(mw.col) as allowed:
                    if not allowed:
                        self._remember_deferred_time_drain_card(card_id)
                        continue
                    unbury_cards([card_id])
                    restored = True
            except Exception:
                continue
        return restored

    def _flag_for_queued_card(self, reviewer: Reviewer, queued_card: Any) -> int:
        backend_card = getattr(queued_card, "card", None)
        if backend_card is None:
            return 0
        try:
            probe_card = Card(reviewer.mw.col, backend_card=backend_card)
        except TypeError:
            try:
                probe_card = Card(reviewer.mw.col)
                probe_card._load_from_backend_card(backend_card)
            except Exception:
                return 0
        except Exception:
            return 0
        return self._flag_for_card(probe_card)

    def available_audio_feedback_files(self) -> list[str]:
        return self.audio_feedback.available_files()

    def available_audio_feedback_options(self) -> list[tuple[str, str]]:
        return [(option.label, option.key) for option in self.audio_feedback.available_options()]

    def available_audio_feedback_groups(self, query: str = "") -> list[tuple[str, list[tuple[str, str]]]]:
        return [
            (category, [(option.file_label, option.key) for option in options])
            for category, options in self.audio_feedback.grouped_options(query)
        ]

    def normalize_audio_feedback_file(self, file_name: str) -> str:
        return self.audio_feedback.normalize_file(file_name)

    def audio_feedback_label(self, file_name: str) -> str:
        return self.audio_feedback.display_label(file_name)

    def audio_feedback_path(self, file_name: str) -> str:
        path = self.audio_feedback.resolve_path(file_name)
        return str(path.resolve()) if path is not None else ""

    def import_audio_feedback_file(self, source_path: str) -> str:
        return self.audio_feedback.import_file(source_path)

    def preview_audio_feedback(
        self,
        file_name: str,
        volume_percent: int = DEFAULT_AUDIO_VOLUME_PERCENT,
    ) -> bool:
        normalized = self.audio_feedback.normalize_file(file_name)
        path = self.audio_feedback.resolve_path(normalized)
        # Qt's Windows MP3 decoder honors per-cue volume, but restarting a
        # short compressed clip can produce a small stutter at the beginning.
        # The review web player is already the proven runtime path for rating
        # MP3s, so use that same smooth, volume-controlled path in the sampler.
        if path is not None and (not native_audio_enabled() or path.suffix.lower() != ".wav"):
            if self._play_review_web_audio_feedback(
                normalized,
                interrupt=True,
                volume_percent=volume_percent,
            ):
                return True
        return self.audio_feedback.play(normalized, volume_percent=volume_percent)

    def preview_native_audio_diagnostic(
        self,
        file_name: str,
        volume_percent: int = DEFAULT_AUDIO_VOLUME_PERCENT,
    ) -> bool:
        if not native_audio_enabled():
            return self.audio_feedback.play_native_test(file_name, volume_percent)
        # Test the user's actual selection. WAV keeps the persistent
        # QSoundEffect fast path; compressed formats exercise Qt's native
        # decoder rather than being silently replaced by a default WAV.
        return self.audio_feedback.play(
            self.audio_feedback.normalize_file(file_name),
            volume_percent=volume_percent,
        )

    def preview_compatibility_audio_diagnostic(
        self,
        file_name: str,
        volume_percent: int = DEFAULT_AUDIO_VOLUME_PERCENT,
    ) -> bool:
        return self._play_review_web_audio_feedback(
            self.audio_feedback.normalize_file(file_name),
            interrupt=True,
            volume_percent=volume_percent,
        )

    def audio_diagnostic_report(
        self,
        event_key: str,
        file_name: str,
        volume_percent: int,
        hearing_result: str,
    ) -> str:
        snapshot = self.audio_feedback.diagnostic_snapshot(file_name)
        try:
            from anki import version as anki_version
        except Exception:
            anki_version = "unavailable"
        try:
            from aqt.qt import qVersion

            qt_version = qVersion()
        except Exception:
            qt_version = "unavailable"
        rows = [
            "Speed Streak audio diagnostic v1",
            f"Speed Streak: {WHATS_NEW_VERSION}",
            f"Build: {BUILD_ID}",
            f"Audio policy: {'native-and-browser' if native_audio_enabled() else 'browser-only (macOS)'}",
            f"Operating system: {platform.platform()}",
            f"Anki: {anki_version}",
            f"Qt: {qt_version}",
            f"Anki state: {getattr(mw, 'state', '') or 'unknown'}",
            f"Browser audio available: {bool(self._audio_feedback_web())}",
            f"Event: {event_key}",
            f"Selected file: {snapshot.get('file', '')}",
            f"Extension: {snapshot.get('extension', '')}",
            f"File exists: {snapshot.get('exists', False)}",
            f"File size: {snapshot.get('sizeBytes', 0)} bytes",
            f"Selected volume: {normalize_audio_volume_percent(volume_percent)}%",
            f"Audio device: {snapshot.get('audioDevice', '') or 'unavailable'}",
            f"Native status: {snapshot.get('nativeStatus', 'unavailable')}",
            f"Native loaded: {snapshot.get('nativeLoaded', 'unavailable')}",
            f"Native playing: {snapshot.get('nativePlaying', 'unavailable')}",
            f"Native linear volume: {snapshot.get('nativeLinearVolume', 'unavailable')}",
            f"Last backend: {snapshot.get('lastBackend', 'none')}",
            f"Last result: {snapshot.get('lastResult', 'not-played')}",
            f"User heard: {hearing_result or 'not answered'}",
        ]
        return "\n".join(rows)

    def preview_audio_feedback_from(
        self,
        file_name: str,
        position_ms: int,
        volume_percent: int = DEFAULT_AUDIO_VOLUME_PERCENT,
    ) -> bool:
        normalized = self.audio_feedback.normalize_file(file_name)
        path = self.audio_feedback.resolve_path(normalized)
        if path is not None and (not native_audio_enabled() or path.suffix.lower() != ".wav"):
            if self._play_review_web_audio_feedback(
                normalized,
                interrupt=True,
                volume_percent=volume_percent,
                channel="alignment",
                position_ms=position_ms,
            ):
                return True
        return self.audio_feedback.play_from_position(normalized, position_ms, volume_percent)

    def prepare_countdown_audio_preview(
        self,
        file_name: str,
        volume_percent: int = DEFAULT_AUDIO_VOLUME_PERCENT,
    ) -> bool:
        normalized = self.audio_feedback.normalize_file(file_name)
        path = self.audio_feedback.resolve_path(normalized)
        if path is not None and (not native_audio_enabled() or path.suffix.lower() != ".wav"):
            return self._prepare_web_audio_feedback(normalized)
        return self.audio_feedback.prepare_timed(normalized, volume_percent)

    def countdown_audio_preview_ready(self, file_name: str) -> bool:
        normalized = self.audio_feedback.normalize_file(file_name)
        path = self.audio_feedback.resolve_path(normalized)
        if path is not None and (not native_audio_enabled() or path.suffix.lower() != ".wav"):
            return self._prepare_web_audio_feedback(normalized)
        return self.audio_feedback.timed_ready(normalized)

    def preview_countdown_audio(
        self,
        file_name: str,
        volume_percent: int = DEFAULT_AUDIO_VOLUME_PERCENT,
    ) -> bool:
        normalized = self.audio_feedback.normalize_file(file_name)
        path = self.audio_feedback.resolve_path(normalized)
        if path is not None and (not native_audio_enabled() or path.suffix.lower() != ".wav"):
            if self._play_review_web_audio_feedback(
                normalized,
                interrupt=True,
                volume_percent=volume_percent,
                channel="countdown",
            ):
                return True
        return self.audio_feedback.play_timed(normalized, volume_percent)

    def preview_scoreboard_colors(self, colors: dict[str, str]) -> None:
        self._scoreboard_color_preview = normalize_scoreboard_colors(colors)
        self._push_state(only_if_changed=False)

    def save_scoreboard_colors(self, colors: dict[str, str]) -> None:
        self.scoreboard_colors = normalize_scoreboard_colors(colors)
        self._scoreboard_color_preview = None
        self._save_persisted_settings()
        self._push_state(only_if_changed=False)

    def cancel_scoreboard_color_preview(self) -> None:
        if self._scoreboard_color_preview is None:
            return
        self._scoreboard_color_preview = None
        self._push_state(only_if_changed=False)

    def preview_haptic_pattern(self, pattern_key: str) -> bool:
        if self.haptics.preview_pattern(pattern_key):
            return True
        sequence = BROWSER_HAPTIC_PATTERN_SEQUENCES.get(str(pattern_key or ""), [])
        if not sequence or self._sidebar_web is None:
            return False
        try:
            self._sidebar_web.eval(
                "window.SpeedStreak && window.SpeedStreak.previewHaptics"
                f" && window.SpeedStreak.previewHaptics({json.dumps(sequence)});"
            )
            return True
        except Exception:
            return False

    def haptics_diagnostics_summary(self) -> str:
        diagnostics = self.haptics.diagnostics
        backend = str(diagnostics.get("backend") or self.haptics.backend_name)
        if backend == "native-macos-gamecontroller":
            count = int(diagnostics.get("hapticControllerCount", 0) or 0)
            return f"Backend: native macOS GameController ({count} haptics-capable controller{'s' if count != 1 else ''})."
        if backend == "browser-fallback-native-monitoring":
            controller_count = int(diagnostics.get("controllerCount", 0) or 0)
            if controller_count:
                return "Backend: browser fallback. Apple sees a controller, but it did not expose native haptics."
            return "Backend: browser fallback. The native macOS helper is ready and waiting for a compatible controller."
        if backend == "browser-fallback-native-unavailable":
            detail = str(diagnostics.get("lastError") or "No native haptics-capable controller is currently available.")
            return f"Backend: browser fallback. {detail}"
        if backend == "native-windows-xinput":
            return "Backend: native Windows XInput."
        if backend == "native-steam-input":
            return "Backend: native Steam Input."
        return "Backend: embedded-browser gamepad fallback; rumble support depends on this Anki build and controller."

    def current_shortcut_bindings(self) -> dict[str, str]:
        return dict(normalize_shortcut_bindings(self.shortcut_bindings))

    def shortcut_label(self, shortcut_key: str) -> str:
        return self.current_shortcut_bindings().get(shortcut_key, default_shortcut_bindings().get(shortcut_key, ""))

    def pause_shortcut_display(self) -> str:
        return self.shortcut_label("pause")

    def unpause_shortcut_display(self) -> str:
        return self.shortcut_label("unpause")

    def should_block_answer_key_while_paused(self, event_target: QObject | None = None) -> bool:
        active = (
            bool(self.block_answer_keys_while_paused)
            and getattr(mw, "state", "") == "review"
            and bool(getattr(self.engine.state, "paused", False))
        )
        if not active or event_target is None:
            return active
        return self._is_review_key_block_context(event_target)

    def _is_review_key_block_context(self, event_target: QObject) -> bool:
        try:
            active_window = QApplication.activeWindow()
        except Exception:
            active_window = None
        if active_window is not None and active_window is not mw:
            return False

        reviewer = getattr(mw, "reviewer", None)
        review_web = self._review_web or getattr(reviewer, "web", None)
        bottom_web = getattr(getattr(reviewer, "bottom", None), "web", None)
        if self._object_is_or_belongs_to(event_target, review_web):
            return True
        if self._object_is_or_belongs_to(event_target, bottom_web):
            return True

        try:
            focus_widget = QApplication.focusWidget()
        except Exception:
            focus_widget = None
        if focus_widget is not None:
            return (
                self._object_is_or_belongs_to(focus_widget, review_web)
                or self._object_is_or_belongs_to(focus_widget, bottom_web)
            )

        return event_target is mw

    def _object_is_or_belongs_to(self, child: QObject | None, parent: QObject | None) -> bool:
        if child is None or parent is None:
            return False
        current = child
        while current is not None:
            if current is parent:
                return True
            try:
                current = current.parent()
            except Exception:
                return False
        if isinstance(child, QWidget) and isinstance(parent, QWidget):
            widget = child
            while widget is not None:
                if widget is parent:
                    return True
                widget = widget.parentWidget()
        return False

    def _install_paused_answer_key_blocker(self) -> None:
        if self._answer_key_blocker_app_installed:
            return
        try:
            mw.app.installEventFilter(self._paused_answer_key_blocker)
            self._answer_key_blocker_app_installed = True
        except Exception:
            pass

    def _sync_paused_answer_key_blocker(self) -> None:
        review_web = self._review_web or getattr(getattr(mw, "reviewer", None), "web", None)
        if review_web is self._answer_key_blocker_web:
            return
        if self._answer_key_blocker_web is not None:
            try:
                self._answer_key_blocker_web.removeEventFilter(self._paused_answer_key_blocker)
            except Exception:
                pass
        self._answer_key_blocker_web = review_web
        if review_web is not None:
            try:
                review_web.installEventFilter(self._paused_answer_key_blocker)
            except Exception:
                self._answer_key_blocker_web = None

    def _push_bottom_bar_pause_guard(self) -> None:
        reviewer = getattr(mw, "reviewer", None)
        bottom_web = getattr(getattr(reviewer, "bottom", None), "web", None)
        if bottom_web is None:
            return
        active = bool(self.should_block_answer_key_while_paused())
        try:
            bottom_web.eval(
                f"""
                (() => {{
                  const active = {json.dumps(active)};
                  const root = document.documentElement;
                  if (root) {{
                    root.dataset.speedStreakPauseGuard = active ? "1" : "0";
                  }}
                  if (!document.getElementById("speed-streak-pause-guard-style")) {{
                    const style = document.createElement("style");
                    style.id = "speed-streak-pause-guard-style";
                    style.textContent = `
                      html[data-speed-streak-pause-guard="1"] #ansbut,
                      html[data-speed-streak-pause-guard="1"] button[data-ease] {{
                        pointer-events: none !important;
                        opacity: 0.45 !important;
                        filter: grayscale(0.35) !important;
                      }}
                    `;
                    document.head.appendChild(style);
                  }}
                  if (!window.__speedStreakPauseGuardInstalled) {{
                    window.__speedStreakPauseGuardInstalled = true;
                    const blockedSelector = "#ansbut, button[data-ease]";
                    const blockIfNeeded = (event) => {{
                      if (document.documentElement.dataset.speedStreakPauseGuard !== "1") {{
                        return;
                      }}
                      const target = event.target && event.target.closest ? event.target.closest(blockedSelector) : null;
                      const activeElement = document.activeElement && document.activeElement.matches && document.activeElement.matches(blockedSelector)
                        ? document.activeElement
                        : null;
                      if (!target && !activeElement) {{
                        return;
                      }}
                      event.preventDefault();
                      event.stopImmediatePropagation();
                    }};
                    ["click", "mousedown", "mouseup", "keydown", "keyup"].forEach((eventName) => {{
                      document.addEventListener(eventName, blockIfNeeded, true);
                    }});
                  }}
                }})()
                """
            )
        except Exception:
            pass

    def _normalize_feedback_preferences(self) -> None:
        state = self.engine.state
        state.audio_event_files = self.audio_feedback.normalize_event_files(
            state.audio_event_files,
            legacy_file=state.selected_audio_file,
        )
        state.audio_event_volumes = normalize_audio_event_volumes(state.audio_event_volumes)
        state.selected_audio_file = self._preferred_audio_file(state.audio_event_files)
        state.countdown_audio_file = self.audio_feedback.normalize_file(
            state.countdown_audio_file or DEFAULT_COUNTDOWN_AUDIO_FILE
        )
        selected_event_files = list(state.audio_event_files.values())
        native_event_files: list[str] = []
        for selected in selected_event_files:
            path = self.audio_feedback.resolve_path(selected)
            if path is not None and (not native_audio_enabled() or path.suffix.lower() != ".wav"):
                self._prepare_web_audio_feedback(selected)
            else:
                native_event_files.append(selected)
        self.audio_feedback.prepare_files(native_event_files)
        if state.countdown_audio_file:
            countdown_path = self.audio_feedback.resolve_path(state.countdown_audio_file)
            if countdown_path is not None and (not native_audio_enabled() or countdown_path.suffix.lower() != ".wav"):
                self._prepare_web_audio_feedback(state.countdown_audio_file)
            else:
                self.audio_feedback.prepare_timed(
                    state.countdown_audio_file,
                    state.countdown_audio_volume,
                )
        files_to_warm = list(native_event_files)
        if state.audio_enabled or state.countdown_audio_enabled:
            self.audio_feedback.warm_up(files_to_warm)
        state.haptic_event_patterns = normalize_haptic_event_patterns(state.haptic_event_patterns)

    def _preferred_audio_file(self, audio_event_files: dict[str, str] | None) -> str:
        for file_name in dict(audio_event_files or {}).values():
            normalized = self.audio_feedback.normalize_file(file_name)
            if normalized:
                return normalized
        return self.audio_feedback.default_file()

    def _audio_file_for_event(self, event_key: str) -> str:
        audio_event_files = dict(self.engine.state.audio_event_files or {})
        defaults = default_audio_event_files()
        selected = self.audio_feedback.normalize_file(
            audio_event_files.get(event_key, defaults.get(event_key, self.engine.state.selected_audio_file))
        )
        if selected:
            return selected
        legacy = self.audio_feedback.normalize_file(self.engine.state.selected_audio_file)
        if legacy:
            return legacy
        return self.audio_feedback.default_file()

    def _haptic_pattern_for_event(self, event_key: str) -> str:
        patterns = self.engine.state.haptic_event_patterns or default_haptic_event_patterns()
        pattern_key = str(patterns.get(event_key, "") or "").strip()
        if pattern_key:
            return pattern_key
        return default_haptic_event_patterns().get(event_key, "")

    def open_suggestion_lab(self, parent=None, initial=None, *, compare=False) -> None:
        if self.lab.authorized:
            from .suggestion_dialog import SuggestionDialog
            resume = False
            if getattr(mw, "state", "") == "review" and not self.engine.state.paused:
                resume = self.engine.toggle_pause(count_in_stats=False) == "pause"
                if resume:
                    self._push_state(only_if_changed=False)
            try:
                if compare:
                    from .suggestion_dialog import show_history_check
                    show_history_check(mw, self)
                    return
                SuggestionDialog(parent if isinstance(parent, QWidget) else mw, self, initial).exec()
                if hasattr(parent, "_sync_review_options"):
                    parent._sync_review_options()
            finally:
                if resume and self.engine.state.paused and getattr(mw, "state", "") == "review":
                    self.engine.toggle_pause(count_in_stats=False)
                    self._push_state(only_if_changed=False)

    def apply_suggestion_trials(self, *, refresh: bool = True) -> None:
        self._sync_light_theme()
        self.engine.set_bank_trial(self.lab.active("bank"))
        self.engine.trial_penalty = self.lab.active("penalty")
        saved = self.lab.active("saved") or self.lab.active("race")
        if self.engine.trial_saved != saved:
            self.engine.state.lab_saved_ms = 0
        self.engine.trial_saved = saved
        reviewer = getattr(mw, "reviewer", None)
        card = getattr(reviewer, "card", None)
        self._trial_observed_flag = (card.id, self._flag_for_card(card)) if card and self.lab.active("move_flag") else None
        if self.lab.active("move_flag"):
            self.moves.prime(getattr(mw, "col", None))
        if refresh and getattr(mw, "state", "") == "review":
            self._apply_sidebar_width()
            self._set_sidebar_hidden(False)
            self._push_state(only_if_changed=False)

    def trial_sound_pool(self, event: str) -> list[str]:
        chosen = self.lab.data.get("pools", {}).get(event)
        if chosen:
            return [key for key in chosen if self.audio_feedback.resolve_path(key)]
        primary = self._audio_file_for_event(event)
        if not primary:
            return []
        from .feedback_catalog import DEFAULT_AUDIO_EVENT_FILES
        family = Path(DEFAULT_AUDIO_EVENT_FILES[event])
        import re
        stem = re.sub(r"\d+$", "", family.stem)
        siblings = [key for key in self.available_audio_feedback_files()
                    if Path(key).parent == family.parent and Path(key).stem.startswith(stem)]
        return list(dict.fromkeys([primary, *siblings[:4]]))

    def _play_audio_feedback(self, event_key: str) -> None:
        if not self.engine.state.audio_enabled:
            return
        now = time.monotonic()
        if (
            event_key == "sync"
            and self._last_audio_feedback_event
            and self._last_audio_feedback_event != "sync"
            and (now - self._last_audio_feedback_started_at) < SYNC_AUDIO_SUPPRESSION_SECONDS
        ):
            return
        selected = self._audio_file_for_event(event_key)
        if selected and self.lab.active("shuffle") and event_key in ("again", "hard", "good", "easy"):
            import random
            pool = self.trial_sound_pool(event_key)
            choices = [clip for clip in pool if clip != self._trial_previous_sound.get(event_key)]
            if pool:
                selected = random.choice(choices or pool)
                self._trial_previous_sound[event_key] = selected
        if selected:
            volume_percent = normalize_audio_volume_percent(
                self.engine.state.audio_event_volumes.get(event_key, DEFAULT_AUDIO_VOLUME_PERCENT)
            )
            web_fallback = None
            if not native_audio_enabled() or event_key in WEBVIEW_AUDIO_EVENT_KEYS:
                web_fallback = lambda: self._play_review_web_audio_feedback(
                    selected,
                    interrupt=(event_key != "sync"),
                    volume_percent=volume_percent,
                )
            # Qt Multimedia can accept an MP3 play() call and then fail silently
            # on some Windows/codec combinations.  In that case there is no
            # synchronous error that can activate a normal fallback.  Rating
            # sounds have a proven browser player, so use it as the primary
            # path for every compressed review cue, including Sync. PCM WAV
            # cues retain the persistent QSoundEffect path and lower latency.
            prefer_review_web = (
                web_fallback is not None and (not native_audio_enabled() or Path(selected).suffix.lower() != ".wav")
            )
            played = web_fallback() if prefer_review_web else False
            if not played:
                played = self.audio_feedback.play(
                    selected,
                    interrupt=(event_key != "sync"),
                    volume_percent=volume_percent,
                    fallback=None if prefer_review_web else web_fallback,
                )
            if played:
                self._last_audio_feedback_started_at = now
                self._last_audio_feedback_event = event_key

    def _play_review_web_audio_feedback(
        self,
        file_name: str,
        *,
        interrupt: bool,
        volume_percent: int = DEFAULT_AUDIO_VOLUME_PERCENT,
        channel: str = "feedback",
        position_ms: int = 0,
    ) -> bool:
        web = self._audio_feedback_web()
        if web is None:
            return False
        relative_path = self.audio_feedback.export_relative_path(file_name)
        if not relative_path:
            return False
        try:
            web.setPlaybackRequiresGesture(False)
        except Exception:
            pass
        try:
            audio_url = _web_asset_url(*Path(relative_path).parts)
            options = json.dumps(
                {
                    "interrupt": bool(interrupt),
                    "volumePercent": normalize_audio_volume_percent(volume_percent),
                    "channel": str(channel or "feedback"),
                    "positionMs": max(0, int(position_ms or 0)),
                }
            )
            web.eval(
                f"""
                (() => {{
                  if (!window.SpeedStreakAudio) {{
                    {self._audio_feedback_bootstrap}
                  }}
                  if (window.SpeedStreakAudio) {{
                    window.SpeedStreakAudio.play({json.dumps(audio_url)}, {options});
                  }}
                }})()
                """
            )
            self.audio_feedback.last_playback_backend = "browser-web"
            self.audio_feedback.last_playback_result = "accepted"
            return True
        except Exception:
            self.audio_feedback.last_playback_backend = "browser-web"
            self.audio_feedback.last_playback_result = "failed"
            return False

    def _audio_feedback_web(self) -> Any:
        reviewer_web = getattr(getattr(mw, "reviewer", None), "web", None)
        main_web = getattr(mw, "web", None)
        if getattr(mw, "state", "") == "review":
            return self._review_web or reviewer_web or main_web
        return main_web or self._review_web or reviewer_web

    def _prepare_web_audio_feedback(self, file_name: str) -> bool:
        web = self._audio_feedback_web()
        relative_path = self.audio_feedback.export_relative_path(file_name)
        if web is None or not relative_path:
            return False
        try:
            web.setPlaybackRequiresGesture(False)
        except Exception:
            pass
        try:
            audio_url = _web_asset_url(*Path(relative_path).parts)
            web.eval(
                f"""
                (() => {{
                  if (!window.SpeedStreakAudio) {{
                    {self._audio_feedback_bootstrap}
                  }}
                  if (window.SpeedStreakAudio) {{
                    window.SpeedStreakAudio.prepare({json.dumps(audio_url)});
                  }}
                }})()
                """
            )
            return True
        except Exception:
            return False

    def _stop_web_audio_feedback(self, channel: str) -> None:
        web = self._audio_feedback_web()
        if web is None:
            return
        try:
            web.eval(
                f"""
                (() => {{
                  if (window.SpeedStreakAudio) {{
                    window.SpeedStreakAudio.stop({json.dumps(str(channel or 'feedback'))});
                  }}
                }})()
                """
            )
        except Exception:
            pass

    def _play_haptic_feedback(self, event_key: str) -> None:
        self.haptics.play_pattern(self._haptic_pattern_for_event(event_key))

    def _play_feedback_event(self, event_key: str) -> None:
        if event_key == "timeout":
            self._cancel_countdown_audio(stop_sound=True)
        self._play_audio_feedback(event_key)
        self._play_haptic_feedback(event_key)

    def _refresh_deck_browser(self) -> None:
        if getattr(mw, "state", "") != "deckBrowser":
            return
        deck_browser = getattr(mw, "deckBrowser", None)
        if deck_browser is None:
            return
        refresh = getattr(deck_browser, "refresh", None)
        if callable(refresh):
            try:
                refresh()
                return
            except Exception:
                pass
        show = getattr(deck_browser, "show", None)
        if callable(show):
            try:
                show()
            except Exception:
                pass

    def _request_deck_browser_refresh(self) -> None:
        self._deck_browser_refresh_pending = True

    def _flush_requested_deck_browser_refresh(self) -> None:
        if not self._deck_browser_refresh_pending:
            return
        if getattr(mw, "state", "") != "deckBrowser":
            return
        self._deck_browser_refresh_pending = False
        self._refresh_deck_browser()

    def set_review_later_today_deck_button_enabled(self, enabled: bool) -> bool:
        next_enabled = bool(enabled)
        if next_enabled == self.review_later_today_deck_button_enabled:
            self._request_deck_browser_refresh()
            return next_enabled
        self.review_later_today_deck_button_enabled = next_enabled
        self._save_persisted_settings()
        self._request_deck_browser_refresh()
        return next_enabled

    def _developer_mode_snapshot(self) -> dict[str, Any]:
        state = self.engine.state
        return {
            "shortcut_bindings": self.current_shortcut_bindings(),
            "pause_shortcut_mode": self.pause_shortcut_mode,
            "block_answer_keys_while_paused": bool(self.block_answer_keys_while_paused),
            "haptic_controller_profile": str(state.haptic_controller_profile),
            "haptic_event_patterns": dict(state.haptic_event_patterns),
            "review_later_today_deck_button_enabled": bool(self.review_later_today_deck_button_enabled),
            "time_drain_review_last": bool(state.time_drain_review_last),
            "side_panel_enabled": bool(self.side_panel_enabled),
            "gameplay_mode": str(state.gameplay_mode),
            "no_pause_mode": bool(state.no_pause_mode),
            "no_undo_mode": bool(state.no_undo_mode),
            "show_focus_mode_toggles": bool(state.show_focus_mode_toggles),
            "boost_seconds": float(state.boost_seconds),
            "max_boost_charges": int(state.max_boost_charges),
            "starting_boost_charges": int(state.starting_boost_charges),
            "cards_per_boost_charge": int(state.cards_per_boost_charge),
            "boost_charges": int(state.boost_charges),
            "boost_charge_progress": int(state.boost_charge_progress),
            "boosts_used": int(state.boosts_used),
        }

    def enable_developer_mode(self) -> None:
        previous_no_undo_mode = bool(self.engine.state.no_undo_mode)
        if not self.developer_mode_enabled:
            self._developer_mode_previous_settings = self._developer_mode_snapshot()
        self.developer_mode_enabled = True
        self._apply_developer_mode_settings()
        if self.engine.state.no_undo_mode and not previous_no_undo_mode:
            self._clear_anki_undo_history()
        self._sync_no_undo_guard()
        self._save_persisted_settings()
        self._request_deck_browser_refresh()
        self._refresh_review_shortcuts()
        self._push_state(only_if_changed=False)

    def disable_developer_mode(self) -> None:
        previous = dict(self._developer_mode_previous_settings or {})
        self.developer_mode_enabled = False
        self._developer_mode_previous_settings = {}
        if previous:
            self._restore_developer_mode_snapshot(previous)
        self._sync_no_undo_guard()
        self._save_persisted_settings()
        self._request_deck_browser_refresh()
        self._refresh_review_shortcuts()
        self._push_state(only_if_changed=False)

    def _apply_developer_mode_settings(self, *, enable_pause_lock: bool = True) -> None:
        state = self.engine.state
        self.shortcut_bindings = normalize_shortcut_bindings({"pause": "9", "unpause": "U", "boost": "`"})
        self.pause_shortcut_mode = PAUSE_SHORTCUT_MODE_SPLIT
        if enable_pause_lock:
            self.block_answer_keys_while_paused = True
        state.haptic_controller_profile = HAPTIC_CONTROLLER_PROFILE_STEAM
        state.haptic_event_patterns = default_haptic_event_patterns_for_profile(HAPTIC_CONTROLLER_PROFILE_STEAM)
        state.time_drain_review_last = True
        self.review_later_today_deck_button_enabled = True
        self.side_panel_enabled = True
        self.engine.update_gameplay_settings(
            gameplay_mode="time_boost",
            no_pause_mode=True,
            no_undo_mode=True,
            show_focus_mode_toggles=True,
            boost_seconds=10,
            max_boost_charges=3,
            starting_boost_charges=1,
            cards_per_boost_charge=10,
        )
        self._normalize_feedback_preferences()
        self.haptics.set_enabled(state.haptics_enabled)

    def _restore_developer_mode_snapshot(self, snapshot: dict[str, Any]) -> None:
        state = self.engine.state
        self.shortcut_bindings = normalize_shortcut_bindings(snapshot.get("shortcut_bindings"))
        self.pause_shortcut_mode = normalize_pause_shortcut_mode(snapshot.get("pause_shortcut_mode"))
        self.block_answer_keys_while_paused = bool(
            snapshot.get("block_answer_keys_while_paused", self.block_answer_keys_while_paused)
        )
        state.haptic_controller_profile = str(snapshot.get("haptic_controller_profile", state.haptic_controller_profile))
        state.haptic_event_patterns = normalize_haptic_event_patterns(snapshot.get("haptic_event_patterns", state.haptic_event_patterns))
        state.time_drain_review_last = bool(snapshot.get("time_drain_review_last", state.time_drain_review_last))
        self.review_later_today_deck_button_enabled = bool(
            snapshot.get("review_later_today_deck_button_enabled", self.review_later_today_deck_button_enabled)
        )
        self.side_panel_enabled = bool(snapshot.get("side_panel_enabled", self.side_panel_enabled))
        self.engine.update_gameplay_settings(
            gameplay_mode=str(snapshot.get("gameplay_mode", state.gameplay_mode)),
            no_pause_mode=bool(snapshot.get("no_pause_mode", state.no_pause_mode)),
            no_undo_mode=bool(snapshot.get("no_undo_mode", state.no_undo_mode)),
            show_focus_mode_toggles=bool(
                snapshot.get("show_focus_mode_toggles", state.show_focus_mode_toggles)
            ),
            boost_seconds=float(snapshot.get("boost_seconds", state.boost_seconds)),
            max_boost_charges=int(snapshot.get("max_boost_charges", state.max_boost_charges)),
            starting_boost_charges=int(
                snapshot.get("starting_boost_charges", state.starting_boost_charges)
            ),
            cards_per_boost_charge=int(
                snapshot.get("cards_per_boost_charge", state.cards_per_boost_charge)
            ),
        )
        state.boost_charges = max(
            0,
            min(state.max_boost_charges, int(snapshot.get("boost_charges", state.boost_charges))),
        )
        state.boost_charge_progress = max(
            0,
            min(
                state.cards_per_boost_charge - 1,
                int(snapshot.get("boost_charge_progress", state.boost_charge_progress)),
            ),
        )
        state.boosts_used = max(0, int(snapshot.get("boosts_used", state.boosts_used)))
        self._normalize_feedback_preferences()
        self.haptics.set_enabled(state.haptics_enabled)

    def _refresh_review_shortcuts(self) -> None:
        if getattr(mw, "state", "") != "review":
            return
        reviewer = getattr(mw, "reviewer", None)
        shortcut_keys = getattr(reviewer, "_shortcutKeys", None)
        clear_shortcuts = getattr(mw, "clearStateShortcuts", None)
        set_shortcuts = getattr(mw, "setStateShortcuts", None)
        if callable(shortcut_keys) and callable(clear_shortcuts) and callable(set_shortcuts):
            try:
                clear_shortcuts()
                set_shortcuts(list(shortcut_keys()))
                return
            except Exception:
                pass

        # Compatibility fallback for Anki versions without the current
        # state-shortcut lifecycle methods.
        reset = getattr(mw, "reset", None)
        if callable(reset):
            try:
                reset()
            except Exception:
                pass

    def on_js_message(self, handled: tuple[bool, Any], message: str, context: Any) -> tuple[bool, Any]:
        if message.startswith("speed-streak:lab-touch:"):
            reviewer = getattr(mw, "reviewer", None)
            card = getattr(reviewer, "card", None)
            parts = message.split(":")
            if (self.lab.active("touch") and context is reviewer and card is not None
                    and getattr(mw, "state", "") == "review" and len(parts) == 4
                    and str(card.id) == parts[3] and self.engine.state.enabled):
                action = parts[2]
                if action == "pause":
                    self._on_pause_shortcut()
                else:
                    flag = {"drain": self.engine.state.time_drain_flag,
                            "later": self.engine.state.review_later_flag}.get(action, 0)
                    if flag:
                        reviewer.set_flag_on_current_card(flag)
            return (True, None)
        if message == "speed-streak:reset":
            if self.sprint_enabled:
                self.sprint_tracker.reset()
            self._complete_active_run("manual-reset")
            self.engine.hard_reset()
            self._normalize_feedback_preferences()
            self._last_nonce_sent = -1
            self._push_state(only_if_changed=False)
            self._play_feedback_event("reset")
            return (True, None)
        if message == "speed-streak:toggle-pause":
            event = self.engine.toggle_pause()
            if event:
                if self.sprint_enabled:
                    self.sprint_tracker.reset()
                self._track_manual_pause_event(event)
                self._push_state(only_if_changed=False)
            return (True, None)
        if message == "speed-streak:toggle-enabled":
            if self.engine.state.enabled:
                if self.sprint_enabled:
                    self.sprint_tracker.reset()
                self._complete_active_run("disabled")
            event = self.engine.set_enabled(not self.engine.state.enabled)
            self._save_persisted_settings()
            if self.engine.state.enabled and getattr(mw, "state", "") == "review":
                self._last_reviewer_signature = ""
                self._sync_reviewer_surface()
            if event:
                self._push_state(only_if_changed=False)
            return (True, None)
        if message.startswith("speed-streak:card-background:"):
            payload = message.split("speed-streak:card-background:", 1)[1]
            try:
                data = json.loads(unquote(payload))
                color = str(data.get("color", "") or "").strip()
            except Exception:
                color = ""
            self._sidebar_background = color or self._default_sidebar_background()
            self._push_state(only_if_changed=False)
            return (True, None)
        if message == "speed-streak:open-settings":
            self._open_settings_dialog()
            return (True, None)
        if message.startswith("speed-streak:open-settings:shortcut:"):
            shortcut_key = message.rsplit(":", 1)[-1].strip()
            self._open_settings_dialog(shortcut_key=shortcut_key)
            return (True, None)
        if message.startswith("speed-streak:open-settings:gameplay:time-boost"):
            setting = message.rsplit(":", 1)[-1].strip()
            if setting not in {"capacity", "cards"}:
                setting = "capacity"
            self._open_settings_dialog(time_boost_setting=setting)
            return (True, None)
        if message == "speed-streak:open-settings:gameplay:run-scores":
            self._open_settings_dialog(settings_page="gameplay", run_scores=True)
            return (True, None)
        if message == "speed-streak:open-settings:timers":
            self._open_settings_dialog(settings_page="timers")
            return (True, None)
        if message.startswith("speed-streak:open-settings:visual-colors:"):
            visual = message.rsplit(":", 1)[-1].strip()
            if visual not in {"sphere", "satellite", "crystal", "crystal_reactor", "brick", "lightweight_rows", "singularity", "prism_gate"}:
                visual = "sphere"
            self._open_settings_dialog(settings_page="visuals", color_visual=visual)
            return (True, None)
        if message.startswith("speed-streak:set-gameplay-mode:"):
            mode = message.rsplit(":", 1)[-1].strip()
            if mode not in {GAMEPLAY_MODE_LEGACY, GAMEPLAY_MODE_TIME_BOOST}:
                return (True, None)
            state = self.engine.state
            self.engine.update_gameplay_settings(
                gameplay_mode=mode,
                no_pause_mode=bool(state.no_pause_mode),
                no_undo_mode=bool(state.no_undo_mode),
                show_focus_mode_toggles=bool(state.show_focus_mode_toggles),
                boost_seconds=float(state.boost_seconds),
                max_boost_charges=int(state.max_boost_charges),
                starting_boost_charges=int(state.starting_boost_charges),
                cards_per_boost_charge=int(state.cards_per_boost_charge),
            )
            self._save_persisted_settings()
            self._push_state(only_if_changed=False)
            return (True, None)
        if message.startswith("speed-streak:update-settings:"):
            payload = message.split("speed-streak:update-settings:", 1)[1]
            try:
                previous_time_drain_flag = int(self.engine.state.time_drain_flag or 0)
                previous_time_drain_review_last = bool(self.engine.state.time_drain_review_last)
                data = json.loads(payload)
                question_seconds = float(data.get("questionSeconds", 12))
                answer_seconds = float(data.get("answerSeconds", 8))
                free_first_card_on_review_entry = bool(
                    data.get(
                        "freeFirstCardOnReviewEntry",
                        self.engine.state.free_first_card_on_review_entry,
                    )
                )
                answer_timeout_breaks_streak = bool(
                    data.get(
                        "answerTimeoutBreaksStreak",
                        self.engine.state.answer_timeout_breaks_streak,
                    )
                )
                time_drain_flag = int(data.get("timeDrainFlag", 0))
                time_drain_review_last = bool(data.get("timeDrainReviewLast", self.engine.state.time_drain_review_last))
                time_drain_auto_pause_enabled = bool(
                    data.get(
                        "timeDrainAutoPauseEnabled",
                        self.engine.state.time_drain_auto_pause_enabled,
                    )
                )
                review_later_flag = int(data.get("reviewLaterFlag", 0))
                audio_enabled = bool(data.get("audioEnabled", self.engine.state.audio_enabled))
                selected_audio_file = str(data.get("selectedAudioFile", self.engine.state.selected_audio_file or DEFAULT_AUDIO_FILE))
                raw_audio_event_files = data.get("audioEventFiles")
                if raw_audio_event_files is None:
                    if "selectedAudioFile" in data:
                        raw_audio_event_files = {event_key: selected_audio_file for event_key in default_audio_event_files()}
                    else:
                        raw_audio_event_files = self.engine.state.audio_event_files
                audio_event_files = normalize_audio_event_files(
                    raw_audio_event_files,
                    fallback_file=selected_audio_file,
                )
                audio_event_volumes = normalize_audio_event_volumes(
                    data.get("audioEventVolumes", self.engine.state.audio_event_volumes)
                )
                countdown_audio_enabled = bool(
                    data.get("countdownAudioEnabled", self.engine.state.countdown_audio_enabled)
                )
                countdown_audio_file = str(
                    data.get("countdownAudioFile", self.engine.state.countdown_audio_file)
                    or DEFAULT_COUNTDOWN_AUDIO_FILE
                )
                countdown_audio_volume = normalize_audio_volume_percent(
                    data.get("countdownAudioVolume", self.engine.state.countdown_audio_volume)
                )
                countdown_warning_seconds = normalize_countdown_warning_seconds(
                    data.get("countdownWarningSeconds", self.engine.state.countdown_warning_seconds)
                )
                countdown_audio_alignment_ms = normalize_countdown_alignment_ms(
                    data.get("countdownAudioAlignmentMs", self.engine.state.countdown_audio_alignment_ms)
                )
                haptics_enabled = bool(data.get("hapticsEnabled", self.engine.state.haptics_enabled))
                haptic_event_patterns = normalize_haptic_event_patterns(
                    data.get("hapticEventPatterns", self.engine.state.haptic_event_patterns)
                )
                visuals_enabled = bool(data.get("visualsEnabled", True))
                show_card_timer = bool(data.get("showCardTimer", True))
                side_panel_enabled = bool(data.get("sidePanelEnabled", self.side_panel_enabled))
                resume_run_after_restart = bool(
                    data.get("resumeRunAfterRestart", self.resume_run_after_restart_enabled)
                )
                orbit_animation_enabled = bool(data.get("orbitAnimationEnabled", True))
                reduced_motion_enabled = bool(data.get("reducedMotion", self.engine.state.reduced_motion_enabled))
                custom_timer_colors = bool(data.get("customTimerColors", False))
                custom_timer_color_level = float(data.get("customTimerColorLevel", 0))
                appearance_mode = str(data.get("appearanceMode", "midnight"))
                custom_colors = dict(data.get("customColors", {}) or {})
                display_mode = normalize_display_mode(data.get("displayMode", self.display_mode))
                visual_mode = normalize_visual_mode(data.get("visualMode", self.visual_mode))
                sphere_mode = normalize_sphere_mode(data.get("sphereMode", self.sphere_mode))
                render_mode = normalize_render_mode(data.get("renderMode", self.render_mode))
                crystal_rotation_enabled = bool(
                    data.get("crystalRotationEnabled", self.crystal_rotation_enabled)
                )
                crystal_color_mode = normalize_crystal_color_mode(
                    data.get("crystalColorMode", self.crystal_color_mode)
                )
                if visual_mode == VISUAL_MODE_LIGHTWEIGHT_ROWS:
                    render_mode = RENDER_MODE_ULTRA_LOW_RESOURCE
                    reduced_motion_enabled = True
                elif visual_mode == VISUAL_MODE_NUMBER_ONLY:
                    render_mode = RENDER_MODE_ULTRA_LOW_RESOURCE
                    reduced_motion_enabled = True
                    orbit_animation_enabled = False
                elif visual_mode == VISUAL_MODE_CRYSTAL_REACTOR:
                    render_mode = RENDER_MODE_WEBGL
                    reduced_motion_enabled = False
                elif visual_mode in {VISUAL_MODE_SINGULARITY, VISUAL_MODE_PRISM_GATE}:
                    reduced_motion_enabled = False
            except Exception:
                return (True, None)
            previous_visuals_enabled = bool(self.engine.state.visuals_enabled)
            if previous_visuals_enabled and not visuals_enabled:
                if self.sprint_enabled:
                    self.sprint_tracker.reset()
                self._complete_active_run("visuals-disabled")
            self.engine.update_time_limits(
                question_seconds=question_seconds,
                answer_seconds=answer_seconds,
                free_first_card_on_review_entry=free_first_card_on_review_entry,
                answer_timeout_breaks_streak=answer_timeout_breaks_streak,
                time_drain_flag=time_drain_flag,
                time_drain_review_last=time_drain_review_last,
                time_drain_auto_pause_enabled=time_drain_auto_pause_enabled,
                review_later_flag=review_later_flag,
                audio_enabled=audio_enabled,
                selected_audio_file=selected_audio_file,
                audio_event_files=audio_event_files,
                audio_event_volumes=audio_event_volumes,
                countdown_audio_enabled=countdown_audio_enabled,
                countdown_audio_file=countdown_audio_file,
                countdown_audio_volume=countdown_audio_volume,
                countdown_warning_seconds=countdown_warning_seconds,
                countdown_audio_alignment_ms=countdown_audio_alignment_ms,
                haptics_enabled=haptics_enabled,
                haptic_event_patterns=haptic_event_patterns,
                visuals_enabled=visuals_enabled,
                show_card_timer=show_card_timer,
                orbit_animation_enabled=orbit_animation_enabled,
                reduced_motion_enabled=reduced_motion_enabled,
                custom_timer_colors=custom_timer_colors,
                custom_timer_color_level=custom_timer_color_level,
                appearance_mode=appearance_mode,
                custom_colors=custom_colors,
            )
            self._normalize_feedback_preferences()
            side_panel_changed = side_panel_enabled != self.side_panel_enabled
            self.side_panel_enabled = side_panel_enabled
            display_mode_changed = display_mode != self.display_mode or self._display_mode_prompt_pending
            self.set_display_mode(display_mode, persist=False, reconfigure=display_mode_changed)
            self.visual_mode = visual_mode
            self.sphere_mode = sphere_mode
            self.render_mode = render_mode
            self.crystal_rotation_enabled = crystal_rotation_enabled
            self.crystal_color_mode = crystal_color_mode
            self.resume_run_after_restart_enabled = resume_run_after_restart
            if (
                previous_time_drain_flag != int(self.engine.state.time_drain_flag or 0)
                or previous_time_drain_review_last != bool(self.engine.state.time_drain_review_last)
            ):
                self._restore_deferred_time_drain_cards()
            self.haptics.set_enabled(self.engine.state.haptics_enabled)
            self._save_persisted_settings()
            self._request_deck_browser_refresh()
            if previous_visuals_enabled != self.engine.state.visuals_enabled or side_panel_changed:
                self._reconfigure_side_panel_if_reviewing()
            self._push_state(only_if_changed=False)
            return (True, None)
        if message == "speed-streak:use-time-boost":
            self._use_time_boost()
            return (True, None)
        if message.startswith("speed-streak:set-focus-rule:"):
            parts = message.split(":", 3)
            if len(parts) == 4:
                rule, raw_enabled = parts[2], parts[3]
                self._set_focus_rule(rule, raw_enabled.strip().lower() in {"1", "true", "on", "yes"})
            return (True, None)
        if message.startswith("speed-streak:pause-overview-start:"):
            try:
                self._pause_overview_start_ms = max(
                    0,
                    int(float(message.split("speed-streak:pause-overview-start:", 1)[1] or 0)),
                )
                self._pause_overview_visible = self._pause_overview_start_ms > 0
            except Exception:
                self._pause_overview_start_ms = 0
                self._pause_overview_visible = False
            self._save_persisted_settings()
            self._push_state(only_if_changed=False)
            return (True, None)
        if message.startswith("speed-streak:pause-overview:"):
            payload = message.split("speed-streak:pause-overview:", 1)[1]
            try:
                data = json.loads(unquote(payload))
                self._pause_overview_visible = bool(data.get("visible", False))
                self._pause_overview_start_ms = max(0, int(float(data.get("startMs", 0) or 0)))
            except Exception:
                return (True, None)
            self._save_persisted_settings()
            self._push_state(only_if_changed=False)
            return (True, None)
        if message == "speed-streak:toggle-collapsed":
            state = self.engine.state
            self.engine.update_time_limits(
                question_seconds=state.question_limit_ms / 1000,
                answer_seconds=state.review_limit_ms / 1000,
                time_drain_flag=state.time_drain_flag,
                time_drain_review_last=state.time_drain_review_last,
                review_later_flag=state.review_later_flag,
                audio_enabled=state.audio_enabled,
                selected_audio_file=state.selected_audio_file,
                audio_event_files=dict(state.audio_event_files),
                haptics_enabled=state.haptics_enabled,
                haptic_event_patterns=dict(state.haptic_event_patterns),
                visuals_enabled=state.visuals_enabled,
                show_card_timer=state.show_card_timer,
                orbit_animation_enabled=state.orbit_animation_enabled,
                reduced_motion_enabled=state.reduced_motion_enabled,
                custom_timer_colors=state.custom_timer_colors,
                custom_timer_color_level=state.custom_timer_color_level,
                sidebar_collapsed=not state.sidebar_collapsed,
                appearance_mode=state.appearance_mode,
                custom_colors=dict(state.custom_colors),
            )
            self._save_persisted_settings()
            self._apply_sidebar_width()
            self._push_state(only_if_changed=False)
            return (True, None)
        if message == "speed-streak:toggle-display-mode":
            next_mode = DISPLAY_MODE_COMPATIBILITY if self.display_mode == DISPLAY_MODE_INLINE else DISPLAY_MODE_INLINE
            self.set_display_mode(next_mode, persist=True, reconfigure=True)
            self._push_state(only_if_changed=False)
            return (True, None)
        if message == "speed-streak:toggle-inline-side":
            self.inline_side = "right" if self.inline_side == "left" else "left"
            self._apply_inline_side_position()
            self._save_persisted_settings()
            self._push_state(only_if_changed=False)
            return (True, None)
        if message == "speed-streak:window-preset-save":
            self._save_current_window_position_preset()
            return (True, None)
        if message.startswith("speed-streak:window-preset:"):
            try:
                action, preset_id = message.removeprefix("speed-streak:window-preset:").split(":", 1)
                preset_id = unquote(preset_id)
            except Exception:
                return (True, None)
            if action == "apply":
                self._apply_window_position_preset(preset_id)
            elif action == "rename":
                self._rename_window_position_preset(preset_id)
            elif action == "delete":
                self._delete_window_position_preset(preset_id)
            elif action == "set-default":
                self._toggle_default_window_position_preset(preset_id)
            return (True, None)
        if message == "speed-streak:default-settings":
            if self.sprint_enabled:
                self.sprint_tracker.reset()
            self._complete_active_run("default-settings-reset")
            self.engine.reset_settings_to_defaults()
            self.lab.reset_options()
            self.apply_suggestion_trials(refresh=False)
            self._restore_deferred_time_drain_cards()
            self._normalize_feedback_preferences()
            self.visual_mode = VISUAL_MODE_SPHERE
            self.sphere_mode = SPHERE_MODE_DEFAULT
            self.render_mode = RENDER_MODE_WEBGL
            self.crystal_color_mode = CRYSTAL_COLOR_MODE_CORE
            self.visual_color_palettes = {}
            self.review_later_today_deck_button_enabled = False
            self.scoreboard_layout = SCOREBOARD_LAYOUT_BEST_ONLY
            self.scoreboard_list_mode = SCOREBOARD_LIST_BEST
            self.scoreboard_order = SCOREBOARD_ORDER_RANKED
            self.scoreboard_celebration_enabled = True
            self.scoreboard_show_best_label = True
            self.scoreboard_text_size = 100
            self.scoreboard_colors = {}
            self._scoreboard_color_preview = None
            self.shortcut_bindings = default_shortcut_bindings()
            self.pause_shortcut_mode = PAUSE_SHORTCUT_MODE_COMBINED
            self.block_answer_keys_while_paused = False
            self.developer_mode_enabled = False
            self._developer_mode_previous_settings = {}
            self.special_timing_anking_mode = TIMER_POLICY_NORMAL
            self.special_timing_anking_question_extra_ms = 0
            self.special_timing_anking_answer_extra_ms = 15_000
            self.special_timing_typed_mode = TIMER_POLICY_NORMAL
            self.special_timing_typed_question_extra_ms = 15_000
            self.special_timing_typed_answer_extra_ms = 0
            self.special_timing_tag = ""
            self.special_timing_tag_mode = TIMER_POLICY_NORMAL
            self.special_timing_tag_question_extra_ms = 15_000
            self.special_timing_tag_answer_extra_ms = 15_000
            self.special_timer_rules = self._normalize_special_timer_rules(
                {},
                general_question_seconds=12,
                general_answer_seconds=8,
            )
            self.haptics.set_enabled(self.engine.state.haptics_enabled)
            self._save_persisted_settings()
            self._request_deck_browser_refresh()
            self._refresh_review_shortcuts()
            self._apply_sidebar_width()
            self._push_state(only_if_changed=False)
            return (True, None)
        if message == "speed-streak:open-review-later-manager":
            self.open_review_later_manager_from_dialog()
            return (True, None)
        if message == REVIEW_LATER_TODAY_OPEN_MESSAGE and _is_deck_browser_context(context):
            self.open_review_later_manager_from_deck_browser()
            return (True, None)
        if message.startswith("speed-streak:open-stats-run:"):
            try:
                run_id = int(message.rsplit(":", 1)[-1])
            except Exception:
                return (True, None)
            open_stats_dialog(
                self.engine,
                self.stats_store,
                selected_run_id=run_id,
                scoreboard_purity=self.scoreboard_purity,
            )
            return (True, None)
        if message.startswith("speed-streak:delete-stats-run:"):
            try:
                run_id = int(message.rsplit(":", 1)[-1])
            except Exception:
                return (True, None)
            if self.stats_store.delete_speed_streak_run(run_id):
                open_stats_dialog(
                    self.engine,
                    self.stats_store,
                    selected_run_id=0,
                    scoreboard_purity=self.scoreboard_purity,
                )
                self._push_state(only_if_changed=False)
            return (True, None)
        if message == "speed-streak:open-stats":
            open_stats_dialog(
                self.engine,
                self.stats_store,
                scoreboard_purity=self.scoreboard_purity,
            )
            return (True, None)
        if message == "speed-streak:open-sprint-stats":
            self.open_sprint_stats_from_dialog()
            return (True, None)
        if message == "speed-streak:open-sprint-settings":
            self._open_settings_dialog(settings_page="timers", sprint_timer=True)
            return (True, None)
        if message.startswith("speed-streak:set-scoreboard-purity:"):
            self.set_scoreboard_purity(message.rsplit(":", 1)[-1])
            return (True, None)
        if message.startswith("speed-streak:delete-run:"):
            try:
                run_id = int(message.rsplit(":", 1)[-1])
            except Exception:
                return (True, None)
            if self.stats_store.delete_speed_streak_run(run_id):
                self._push_state(only_if_changed=False)
            return (True, None)
        return handled

    def apply_settings_from_dialog(
        self,
        *,
        question_seconds: float,
        answer_seconds: float,
        free_first_card_on_review_entry: bool,
        answer_timeout_breaks_streak: bool,
        gameplay_mode: str,
        no_pause_mode: bool,
        no_undo_mode: bool,
        show_focus_mode_toggles: bool,
        boost_seconds: float,
        max_boost_charges: int,
        starting_boost_charges: int,
        cards_per_boost_charge: int,
        time_drain_flag: int,
        time_drain_review_last: bool,
        review_later_flag: int,
        audio_enabled: bool,
        selected_audio_file: str,
        audio_event_files: dict[str, str],
        audio_event_volumes: dict[str, int],
        countdown_audio_enabled: bool,
        countdown_audio_file: str,
        countdown_audio_volume: int,
        countdown_warning_seconds: int,
        countdown_audio_alignment_ms: int,
        haptics_enabled: bool,
        haptic_controller_profile: str,
        haptic_event_patterns: dict[str, str],
        show_card_timer: bool,
        side_panel_enabled: bool,
        resume_run_after_restart: bool,
        scoreboard_layout: str,
        scoreboard_list_mode: str,
        scoreboard_order: str,
        scoreboard_purity: str,
        scoreboard_celebration_enabled: bool,
        scoreboard_show_best_label: bool = True,
        scoreboard_text_size: int = 100,
        sprint_time_enabled: bool = False,
        sprint_show_record: bool = True,
        sprint_show_prior: bool = False,
        sprint_record_mode: str = "today",
        sprint_undo_allowed: bool = True,
        sprint_show_title: bool = False,
        sprint_text_size: int = 100,
        sprint_show_record_label: bool = False,
        display_mode: str,
        visual_mode: str,
        sphere_mode: str,
        render_mode: str,
        crystal_color_mode: str,
        orbit_animation_enabled: bool,
        reduced_motion_enabled: bool,
        visuals_enabled: bool,
        custom_timer_colors: bool,
        custom_timer_color_level: float,
        appearance_mode: str,
        custom_colors: dict[str, str] | None = None,
        visual_color_palettes: dict[str, dict[str, str]] | None = None,
        shortcut_bindings: dict[str, str] | None = None,
        pause_shortcut_mode: str = PAUSE_SHORTCUT_MODE_COMBINED,
        block_answer_keys_while_paused: bool = False,
        special_timing_anking_mode: str = TIMER_POLICY_NORMAL,
        special_timing_anking_question_extra_seconds: float = 0,
        special_timing_anking_answer_extra_seconds: float = 15,
        special_timing_typed_mode: str = TIMER_POLICY_NORMAL,
        special_timing_typed_question_extra_seconds: float = 15,
        special_timing_typed_answer_extra_seconds: float = 0,
        special_timing_tag: str = "",
        special_timing_tag_mode: str = TIMER_POLICY_NORMAL,
        special_timing_tag_question_extra_seconds: float = 15,
        special_timing_tag_answer_extra_seconds: float = 15,
        timer_number_mode_value: str | None = None,
        card_timer_number_mode_value: str | None = None,
        show_side_panel_timer: bool | None = None,
        pause_answer_timer: bool | None = None,
        boost_earning_ratings: list[int] | None = None,
        special_timer_rules: dict[str, Any] | None = None,
    ) -> None:
        previous_visuals_enabled = bool(self.engine.state.visuals_enabled)
        if previous_visuals_enabled and not bool(visuals_enabled):
            self._complete_active_run("visuals-disabled")
        previous_time_drain_flag = int(self.engine.state.time_drain_flag or 0)
        previous_special_timer_rules = dict(self.special_timer_rules)
        self.engine.update_time_limits(
            timer_number_mode_value=timer_number_mode_value,
            card_timer_number_mode_value=card_timer_number_mode_value,
            show_side_panel_timer=show_side_panel_timer,
            pause_answer_timer=pause_answer_timer,
            boost_earning_ratings=boost_earning_ratings,
            question_seconds=question_seconds,
            answer_seconds=answer_seconds,
            free_first_card_on_review_entry=free_first_card_on_review_entry,
            answer_timeout_breaks_streak=answer_timeout_breaks_streak,
            time_drain_flag=time_drain_flag,
            time_drain_review_last=time_drain_review_last,
            review_later_flag=review_later_flag,
            audio_enabled=audio_enabled,
            selected_audio_file=selected_audio_file,
            audio_event_files=audio_event_files,
            audio_event_volumes=audio_event_volumes,
            countdown_audio_enabled=countdown_audio_enabled,
            countdown_audio_file=countdown_audio_file,
            countdown_audio_volume=countdown_audio_volume,
            countdown_warning_seconds=countdown_warning_seconds,
            countdown_audio_alignment_ms=countdown_audio_alignment_ms,
            haptics_enabled=haptics_enabled,
            haptic_controller_profile=haptic_controller_profile,
            haptic_event_patterns=haptic_event_patterns,
            visuals_enabled=visuals_enabled,
            show_card_timer=show_card_timer,
            orbit_animation_enabled=orbit_animation_enabled,
            reduced_motion_enabled=reduced_motion_enabled,
            custom_timer_colors=custom_timer_colors,
            custom_timer_color_level=custom_timer_color_level,
            appearance_mode=appearance_mode,
            custom_colors=custom_colors,
        )
        self._normalize_feedback_preferences()
        self._sync_countdown_audio()
        if visual_color_palettes is not None:
            self.visual_color_palettes = normalize_visual_color_palettes(
                visual_color_palettes,
                legacy_colors=custom_colors,
            )
        previous_no_undo_mode = bool(self.engine.state.no_undo_mode)
        self.engine.update_gameplay_settings(
            gameplay_mode=gameplay_mode,
            no_pause_mode=no_pause_mode,
            no_undo_mode=no_undo_mode,
            show_focus_mode_toggles=show_focus_mode_toggles,
            boost_seconds=boost_seconds,
            max_boost_charges=max_boost_charges,
            starting_boost_charges=starting_boost_charges,
            cards_per_boost_charge=cards_per_boost_charge,
        )
        self.resume_run_after_restart_enabled = bool(resume_run_after_restart)
        self.scoreboard_layout = normalize_scoreboard_layout(scoreboard_layout)
        self.scoreboard_list_mode = scoreboard_list_mode_for_layout(
            self.scoreboard_layout,
            scoreboard_list_mode,
        )
        self.scoreboard_order = normalize_scoreboard_order(scoreboard_order)
        self.scoreboard_purity = normalize_scoreboard_purity(scoreboard_purity)
        self.scoreboard_celebration_enabled = bool(scoreboard_celebration_enabled)
        self.scoreboard_show_best_label = bool(scoreboard_show_best_label)
        self.scoreboard_text_size = max(50, min(200, int(scoreboard_text_size)))
        self.sprint_enabled = bool(sprint_time_enabled)
        self.sprint_show_record = bool(sprint_show_record)
        self.sprint_show_prior = bool(sprint_show_prior)
        self.sprint_record_mode = "all_time" if str(sprint_record_mode) == "all_time" else "today"
        self.sprint_show_title = bool(sprint_show_title)
        self.sprint_text_size = max(50, min(200, int(sprint_text_size)))
        self.sprint_show_record_label = bool(sprint_show_record_label)
        self.sprint_tracker.set_undo_allowed(bool(sprint_undo_allowed))
        if not self.sprint_enabled:
            self.sprint_tracker.reset()
        side_panel_changed = bool(side_panel_enabled) != self.side_panel_enabled
        self.side_panel_enabled = bool(side_panel_enabled)
        self.shortcut_bindings = normalize_shortcut_bindings(shortcut_bindings)
        self.pause_shortcut_mode = normalize_pause_shortcut_mode(pause_shortcut_mode)
        self.block_answer_keys_while_paused = bool(block_answer_keys_while_paused)
        if self.developer_mode_enabled and self._developer_mode_previous_settings:
            # Treat an explicit dialog change as the user's new preference so
            # disabling the developer preset does not undo that choice.
            self._developer_mode_previous_settings["block_answer_keys_while_paused"] = (
                self.block_answer_keys_while_paused
            )
        self.special_timing_anking_mode = self._normalize_timer_policy_mode(special_timing_anking_mode)
        self.special_timing_anking_question_extra_ms = max(
            0,
            int(round(float(special_timing_anking_question_extra_seconds or 0) * 1000)),
        )
        self.special_timing_anking_answer_extra_ms = max(
            0,
            int(round(float(special_timing_anking_answer_extra_seconds or 0) * 1000)),
        )
        self.special_timing_typed_mode = self._normalize_timer_policy_mode(special_timing_typed_mode)
        self.special_timing_typed_question_extra_ms = max(
            0,
            int(round(float(special_timing_typed_question_extra_seconds or 0) * 1000)),
        )
        self.special_timing_typed_answer_extra_ms = max(
            0,
            int(round(float(special_timing_typed_answer_extra_seconds or 0) * 1000)),
        )
        self.special_timing_tag = str(special_timing_tag or "").strip()
        self.special_timing_tag_mode = self._normalize_timer_policy_mode(special_timing_tag_mode)
        self.special_timing_tag_question_extra_ms = max(
            0,
            int(round(float(special_timing_tag_question_extra_seconds or 0) * 1000)),
        )
        self.special_timing_tag_answer_extra_ms = max(
            0,
            int(round(float(special_timing_tag_answer_extra_seconds or 0) * 1000)),
        )
        self.special_timer_rules = self._normalize_special_timer_rules(
            special_timer_rules,
            general_question_seconds=question_seconds,
            general_answer_seconds=answer_seconds,
        )
        timer_rules_changed = previous_special_timer_rules != self.special_timer_rules
        time_drain_flag_changed = previous_time_drain_flag != int(self.engine.state.time_drain_flag or 0)
        if self._time_drain_timer_override_enabled():
            self._restore_deferred_time_drain_cards()
        if (timer_rules_changed or time_drain_flag_changed) and getattr(mw, "state", "") == "review":
            reviewer = getattr(mw, "reviewer", None)
            card = getattr(reviewer, "card", None) if reviewer else None
            if card is not None:
                self.engine.set_current_timer_policy(**self._timer_policy_for_card(card))
                self.engine.restart_current_phase_timer()
        self.developer_mode_enabled = False
        self._developer_mode_previous_settings = {}
        self._normalize_feedback_preferences()
        display_mode_changed = normalize_display_mode(display_mode) != self.display_mode or self._display_mode_prompt_pending
        self.set_display_mode(display_mode, persist=False, reconfigure=display_mode_changed)
        self.visual_mode = normalize_visual_mode(visual_mode)
        self.sphere_mode = normalize_sphere_mode(sphere_mode)
        self.render_mode = normalize_render_mode(render_mode)
        self.crystal_color_mode = normalize_crystal_color_mode(crystal_color_mode)
        if self.visual_mode == VISUAL_MODE_LIGHTWEIGHT_ROWS:
            self.render_mode = RENDER_MODE_ULTRA_LOW_RESOURCE
            self.engine.state.reduced_motion_enabled = True
        elif self.visual_mode == VISUAL_MODE_NUMBER_ONLY:
            self.render_mode = RENDER_MODE_ULTRA_LOW_RESOURCE
            self.engine.state.reduced_motion_enabled = True
        elif self.visual_mode == VISUAL_MODE_CRYSTAL_REACTOR:
            self.render_mode = RENDER_MODE_WEBGL
            self.engine.state.reduced_motion_enabled = False
        elif self.visual_mode in {VISUAL_MODE_SINGULARITY, VISUAL_MODE_PRISM_GATE}:
            self.engine.state.reduced_motion_enabled = False
        self.haptics.set_enabled(self.engine.state.haptics_enabled)
        if self.engine.state.no_undo_mode and not previous_no_undo_mode:
            self._clear_anki_undo_history()
        self._sync_no_undo_guard()
        self._save_persisted_settings()
        self._request_deck_browser_refresh()
        self._refresh_review_shortcuts()
        if previous_visuals_enabled != self.engine.state.visuals_enabled or side_panel_changed:
            self._reconfigure_side_panel_if_reviewing()
        self._push_state(only_if_changed=False)

    def open_review_later_manager_from_dialog(self) -> None:
        open_review_later_manager(
            self.engine.state.review_later_flag,
            review_later_today_button_enabled=self.review_later_today_deck_button_enabled,
            on_review_later_today_button_changed=self.set_review_later_today_deck_button_enabled,
        )

    def open_review_later_manager_from_deck_browser(self) -> None:
        self.open_review_later_manager_from_dialog()

    def open_stats_from_dialog(self) -> None:
        open_stats_dialog(
            self.engine,
            self.stats_store,
            scoreboard_purity=self.scoreboard_purity,
        )

    def set_scoreboard_purity(self, purity: str) -> None:
        normalized = normalize_scoreboard_purity(purity)
        if normalized == self.scoreboard_purity:
            return
        self.scoreboard_purity = normalized
        self._save_persisted_settings()
        self._push_state(only_if_changed=False)

    def _complete_active_run(self, end_reason: str) -> int:
        if self.developer_mode_enabled:
            self.run_history.discard_active()
            return 0
        return self.run_history.complete(end_reason=end_reason, state=self.engine.state)

    def _track_manual_pause_event(self, event: str) -> None:
        if self.developer_mode_enabled:
            return
        if event == "pause":
            self.run_history.begin_manual_pause()
        elif event == "resume":
            self.run_history.end_manual_pause()

    def on_profile_will_close(self, *_args: Any) -> None:
        self._cancel_countdown_audio(stop_sound=True)
        self.audio_feedback.stop_all()
        if self.sprint_enabled:
            self.sprint_tracker.reset()
        if self.run_history.active is None:
            return
        if self.resume_run_after_restart_enabled:
            self.run_history.begin_review_exit()
        else:
            self._complete_active_run("anki-closed")
        try:
            self._save_persisted_settings()
        except Exception:
            pass

    def on_profile_did_open(self, *_args: Any) -> None:
        """Move mutable statistics out of the add-on folder once a profile exists.

        Add-ons are imported before Anki has necessarily selected a profile.
        The old initialization therefore fell back to ``user_files`` and never
        switched over, which made v2.04's run records appear disconnected from
        the active profile. Rebinding here keeps every profile's records in its
        normal ``addons-data/speed_streak`` directory.
        """

        next_root = speed_streak_data_root(ADDON_ROOT)
        try:
            same_root = next_root.resolve() == self.data_root.resolve()
        except Exception:
            same_root = str(next_root) == str(self.data_root)
        if same_root:
            if self.lab.active("move_flag"):
                self.moves.prime(mw.col)
            # Even when the path is unchanged, refresh against the now-open
            # profile before any later settings save. Missing uploaded keys are
            # preserved, so a transient filesystem problem remains visible
            # instead of silently resetting the selection.
            self._normalize_feedback_preferences()
            return

        active_payload = self.run_history.export_active()
        previous_audio_event_files = dict(self.engine.state.audio_event_files)
        previous_countdown_audio_file = str(self.engine.state.countdown_audio_file)
        previous_selected_audio_file = str(self.engine.state.selected_audio_file)
        self.data_root = next_root
        self.lab = SuggestionLab(next_root, self.lab.authorized)
        self.moves = ReviewMoves(self.lab)
        self._trial_previous_sound.clear()
        self._trial_observed_flag = None
        self._trial_queue_empty = False
        self.engine.state.lab_saved_ms = 0
        self.apply_suggestion_trials(refresh=False)
        self.audio_feedback.rebind_user_files_root(self.data_root)
        self._normalize_feedback_preferences()
        preferences_migrated = (
            self.engine.state.audio_event_files != previous_audio_event_files
            or self.engine.state.countdown_audio_file != previous_countdown_audio_file
            or self.engine.state.selected_audio_file != previous_selected_audio_file
        )
        self.stats_store = StatsStore(self.data_root)
        self.run_history = RunHistoryTracker(self.stats_store)
        if not self.developer_mode_enabled:
            self.run_history.restore_active(
                active_payload,
                resume_enabled=self.resume_run_after_restart_enabled,
                state=self.engine.state,
            )
        self._last_nonce_sent = -1
        self._push_state(only_if_changed=False)
        if preferences_migrated:
            self._last_saved_config_signature = ""
            self._save_persisted_settings()

    def delete_best_run_from_dialog(self) -> bool:
        deleted = self.stats_store.delete_best_speed_streak_run()
        if deleted:
            self._push_state(only_if_changed=False)
        return deleted

    def open_sprint_stats_from_dialog(self) -> None:
        sprint = self.sprint_tracker.payload()
        def duration(value: int) -> str:
            seconds = max(0, int(value or 0)) // 1000
            return f"{seconds // 3600:02d}:{(seconds % 3600) // 60:02d}:{seconds % 60:02d}"
        def record_line(row: dict[str, Any]) -> str:
            return (
                f"{row['ended_at'][:16]}  {duration(row['duration_ms'])}  ·  "
                f"Undo {'allowed' if row['undo_allowed'] else 'resets sprint'}  ·  "
                f"Time Drain {row['time_drain_cards']} / {duration(row['time_drain_ms'])}"
                f"{'  ·  flag removed mid-card' if row['time_drain_tamper'] else ''}"
            )
        today = "\n".join(record_line(row) for row in self.sprint_tracker.best_today(5))
        today = today or "No completed sprints today."
        rows = self.sprint_tracker.records(None)
        history = "\n".join(record_line(row) for row in rows) or "No completed sprints yet."
        current_drain = (
            f"Time Drain cards: {sprint['timeDrainCards']}  ·  "
            f"Time Drain pause: {duration(sprint['timeDrainMs'])}"
            f"{'  ·  flag removed mid-card' if sprint['timeDrainTamper'] else ''}"
        )
        summary = (
            f"Current sprint: {duration(sprint['elapsedMs'])}\n"
            f"Today's best: {duration(sprint['todayBestMs'])}\n"
            f"All-time best: {duration(sprint['allTimeBestMs'])}\n"
            f"Undo rule: {'allowed' if sprint['undoAllowed'] else 'resets sprint'}\n"
            f"{current_drain}\nCompleted sprints: {len(rows)}"
        )
        dialog = QDialog(QApplication.activeWindow() or mw)
        dialog.setProperty("speedStreakDialog", True)
        dialog.setWindowTitle("Sprint Time Stats")
        dialog.resize(740, 560)
        dialog.setStyleSheet(
            "QDialog { background: #111824; color: #edf1fb; } "
            "QLabel { color: #edf1fb; } "
            "QPlainTextEdit { background: #0c111a; color: #dce5f5; border: 1px solid #34445d; padding: 10px; } "
            "QPushButton { background: #304468; color: #f4f7ff; border: 1px solid #5977a8; "
            "border-radius: 8px; padding: 7px 18px; }"
        )
        layout = QVBoxLayout(dialog)
        summary_label = QLabel(summary, dialog)
        summary_label.setWordWrap(True)
        layout.addWidget(summary_label)
        history_view = QPlainTextEdit(dialog)
        history_view.setReadOnly(True)
        history_view.setPlainText(
            f"Best sprints today\n{today}\n\nHistorical sprint records\n{history}"
        )
        layout.addWidget(history_view, 1)
        close_button = QPushButton("Close", dialog)
        close_button.clicked.connect(dialog.accept)
        layout.addWidget(close_button, 0, Qt.AlignmentFlag.AlignRight)
        dialog.exec()

    def reset_run_history_from_dialog(self) -> int:
        deleted = self.stats_store.reset_speed_streak_runs()
        if deleted:
            self._push_state(only_if_changed=False)
        return deleted

    def reset_defaults_from_dialog(self) -> None:
        self._complete_active_run("default-settings-reset")
        self.engine.reset_settings_to_defaults()
        self.lab.reset_options()
        self.apply_suggestion_trials(refresh=False)
        self.shortcut_bindings = default_shortcut_bindings()
        self.pause_shortcut_mode = PAUSE_SHORTCUT_MODE_COMBINED
        self.block_answer_keys_while_paused = False
        self.developer_mode_enabled = False
        self._developer_mode_previous_settings = {}
        self.special_timing_anking_mode = TIMER_POLICY_NORMAL
        self.special_timing_anking_question_extra_ms = 0
        self.special_timing_anking_answer_extra_ms = 15_000
        self.special_timing_typed_mode = TIMER_POLICY_NORMAL
        self.special_timing_typed_question_extra_ms = 15_000
        self.special_timing_typed_answer_extra_ms = 0
        self.special_timing_tag = ""
        self.special_timing_tag_mode = TIMER_POLICY_NORMAL
        self.special_timing_tag_question_extra_ms = 15_000
        self.special_timing_tag_answer_extra_ms = 15_000
        self._normalize_feedback_preferences()
        self.visual_mode = VISUAL_MODE_SPHERE
        self.sphere_mode = SPHERE_MODE_DEFAULT
        self.render_mode = RENDER_MODE_WEBGL
        self.crystal_color_mode = CRYSTAL_COLOR_MODE_CORE
        self.visual_color_palettes = {}
        self.review_later_today_deck_button_enabled = False
        self.resume_run_after_restart_enabled = False
        self.scoreboard_layout = SCOREBOARD_LAYOUT_BEST_ONLY
        self.scoreboard_list_mode = SCOREBOARD_LIST_BEST
        self.scoreboard_order = SCOREBOARD_ORDER_RANKED
        self.scoreboard_celebration_enabled = True
        self.scoreboard_show_best_label = True
        self.scoreboard_text_size = 100
        self.sprint_enabled = False
        self.sprint_record_mode = "today"
        self.sprint_show_record = True
        self.sprint_show_prior = False
        self.sprint_show_title = False
        self.sprint_text_size = 100
        self.sprint_show_record_label = False
        self.sprint_tracker.set_undo_allowed(True)
        self.sprint_tracker.reset()
        self.scoreboard_colors = {}
        self._scoreboard_color_preview = None
        self.haptics.set_enabled(self.engine.state.haptics_enabled)
        self._save_persisted_settings()
        self._request_deck_browser_refresh()
        self._refresh_review_shortcuts()
        self._apply_sidebar_width()
        self._push_state(only_if_changed=False)

    def on_deck_browser_will_render_content(self, deck_browser: Any, content: Any) -> None:
        del deck_browser
        if not self.review_later_today_deck_button_enabled:
            return
        review_later_flag = int(self.engine.state.review_later_flag or 0)
        if review_later_flag <= 0:
            return
        count = review_later_today_count(review_later_flag)
        if count <= 0:
            return
        button_html = build_review_later_today_button_html(count)
        current_tree = getattr(content, "tree", None)
        if isinstance(current_tree, str):
            content.tree = inject_shared_deck_action_html(current_tree, button_html)
            return
        current_stats = getattr(content, "stats", None)
        if isinstance(current_stats, str):
            content.stats = inject_shared_deck_action_html(current_stats, button_html)

    def reset_game_from_dialog(self) -> None:
        if self.sprint_enabled:
            self.sprint_tracker.reset()
        self._complete_active_run("manual-reset")
        self.engine.hard_reset()
        self._normalize_feedback_preferences()
        self._last_nonce_sent = -1
        self._push_state(only_if_changed=False)
        self._play_feedback_event("reset")

    def set_test_streak_from_dialog(self, streak: int) -> None:
        if not self.developer_mode_enabled:
            return
        self.engine.set_test_streak(streak)
        self._last_nonce_sent = -1
        self._push_state(only_if_changed=False)

    def _register_web_exports(self) -> None:
        try:
            mw.addonManager.setWebExports(
                __name__,
                r"(web|Audio_trimmed|user_files/audio_uploads)/.*\.(aac|css|flac|js|m4a|mp3|oga|ogg|opus|wav)",
            )
        except Exception:
            pass

    def _install_menu(self) -> None:
        menubar = getattr(getattr(mw, "form", None), "menubar", None)
        if menubar is None:
            return

        existing_menu = None
        for action in menubar.actions():
            menu = action.menu()
            if menu is not None and menu.objectName() == "speedStreakMenu":
                existing_menu = menu
                break

        menu = existing_menu or menubar.addMenu("Speed Streak")
        menu.setObjectName("speedStreakMenu")
        menu.clear()

        review_later_action = menu.addAction("Review Later Manager")
        review_later_action.setMenuRole(QAction.MenuRole.NoRole)
        review_later_action.triggered.connect(self.open_review_later_manager_from_dialog)

        menu.addSeparator()
        whats_new_action = menu.addAction("What’s New")
        whats_new_action.setMenuRole(QAction.MenuRole.NoRole)
        whats_new_action.triggered.connect(self._show_whats_new_from_menu)

        action = menu.addAction("Settings")
        action.setMenuRole(QAction.MenuRole.NoRole)
        action.triggered.connect(self._open_settings_dialog)

        if self.lab.authorized:
            menu.addAction("Suggestion Lab…").triggered.connect(self.open_suggestion_lab)
            menu.addAction("Compare at 1,500 cards…").triggered.connect(
                lambda _checked=False: self.open_suggestion_lab(compare=True))

        help_feedback_action = menu.addAction("Help / Feedback")
        help_feedback_action.setMenuRole(QAction.MenuRole.NoRole)
        help_feedback_action.triggered.connect(self._show_help_feedback_from_menu)

        mac_haptics_diagnostics_action = None
        if sys.platform.startswith("darwin"):
            menu.addSeparator()
            mac_haptics_diagnostics_action = menu.addAction("macOS Haptics Diagnostics…")
            mac_haptics_diagnostics_action.setMenuRole(QAction.MenuRole.NoRole)
            mac_haptics_diagnostics_action.triggered.connect(self._run_mac_haptics_diagnostics)

        self._menu = menu
        self._review_later_action = review_later_action
        self._whats_new_action = whats_new_action
        self._settings_action = action
        self._help_feedback_action = help_feedback_action
        self._mac_haptics_diagnostics_action = mac_haptics_diagnostics_action

    def _show_help_feedback_from_menu(self) -> None:
        if not self.engine.state.paused and self.engine.state.visuals_enabled:
            self.engine.toggle_pause(count_in_stats=False)
            self._push_state(only_if_changed=False)
        try:
            from .support_dialog import show_help_feedback_dialog

            show_help_feedback_dialog(mw)
        except Exception:
            # The help page is optional polish and must never interfere with
            # Anki startup or review if a host Qt build lacks a feature.
            return

    def _run_mac_haptics_diagnostics(self) -> None:
        action = self._mac_haptics_diagnostics_action
        if action is None or not action.isEnabled():
            return
        action.setEnabled(False)
        tooltip("Running controller-free macOS haptics checks…")

        def collect() -> tuple[str, str]:
            from .mac_haptics_diagnostics import build_mac_haptics_report

            diagnostics = self.haptics.refresh_mac_diagnostics(timeout=1.5)
            return build_mac_haptics_report(ADDON_ROOT, diagnostics)

        def worker() -> None:
            try:
                summary, report = collect()
            except Exception as exc:
                summary = "The diagnostic report could not be completed."
                report = f"Unexpected diagnostic error: {type(exc).__name__}: {exc}"

            def present() -> None:
                action.setEnabled(True)
                self._present_mac_haptics_diagnostics(summary, report)

            mw.taskman.run_on_main(present)

        threading.Thread(target=worker, daemon=True).start()

    def _present_mac_haptics_diagnostics(self, summary: str, report: str) -> None:
        dialog = QMessageBox(mw)
        dialog.setProperty("speedStreakDialog", True)
        dialog.setWindowTitle("Speed Streak macOS Haptics Diagnostics")
        dialog.setIcon(QMessageBox.Icon.Information)
        dialog.setText(summary)
        dialog.setInformativeText(
            "This check does not require a controller and does not change Speed Streak settings or visuals."
        )
        dialog.setDetailedText(report)
        copy_button = dialog.addButton("Copy Report", QMessageBox.ButtonRole.ActionRole)
        close_button = dialog.addButton("Close", QMessageBox.ButtonRole.AcceptRole)
        dialog.setDefaultButton(close_button)
        dialog.exec()
        if dialog.clickedButton() is copy_button:
            QApplication.clipboard().setText(report)
            tooltip("macOS haptics diagnostic report copied.")

    def _schedule_whats_new_if_needed(self) -> None:
        if self._whats_new_seen_version == WHATS_NEW_VERSION or self._whats_new_prompt_scheduled:
            return
        self._whats_new_prompt_scheduled = True
        QTimer.singleShot(900, self._show_whats_new_if_needed)

    def _show_whats_new_if_needed(self) -> None:
        self._whats_new_prompt_scheduled = False
        if self._whats_new_seen_version == WHATS_NEW_VERSION:
            return
        self._show_whats_new()

    def _show_whats_new_from_menu(self) -> None:
        self._show_whats_new(force=True)

    def _show_whats_new(self, *, force: bool = False) -> None:
        if self._whats_new_prompt_open:
            return
        if not force and self._whats_new_seen_version == WHATS_NEW_VERSION:
            return
        self._whats_new_prompt_open = True
        destination = ""
        shown = False
        try:
            if not self.engine.state.paused and self.engine.state.visuals_enabled:
                self.engine.toggle_pause(count_in_stats=False)
                self._push_state(only_if_changed=False)
            # Import lazily so an already-seen update adds no dialog construction
            # or custom-paint setup to normal Anki startup.
            from .whats_new_dialog import show_whats_new_dialog

            destination = show_whats_new_dialog(mw)
            shown = True
        except Exception:
            # A welcome window should never keep the add-on or Anki from
            # starting. Leave the version unseen so a later launch can retry.
            return
        finally:
            self._whats_new_prompt_open = False
        if not shown:
            return
        if self._whats_new_seen_version != WHATS_NEW_VERSION:
            self._whats_new_seen_version = WHATS_NEW_VERSION
            self._save_persisted_settings()
        if destination == "settings":
            self._open_settings_dialog(settings_page="gameplay")
        elif destination == "records":
            self._open_settings_dialog(settings_page="gameplay", run_scores=True)
        elif destination == "countdown_audio":
            self._open_settings_dialog(settings_page="feedback", countdown_audio=True)

    def _open_settings_dialog(
        self,
        *,
        shortcut_key: str = "",
        time_boost_setting: str = "",
        run_scores: bool = False,
        countdown_audio: bool = False,
        settings_page: str = "",
        color_visual: str = "",
        sprint_timer: bool = False,
    ) -> None:
        sprint_was_enabled = bool(self.sprint_enabled)
        if self.sprint_enabled:
            self.sprint_tracker.reset()
        if not self.engine.state.paused and self.engine.state.visuals_enabled:
            self.engine.toggle_pause(count_in_stats=False)
            self._push_state(only_if_changed=False)
        elif sprint_was_enabled:
            self._push_state(only_if_changed=False)
        open_settings_dialog(
            self,
            shortcut_key=shortcut_key,
            time_boost_setting=time_boost_setting,
            run_scores=run_scores,
            countdown_audio=countdown_audio,
            settings_page=settings_page,
            color_visual=color_visual,
            sprint_timer=sprint_timer,
        )

    def on_webview_will_set_content(self, web_content: Any, context: object | None) -> None:
        if not isinstance(context, Reviewer):
            return
        for part in ("card_timer.css", "card_timer.js", "audio_feedback.js"):
            if _web_asset_exists("web", part):
                target = getattr(web_content, "css" if part.endswith(".css") else "js", None)
                if isinstance(target, list):
                    url = _web_asset_url("web", part)
                    if url not in target:
                        target.append(url)

    def on_reviewer_did_show_question(self, card: Any) -> None:
        reviewer = getattr(mw, "reviewer", None)
        if reviewer is None:
            return
        self._last_reviewer_signature = f"{getattr(card, 'id', '')}:question"
        self._handle_question_shown(reviewer)

    def on_reviewer_did_show_answer(self, card: Any) -> None:
        reviewer = getattr(mw, "reviewer", None)
        if reviewer is None:
            return
        card_id = int(getattr(card, "id", 0) or 0)
        self._last_reviewer_signature = f"{card_id}:answer"
        QTimer.singleShot(
            ANSWER_SHOWN_POST_PAINT_DELAY_MS,
            lambda current_reviewer=reviewer, expected_card_id=card_id: self._handle_answer_shown_after_paint(
                current_reviewer,
                expected_card_id,
            ),
        )

    def _handle_answer_shown_after_paint(self, reviewer: Reviewer, expected_card_id: int) -> None:
        if getattr(mw, "state", "") != "review" or getattr(mw, "reviewer", None) is not reviewer:
            return
        current_card = getattr(reviewer, "card", None)
        if current_card is None or int(getattr(current_card, "id", 0) or 0) != int(expected_card_id or 0):
            return
        self._handle_answer_shown(reviewer)

    def on_reviewer_will_answer_card(self, ease_tuple: tuple[bool, int], reviewer: Reviewer, card: Any) -> tuple[bool, int]:
        should_continue, ease = ease_tuple
        if self.should_block_answer_key_while_paused():
            self._push_bottom_bar_pause_guard()
            self._pending_review_undo_snapshot = None
            self._pending_review_card_id = 0
            self._pending_answer_feedback_event = ""
            return (False, ease)
        if should_continue:
            if self.engine.trial_bank:
                self._check_deadline()
            self._pending_review_undo_snapshot = (
                None if self.engine.state.no_undo_mode else self.engine.capture_review_undo_snapshot()
            )
            self._pending_review_card_id = int(getattr(card, "id", 0) or 0)
            self._pending_answer_feedback_event = ""
            if self.engine.state.enabled and self.engine.state.phase == "answer" and not self.engine.state.paused:
                event_key = self._feedback_event_for_ease(ease)
                if event_key:
                    self._pending_answer_feedback_event = event_key
                    self._play_feedback_event(event_key)
        else:
            self._pending_review_undo_snapshot = None
            self._pending_review_card_id = 0
            self._pending_answer_feedback_event = ""
        return ease_tuple

    def on_reviewer_did_answer_card(self, reviewer: Reviewer, card: Any, ease: int) -> None:
        event = self.engine.on_rate(int(ease))
        is_time_drain_card = (
            self._flag_for_card(card) == int(self.engine.state.time_drain_flag or 0)
            and int(self.engine.state.time_drain_flag or 0) > 0
        )
        if event and self.sprint_enabled and not is_time_drain_card:
            self.sprint_tracker.answer()
        self._queue_review_later_sync_for_card(card)
        self._flush_pending_review_later_sync_for_card(int(getattr(card, "id", 0) or 0))
        if not event:
            self._pending_review_undo_snapshot = None
            self._pending_review_card_id = 0
            self._pending_answer_feedback_event = ""
            return
        card_id = int(getattr(card, "id", 0) or 0)
        if self._pending_review_undo_snapshot is not None and card_id == self._pending_review_card_id:
            self.engine.commit_review_undo_snapshot(self._pending_review_undo_snapshot)
        self._pending_review_undo_snapshot = None
        self._pending_review_card_id = 0
        if self.engine.state.no_undo_mode:
            self._clear_anki_undo_history()
        self._finalize_rate(event)

    def on_reviewer_will_bury_card(self, card_id: int) -> None:
        reviewer = getattr(mw, "reviewer", None)
        self._queue_review_later_sync_for_card(getattr(reviewer, "card", None) if reviewer is not None else None)
        self._flush_pending_review_later_sync_for_card(card_id)
        self._handle_skip()

    def on_reviewer_will_bury_note(self, note_id: int) -> None:
        reviewer = getattr(mw, "reviewer", None)
        self._queue_review_later_sync_for_card(getattr(reviewer, "card", None) if reviewer is not None else None)
        self._flush_pending_review_later_sync()
        self._handle_skip()

    def on_state_did_undo(self, changes: Any) -> None:
        if self.engine.state.no_undo_mode:
            self.engine.notify_undo_blocked()
            self._sync_no_undo_guard()
            self._push_state(only_if_changed=False)
            return
        if not is_review_undo(getattr(mw, "col", None), changes):
            return
        if self.sprint_enabled:
            self.sprint_tracker.undo()
        self._apply_anki_undo_to_speed_streak()

    def _finish_suggestion_session(self, natural_end: bool) -> None:
        finish = self.lab.active("exit_reset") or (natural_end and self.lab.active("deck_finish"))
        state = self.engine.state
        prior_best = int(self.lab.data.get("saved_best_ms", 0))
        saved = state.lab_saved_ms
        if self.lab.active("race") and saved:
            if saved > prior_best:
                self.lab.data["saved_best_ms"] = saved
                self.lab.save()
        state.lab_saved_ms = 0
        if self.engine.trial_bank:
            state.lab_bank_ms = 120000
            state.bank_expired = False
        if not finish or (not state.streak and not self.run_history.active):
            if self.engine._review_undo_stack and saved > prior_best and self.lab.active("race"):
                self.engine._review_undo_stack[-1].finished_lab_run = (0, {}, prior_best)
            return
        active = self.run_history.export_active()
        run_id = self._complete_active_run("deck-complete" if natural_end else "left-review")
        if self.engine._review_undo_stack:
            self.engine._review_undo_stack[-1].finished_lab_run = (run_id, active, prior_best)
        self.engine.hard_reset()
        self._last_nonce_sent = -1
        self._save_persisted_settings()

    def on_state_did_change(self, new_state: str, old_state: str) -> None:
        if old_state == "review" and new_state in ("deckBrowser", "overview"):
            self._trial_observed_flag = None
            natural_end = new_state == "overview" and self._trial_queue_empty
            self._trial_queue_empty = False
            self._finish_suggestion_session(natural_end)
        self._review_entry_free_card_pending = review_entry_allowance_after_state_change(
            self._review_entry_free_card_pending,
            new_state=new_state,
            old_state=old_state,
        )
        self._sync_no_undo_guard()

    def on_state_shortcuts_will_change(self, state: Any, shortcuts: list[tuple[str, Any]]) -> None:
        if str(state) != "review":
            return
        if self.pause_shortcut_mode == PAUSE_SHORTCUT_MODE_SPLIT:
            shortcuts.append((self.pause_shortcut_display(), self._on_pause_only_shortcut))
            shortcuts.append((self.unpause_shortcut_display(), self._on_unpause_only_shortcut))
        else:
            shortcuts.append((self.pause_shortcut_display(), self._on_pause_shortcut))
        speed_streak_keys = self._configured_review_shortcut_keys()
        anki_undo_key = QKeySequence("u").toString().casefold()
        if self.engine.state.no_undo_mode:
            if anki_undo_key not in speed_streak_keys:
                shortcuts.append(("u", self._on_no_undo_shortcut))
            shortcuts.append((QKeySequence(QKeySequence.StandardKey.Undo), self._on_no_undo_shortcut))
            QTimer.singleShot(0, self._claim_no_undo_shortcuts)
        shortcuts.append((self.shortcut_label("boost"), self._on_time_boost_shortcut))
        self._schedule_time_boost_shortcut_health_check()

    def _start_timer(self) -> None:
        # This is UI state, not a collection operation. A parented QTimer stays
        # valid while the main window exists and does not ask Anki's progress
        # manager to run while the collection is still unloaded at startup.
        self._timer = QTimer(mw)
        self._timer.setInterval(100)
        self._timer.timeout.connect(self._on_tick)
        self._timer.start()

    def _countdown_audio_phase_signature(self) -> str:
        state = self.engine.state
        return "|".join(
            (
                str(state.current_card_id or ""),
                str(state.phase or "idle"),
                str(int(state.phase_start_epoch_ms or 0)),
            )
        )

    def _countdown_audio_is_active(self) -> bool:
        state = self.engine.state
        return bool(
            getattr(mw, "state", "") == "review"
            and state.enabled
            and state.visuals_enabled
            and state.audio_enabled
            and state.countdown_audio_enabled
            and state.synced
            and state.phase in {"question", "answer"}
            and state.phase_start_epoch_ms > 0
            and state.phase_limit_ms > 0
            and not state.paused
            and not state.time_drain_auto_paused
            and not (state.phase == "question" and state.first_card_free)
            and state.current_timer_policy_mode != TIMER_POLICY_NO_TIMEOUT
            and bool(state.countdown_audio_file)
        )

    def _cancel_countdown_audio(self, *, stop_sound: bool = False) -> None:
        if self._countdown_cue_timer.isActive():
            self._countdown_cue_timer.stop()
        self._countdown_cue_pending = None
        if stop_sound:
            self.audio_feedback.stop_timed()
            self._stop_web_audio_feedback("countdown")

    def _reset_countdown_audio_phase(self, phase_key: str = "") -> None:
        # A card/phase change invalidates pending ticks, but it must not clip a
        # cue that has already started. Explicit pause/disable/timeout paths
        # still call _cancel_countdown_audio(stop_sound=True).
        self._cancel_countdown_audio(stop_sound=False)
        self._countdown_cue_phase_key = str(phase_key or "")
        self._countdown_cue_fired_seconds.clear()
        self._countdown_warning_cycle_active = False

    def _sync_countdown_audio(self) -> None:
        if not self._countdown_audio_is_active():
            self._cancel_countdown_audio(stop_sound=True)
            return

        state = self.engine.state
        phase_key = self._countdown_audio_phase_signature()
        if phase_key != self._countdown_cue_phase_key:
            self._reset_countdown_audio_phase(phase_key)

        selected = self.audio_feedback.normalize_file(state.countdown_audio_file)
        if not selected:
            self._cancel_countdown_audio(stop_sound=True)
            return
        state.countdown_audio_file = selected
        selected_path = self.audio_feedback.resolve_path(selected)
        if selected_path is not None and (not native_audio_enabled() or selected_path.suffix.lower() != ".wav"):
            self._prepare_web_audio_feedback(selected)
        else:
            self.audio_feedback.prepare_timed(selected, state.countdown_audio_volume)

        now_ms = int(time.time() * 1000)
        remaining_ms = self._raw_timer_remaining_ms(now_ms)
        warning_seconds = normalize_countdown_warning_seconds(state.countdown_warning_seconds)
        alignment_ms = normalize_countdown_alignment_ms(state.countdown_audio_alignment_ms)
        warning_cycle_limit = (warning_seconds * 1000) + alignment_ms
        in_warning_cycle = 0 < remaining_ms <= warning_cycle_limit
        if self._countdown_warning_cycle_active and not in_warning_cycle:
            # A boost can carry the timer back out of the warning range. The
            # next descent is a fresh warning cycle and should tick again.
            self._countdown_cue_fired_seconds.clear()
        self._countdown_warning_cycle_active = in_warning_cycle

        schedule = next_countdown_cue(
            remaining_ms=remaining_ms,
            warning_seconds=warning_seconds,
            alignment_ms=alignment_ms,
            fired_seconds=self._countdown_cue_fired_seconds,
        )
        if schedule is None:
            self._cancel_countdown_audio(stop_sound=False)
            return

        launch_epoch_ms = now_ms + schedule.delay_ms
        pending = self._countdown_cue_pending
        if (
            pending is not None
            and pending[0] == phase_key
            and pending[1].second == schedule.second
            and abs(pending[2] - launch_epoch_ms) <= 25
        ):
            return
        self._cancel_countdown_audio(stop_sound=False)
        self._countdown_cue_pending = (phase_key, schedule, launch_epoch_ms)
        self._countdown_cue_timer.start(max(0, int(schedule.delay_ms)))

    def _on_countdown_cue_due(self) -> None:
        pending = self._countdown_cue_pending
        self._countdown_cue_pending = None
        if pending is None or not self._countdown_audio_is_active():
            return
        phase_key, schedule, _launch_epoch_ms = pending
        if phase_key != self._countdown_audio_phase_signature():
            return

        state = self.engine.state
        remaining_ms = self._raw_timer_remaining_ms(int(time.time() * 1000))
        alignment_ms = normalize_countdown_alignment_ms(state.countdown_audio_alignment_ms)
        expected_launch_remaining = (schedule.second * 1000) + alignment_ms
        # Do not burst stale sounds after sleep, a debugger pause, or a busy UI.
        if remaining_ms < (schedule.second * 1000) - 140 or remaining_ms > expected_launch_remaining + 300:
            self._countdown_cue_fired_seconds.add(schedule.second)
            self._sync_countdown_audio()
            return

        self._countdown_cue_fired_seconds.add(schedule.second)
        self.preview_countdown_audio(
            state.countdown_audio_file,
            state.countdown_audio_volume,
        )
        self._sync_countdown_audio()

    def _on_pause_shortcut(self) -> None:
        if getattr(mw, "state", "") != "review":
            return
        event = self.engine.toggle_pause()
        if event:
            if self.sprint_enabled:
                self.sprint_tracker.reset()
            self._track_manual_pause_event(event)
            self._push_state(only_if_changed=False)

    def _on_pause_only_shortcut(self) -> None:
        if getattr(mw, "state", "") != "review" or self.engine.state.paused:
            return
        event = self.engine.toggle_pause()
        if event:
            if self.sprint_enabled:
                self.sprint_tracker.reset()
            self._track_manual_pause_event(event)
            self._push_state(only_if_changed=False)

    def _on_unpause_only_shortcut(self) -> None:
        if getattr(mw, "state", "") != "review" or not self.engine.state.paused:
            return
        event = self.engine.toggle_pause()
        if event:
            if self.sprint_enabled:
                self.sprint_tracker.reset()
            self._track_manual_pause_event(event)
            self._push_state(only_if_changed=False)

    def _on_time_boost_shortcut(self) -> None:
        if getattr(mw, "state", "") != "review":
            return
        self._use_time_boost()

    def _use_time_boost(self) -> None:
        event = self.engine.use_time_boost()
        if not event:
            self.engine.notify_time_boost_unavailable()
            self._push_state(only_if_changed=False)
            return
        self._play_feedback_event("sync")
        self._push_state(only_if_changed=False)

    def _set_focus_rule(self, rule: str, enabled: bool) -> None:
        previous_no_undo_mode = bool(self.engine.state.no_undo_mode)
        event = self.engine.set_focus_rule(rule, enabled)
        if not event:
            return
        if self.engine.state.no_undo_mode and not previous_no_undo_mode:
            self._clear_anki_undo_history()
        self._sync_no_undo_guard()
        self._refresh_review_shortcuts()
        self._save_persisted_settings()
        self._push_state(only_if_changed=False)

    def _on_no_undo_shortcut(self) -> None:
        if getattr(mw, "state", "") != "review" or not self.engine.state.no_undo_mode:
            return
        self.engine.notify_undo_blocked()
        self._push_state(only_if_changed=False)

    def _clear_anki_undo_history(self) -> None:
        self.engine.clear_review_undo_history()
        collection = getattr(mw, "col", None)
        if collection is not None:
            for method_name in ("clear_undo", "clearUndo"):
                clear_undo = getattr(collection, method_name, None)
                if callable(clear_undo):
                    try:
                        clear_undo()
                    except Exception:
                        pass
                    break
        self._sync_no_undo_guard()

    def _sync_no_undo_guard(self) -> None:
        action = getattr(getattr(mw, "form", None), "actionUndo", None)
        active = bool(self.engine.state.no_undo_mode and getattr(mw, "state", "") == "review")
        if action is None:
            self._undo_action_guarded = active
            return
        if active and not self._undo_action_guarded:
            try:
                action.setEnabled(False)
                action.setText("Undo (No Undo mode)")
            except Exception:
                pass
            self._undo_action_guarded = True
        elif not active and self._undo_action_guarded:
            self._undo_action_guarded = False
            update_actions = getattr(mw, "update_undo_actions", None)
            if callable(update_actions):
                try:
                    update_actions()
                except Exception:
                    pass

    def _schedule_time_boost_shortcut_health_check(self) -> None:
        self._boost_shortcut_healthy = False
        QTimer.singleShot(0, self._claim_time_boost_shortcut)
        QTimer.singleShot(120, self._claim_time_boost_shortcut)

    def _claim_time_boost_shortcut(self) -> bool:
        if getattr(mw, "state", "") != "review":
            self._boost_shortcut_healthy = False
            return False
        claimed = QKeySequence(self.shortcut_label("boost")).toString().casefold()
        if not claimed:
            self._boost_shortcut_healthy = False
            return False
        matched = 0
        for shortcut in list(getattr(mw, "stateShortcuts", []) or []):
            try:
                if shortcut.key().toString().casefold() != claimed:
                    continue
                try:
                    shortcut.activated.disconnect()
                except Exception:
                    pass
                shortcut.activated.connect(self._on_time_boost_shortcut)
                try:
                    shortcut.activatedAmbiguously.disconnect()
                except Exception:
                    pass
                try:
                    shortcut.activatedAmbiguously.connect(self._on_time_boost_shortcut)
                except Exception:
                    pass
                shortcut.setEnabled(True)
                matched += 1
            except Exception:
                continue
        self._boost_shortcut_healthy = matched > 0
        self._boost_shortcut_last_key = claimed
        if matched:
            self._boost_shortcut_claim_count += matched
        return self._boost_shortcut_healthy

    def _configured_review_shortcut_keys(self) -> set[str]:
        keys = {
            QKeySequence(self.pause_shortcut_display()).toString().casefold(),
            QKeySequence(self.shortcut_label("boost")).toString().casefold(),
        }
        if self.pause_shortcut_mode == PAUSE_SHORTCUT_MODE_SPLIT:
            keys.add(QKeySequence(self.unpause_shortcut_display()).toString().casefold())
        return {key for key in keys if key}

    def _claim_no_undo_shortcuts(self) -> None:
        if getattr(mw, "state", "") != "review" or not self.engine.state.no_undo_mode:
            return
        speed_streak_keys = self._configured_review_shortcut_keys()
        claimed = {
            QKeySequence(QKeySequence.StandardKey.Undo).toString().casefold(),
        }
        anki_undo_key = QKeySequence("u").toString().casefold()
        if anki_undo_key not in speed_streak_keys:
            claimed.add(anki_undo_key)
        for shortcut in list(getattr(mw, "stateShortcuts", []) or []):
            try:
                if shortcut.key().toString().casefold() not in claimed:
                    continue
                try:
                    shortcut.activated.disconnect()
                except Exception:
                    pass
                shortcut.activated.connect(self._on_no_undo_shortcut)
                shortcut.setEnabled(True)
            except Exception:
                continue

    def _apply_anki_undo_to_speed_streak(self) -> None:
        snapshot = self.engine._review_undo_stack[-1] if self.engine._review_undo_stack else None
        if not self.engine.undo_last_review():
            return
        if snapshot and snapshot.finished_lab_run:
            run_id, active, previous_best = snapshot.finished_lab_run
            if run_id:
                self.stats_store.delete_speed_streak_run(run_id)
                self.run_history.active = active
            if self.lab.authorized and self.lab.data.get("saved_best_ms", 0) != previous_best:
                self.lab.data["saved_best_ms"] = previous_best
                self.lab.save()
        if self._recorded_review_event_ids:
            self.stats_store.delete_review_event(self._recorded_review_event_ids.pop())
        if not self.developer_mode_enabled:
            self.run_history.observe_undo(self.engine.state)
        self._last_nonce_sent = -1
        if getattr(mw, "state", "") == "review":
            self._last_reviewer_signature = ""
            self._sync_reviewer_surface()
        self._push_state(only_if_changed=False)

    def _on_tick(self) -> None:
        self._sync_paused_answer_key_blocker()
        self._sync_no_undo_guard()
        if getattr(mw, "state", "") != "review":
            self._handle_non_review_state()
            return

        self._handle_review_state()
        self._sync_live_flag_state()
        self._sync_countdown_audio()
        self._check_deadline()

    def _check_deadline(self) -> None:
        streak_before_timeout = int(self.engine.state.streak or 0)
        event = self.engine.check_timeout()
        if event:
            if event == "timeout" and streak_before_timeout > 0 and not self.developer_mode_enabled:
                self._complete_active_run("timeout")
            if event == "timeout" and self.sprint_enabled:
                self.sprint_tracker.reset()
            self._play_feedback_event("timeout")
            self._push_state(only_if_changed=False)

    def _handle_non_review_state(self) -> None:
        self._reset_countdown_audio_phase()
        self._review_entry_free_card_pending = True
        self._sprint_time_drain_end_phase = False
        self._restore_deferred_time_drain_cards()
        self._flush_pending_review_later_sync()
        self._flush_requested_deck_browser_refresh()
        if not self._non_review_surface_applied:
            if self.sprint_enabled:
                self.sprint_tracker.reset()
            self._sprint_free_question_card_id = ""
            self._set_sidebar_hidden(True)
            if self.display_mode == DISPLAY_MODE_COMPATIBILITY and self._compatibility_review_layout_active:
                self._restore_pre_compatibility_main_geometry()
                self._compatibility_review_layout_active = False
            self._hide_card_timer()
            self._last_reviewer_signature = ""
            self._last_reduced_live_update_bucket = None
            self._non_review_surface_applied = True
        state = self.engine.state
        self.run_history.begin_review_exit()
        self.engine._clear_time_drain_auto_pause()
        self.engine.set_pause_stat_tracking_active(False)
        if (
            not self._auto_paused_for_non_review
            and state.synced
            and state.phase != "idle"
            and not state.paused
            and state.phase_limit_ms > 0
            and state.visuals_enabled
        ):
            event = self.engine.toggle_pause(count_in_stats=False)
            if event:
                self._auto_paused_for_non_review = True
                self._push_state(only_if_changed=False)

    def _handle_review_state(self) -> None:
        self._non_review_surface_applied = False
        self.run_history.end_review_exit()
        self._schedule_display_mode_prompt_if_needed()
        self._set_sidebar_hidden(False)
        # If review re-entry or question sync already cleared the paused state, the
        # non-review auto-pause marker is stale and should not consume the user's
        # next manual pause action.
        if self._auto_paused_for_non_review and not self.engine.state.paused:
            self._auto_paused_for_non_review = False
        if self._auto_paused_for_non_review and self.engine.state.paused:
            if not self.engine.state.enabled or not self.engine.state.visuals_enabled:
                return
            event = self.engine.toggle_pause()
            self._auto_paused_for_non_review = False
            if event:
                self._push_state(only_if_changed=False)
            return
        self.engine.set_pause_stat_tracking_active(True)

    def _sync_live_flag_state(self) -> None:
        reviewer = getattr(mw, "reviewer", None)
        card = getattr(reviewer, "card", None) if reviewer else None
        if card is None:
            return
        next_flag = self._flag_for_card(card)
        is_time_drain_card = (
            next_flag > 0 and next_flag == int(self.engine.state.time_drain_flag or 0)
        )
        if self.sprint_enabled:
            self.sprint_tracker.set_time_drain(
                is_time_drain_card,
                str(getattr(card, "id", "") or ""),
            )
        previous_flag = int(self.engine.state.current_card_flag or 0)
        event = self.engine.on_flag_changed(card_flag=next_flag)
        if next_flag != previous_flag:
            if self._time_drain_timer_override_enabled():
                self.engine.set_current_timer_policy(**self._timer_policy_for_card(card))
                time_drain_flag = int(getattr(self.engine.state, "time_drain_flag", 0) or 0)
                if time_drain_flag in {previous_flag, next_flag}:
                    self.engine.restart_current_phase_timer()
            self._queue_review_later_sync_for_card(card, current_flag=next_flag)
        if self.sprint_enabled:
            self.sprint_tracker.set_time_drain_paused(is_time_drain_card)
        if event:
            self._push_state(only_if_changed=False)

    def _trial_flag_operation(self, changes, initiator) -> None:
        if not getattr(changes, "card", False):
            return
        self._review_later_moves()

    def _review_later_moves(self) -> None:
        from aqt.operations import CollectionOp
        from html import escape
        moves, col = self.moves, mw.col
        if not col or not self.lab.active("move_flag") or moves.busy:
            return
        configured = int(self.engine.state.review_later_flag or 0)
        observed = self._trial_observed_flag
        actions = moves.transitions(col, configured)
        if observed and getattr(mw, "state", "") == "review":
            cid, prior = observed
            current = getattr(mw.reviewer, "card", None)
            if current and current.id == cid:
                from anki.errors import NotFoundError
                try:
                    card = col.get_card(cid)
                except NotFoundError:
                    self._trial_observed_flag = None
                    card = None
            else:
                card = None
            if card is not None:
                flag = self._flag_for_card(card)
                self._trial_observed_flag = (cid, flag)
                if configured and prior != flag and flag == configured and not card.odid:
                    actions.append((cid, card.did, self.lab.data.get("deck_id"), flag, False))
        if not actions or not queue_changes_allowed(col):
            return
        step = col.undo_status().last_step
        notices = []
        def run(collection):
            from anki.collection import OpChanges
            if moves is not self.moves or collection is not col:
                return OpChanges()
            changes, messages = moves.perform(collection, actions, step)
            notices.extend(messages)
            return changes

        def done(_changes):
            moves.busy = False
            if moves is not self.moves:
                return
            messages = [escape(text) for text, moved in notices
                        if not moved or self.lab.data.get("confirm_move", True)]
            if messages:
                tooltip("<br>".join(dict.fromkeys(messages)), parent=mw)

        def failed(error):
            moves.busy = False
            tooltip("Review Later could not complete the move. Check Browse. " + escape(str(error)), parent=mw)

        moves.busy = True
        CollectionOp(mw, run).success(done).failure(failed).run_in_background(initiator=moves)

    def _sync_reviewer_surface(self) -> None:
        reviewer = getattr(mw, "reviewer", None)
        card = getattr(reviewer, "card", None) if reviewer else None
        if reviewer is None or card is None:
            return

        card_id = str(getattr(card, "id", "") or "")
        if not card_id:
            return

        side = str(getattr(reviewer, "state", "") or "question").lower()
        if side not in {"question", "answer"}:
            side = "question"

        signature = f"{card_id}:{side}"
        if signature == self._last_reviewer_signature:
            return

        self._last_reviewer_signature = signature
        if side == "answer":
            self._handle_answer_shown(reviewer)
            return
        self._handle_question_shown(reviewer)

    def _reconfigure_side_panel_if_reviewing(self) -> None:
        self._last_reviewer_signature = ""
        if getattr(mw, "state", "") == "review":
            self._sync_reviewer_surface()
            self._schedule_sidebar_state_push()

    def _handle_question_shown(self, reviewer: Reviewer) -> None:
        self._schedule_display_mode_prompt_if_needed()
        self._ensure_display_surface(reviewer)
        card = getattr(reviewer, "card", None)
        if card is None:
            return
        card_flag = self._flag_for_card(card)
        if self.lab.active("move_flag") and (not self._trial_observed_flag or self._trial_observed_flag[0] != card.id):
            self._trial_observed_flag = (card.id, card_flag)
        self._queue_review_later_sync_for_card(card, current_flag=card_flag)
        # A visible blue Review Later card should count immediately.  Waiting
        # for an answer/transition made the daily queue fragile when a review
        # session exited early or a later hook did not run.
        if card_flag == int(self.engine.state.review_later_flag or 0):
            self._flush_pending_review_later_sync_for_card(int(getattr(card, "id", 0) or 0))
        deck_name = self._deck_name_for_card(card)
        card_id = str(getattr(card, "id", "") or "")
        free_entry_question = bool(
            self._review_entry_free_card_pending
            and self.engine.state.free_first_card_on_review_entry
        )
        event = self.engine.sync_visible_question_surface(
            card_id=card_id,
            deck_name=deck_name,
            card_flag=card_flag,
            timer_policy=self._timer_policy_for_card(card),
            review_entry=self._review_entry_free_card_pending,
        )
        self._review_entry_free_card_pending = False
        if event == "sync":
            self._play_feedback_event("sync")
        self._sync_countdown_audio()
        if free_entry_question:
            self._sprint_free_question_card_id = card_id
        if self._sprint_time_drain_end_phase and self.sprint_enabled:
            self.sprint_tracker.finish_for_time_drain_review()
        elif (
            card_id != self._sprint_free_question_card_id
            and self.sprint_enabled
            and self.engine.state.enabled
            and self.engine.state.visuals_enabled
            and not self.engine.state.paused
            and not self.engine.card.question_free
            and card_flag != int(self.engine.state.time_drain_flag or 0)
            and not settings_dialog_is_visible()
            and not self._sprint_time_drain_end_phase
        ):
            self.sprint_tracker.start()
        self._push_state(only_if_changed=False)
        self._restore_review_focus()

    def _handle_answer_shown(self, reviewer: Reviewer) -> None:
        self._ensure_display_surface(reviewer)
        card = getattr(reviewer, "card", None)
        if card is None:
            return
        if self.engine.trial_bank:
            self._check_deadline()
        event = self.engine.sync_visible_answer_surface(
            card_id=str(card.id),
            deck_name=self._deck_name_for_card(card),
            card_flag=self._flag_for_card(card),
            timer_policy=self._timer_policy_for_card(card),
        )
        if event == "reveal":
            self._play_feedback_event("reveal")
            self._sync_countdown_audio()
            # Updating records, serializing the complete panel payload, and
            # evaluating it in two webviews is substantially heavier than the
            # phase/audio transition. Keep it out of the answer's paint frame.
            QTimer.singleShot(
                ANSWER_SHOWN_PANEL_UPDATE_DELAY_MS,
                lambda: self._push_state(only_if_changed=False),
            )
        self._restore_review_focus()

    def _finalize_rate(self, event: str) -> None:
        metrics = self.engine.take_last_review_metrics()
        if metrics:
            event_id = self.stats_store.record_review(
                card_id=int(metrics.get("card_id", 0) or 0),
                deck_name=str(metrics.get("deck_name", "") or ""),
                active_ms=int(metrics.get("active_ms", 0) or 0),
                ease=int(metrics.get("ease", 0) or 0),
                correct=int(metrics.get("correct", 0) or 0),
            )
            if event_id > 0:
                self._recorded_review_event_ids.append(event_id)
            if not self.developer_mode_enabled and not metrics.get("bank_expired"):
                self.run_history.observe_answer(
                    self.engine.state,
                    active_ms=int(metrics.get("active_ms", 0) or 0),
                )
        resolved_event_key = self._resolved_feedback_event_key(event)
        if resolved_event_key and resolved_event_key != self._pending_answer_feedback_event:
            self._play_feedback_event(resolved_event_key)
        self._pending_answer_feedback_event = ""
        self._push_state(only_if_changed=False)

    def _handle_skip(self) -> None:
        event = self.engine.on_skip()
        if event == "skip":
            if self.sprint_enabled:
                self.sprint_tracker.reset()
            self._play_feedback_event("skip")
            self._push_state(only_if_changed=False)

    def _feedback_event_for_ease(self, ease: int) -> str:
        return {1: "again", 2: "hard", 3: "good", 4: "easy"}.get(int(ease or 0), "")

    def _resolved_feedback_event_key(self, event: str) -> str:
        if event == "again-on-time":
            return "hard"
        if event in {"again", "hard", "good", "easy"}:
            return event
        return ""

    def _queue_review_later_sync_for_card(self, card: Any, *, current_flag: int | None = None) -> None:
        if card is None:
            return
        card_id = int(getattr(card, "id", 0) or 0)
        if card_id <= 0:
            return
        pending = self._pending_review_later_sync
        if pending is not None and int(pending.get("card_id", 0) or 0) != card_id:
            self._flush_pending_review_later_sync()
        self._pending_review_later_sync = {
            "card_id": card_id,
            "note_id": self._note_id_for_card(card),
            "card_ord": self._card_ord_for_card(card),
            "current_flag": int(self._flag_for_card(card) if current_flag is None else current_flag),
            "review_later_flag": int(self.engine.state.review_later_flag or 0),
        }

    def _flush_pending_review_later_sync_for_card(self, card_id: int) -> None:
        pending = self._pending_review_later_sync
        if pending is None:
            return
        if int(pending.get("card_id", 0) or 0) != int(card_id or 0):
            return
        self._flush_pending_review_later_sync()

    def _flush_pending_review_later_sync(self) -> None:
        pending = self._pending_review_later_sync
        if pending is None:
            return
        self._pending_review_later_sync = None
        try:
            sync_review_later_membership(
                card_id=int(pending.get("card_id", 0) or 0),
                note_id=int(pending.get("note_id", 0) or 0),
                card_ord=int(pending.get("card_ord", 0) or 0),
                current_flag=int(pending.get("current_flag", 0) or 0),
                review_later_flag=int(pending.get("review_later_flag", 0) or 0),
            )
            self._request_deck_browser_refresh()
        except Exception as exc:
            # Never interrupt reviewing, but leave enough evidence to diagnose
            # persistence failures instead of silently losing daily entries.
            try:
                log_path = self.data_root / "review_later_sync.log"
                log_path.parent.mkdir(parents=True, exist_ok=True)
                with log_path.open("a", encoding="utf-8") as stream:
                    stream.write(
                        f"{time.strftime('%Y-%m-%d %H:%M:%S')} "
                        f"card_id={pending.get('card_id', 0)} {exc!r}\n"
                    )
                    stream.write(traceback.format_exc())
                    stream.write("\n")
            except Exception:
                pass

    def _push_state(self, *, only_if_changed: bool = True) -> None:
        if self._sidebar_web is None and self._review_web is None:
            return
        state = self.engine.export()
        palette = palette_for_visual(self.visual_color_palettes, self.visual_mode,
                                     legacy_colors=state.get("customColors", {}))
        if self.lab.active("single_color"):
            state["satelliteColors"] = ["blue"] * len(state.get("satelliteColors", []))
            state["lastSatelliteColor"] = "blue"
        nonce = state.get("eventNonce", -1)
        if only_if_changed and nonce == self._last_nonce_sent:
            return
        self._last_nonce_sent = nonce
        timer_display = self._build_timer_display_payload()
        effective_scoreboard_list_mode = scoreboard_list_mode_for_layout(
            self.scoreboard_layout,
            self.scoreboard_list_mode,
        )
        run_history_payload = self.run_history.display_payload(
            list_mode=effective_scoreboard_list_mode,
            purity_mode=self.scoreboard_purity,
        )
        payload = json.dumps(
            {
                **state,
                "flagPalette": get_anki_flag_palette(),
                "hapticsAvailable": int(self.haptics.available),
                "hapticsBackend": self.haptics.backend_name,
                "hapticsDiagnostics": self.haptics.diagnostics,
                "hapticPatternSequences": BROWSER_HAPTIC_PATTERN_SEQUENCES,
                "sidebarBackground": self._sidebar_background or self._default_sidebar_background(),
                "displayMode": self.display_mode,
                "inlineSide": self.inline_side,
                "sidePanelEnabled": int(self.side_panel_enabled),
                "timeDrainTimerOverrideEnabled": int(self._time_drain_timer_override_enabled()),
                "windowPositionPresets": self._window_position_presets_payload(),
                "windowPositionDefaultPresetId": self._window_position_default_preset_id,
                "visualMode": self.visual_mode,
                "visualColorPalettes": {
                    visual: dict(palette)
                    for visual, palette in self.visual_color_palettes.items()
                },
                "customColors": palette,
                "fullHistory": self.lab.active("full_history"),
                "singleColor": self.lab.options.get("color", "#397fc1") if self.lab.active("single_color") else None,
                "sphereMode": self.sphere_mode,
                "renderMode": self.render_mode,
                "crystalRotationEnabled": int(self.crystal_rotation_enabled),
                "crystalColorMode": self.crystal_color_mode,
                "shortcutBindings": self.current_shortcut_bindings(),
                "boostShortcutHealthy": int(self._boost_shortcut_healthy),
                "boostShortcutClaimCount": int(self._boost_shortcut_claim_count),
                "boostShortcutConfigured": self.shortcut_label("boost"),
                "pauseShortcut": self.pause_shortcut_display(),
                "unpauseShortcut": self.unpause_shortcut_display(),
                "pauseShortcutMode": self.pause_shortcut_mode,
                "pauseOverviewState": self._pause_overview_state(),
                "resumeRunAfterRestart": int(self.resume_run_after_restart_enabled),
                "scoreboardLayout": self.scoreboard_layout,
                "scoreboardListMode": effective_scoreboard_list_mode,
                "scoreboardOrder": self.scoreboard_order,
                "scoreboardPurity": self.scoreboard_purity,
                "scoreboardCelebrationEnabled": int(self.scoreboard_celebration_enabled),
                "scoreboardShowBestLabel": int(self.scoreboard_show_best_label),
                "scoreboardTextSize": int(self.scoreboard_text_size),
                "scoreboardColors": resolved_scoreboard_colors(
                    self._scoreboard_color_preview
                    if self._scoreboard_color_preview is not None
                    else self.scoreboard_colors
                ),
                "runHistory": run_history_payload,
                "sprintTime": self.sprint_tracker.payload() if self.sprint_enabled else {"enabled": False},
                "sprintShowRecord": int(self.sprint_show_record),
                "sprintShowPrior": int(self.sprint_show_prior),
                "sprintRecordMode": self.sprint_record_mode,
                "sprintShowTitle": int(self.sprint_show_title),
                "sprintTextSize": int(self.sprint_text_size),
                "sprintShowRecordLabel": int(self.sprint_show_record_label),
                "pauseOverviewStats": self._pause_overview_stats(),
                "labTouch": self.lab.active("touch"),
                "lightPreview": self.lab.active("light"),
                "labQuiet": self.lab.active("quiet"),
                "labSavedMs": self.engine.state.lab_saved_ms if self.lab.active("race") else None,
                "paceMs": self.engine.pace_at_side_start() if self.lab.active("saved") else None,
                "paceElapsedMs": self.engine._phase_elapsed_ms(),
                "bankMs": self.engine.state.lab_bank_ms if self.engine.trial_bank else None,
                "bankExpired": self.engine.trial_bank and self.engine.state.bank_expired,
                "bankFinal": self.engine.state.bank_final,
                "bankRecorded": not self.developer_mode_enabled,
                "showCardTimer": bool(state.get("showCardTimer") or self.engine.trial_bank or self.lab.active("saved")),
                "labRaceBestMs": self.lab.data.get("saved_best_ms", 0) if self.lab.active("race") else None,
                **timer_display,
            }
        )
        if self._sidebar_web is not None:
            self._sidebar_web.eval(f"window.SpeedStreak && window.SpeedStreak.receiveState({payload});")
        self._push_card_timer_state(payload)
        self._push_bottom_bar_pause_guard()
        self._save_persisted_settings()
        if self._uses_reduced_render_timing():
            self._last_reduced_live_update_bucket = self._current_reduced_live_update_bucket()
        else:
            self._last_reduced_live_update_bucket = None

    def _pause_overview_stats(self) -> dict[str, Any]:
        start_ms = int(self._pause_overview_start_ms or 0) if self._pause_overview_visible else 0
        if start_ms <= 0:
            return {"startMs": 0, "total": 0, "again": 0, "hard": 0, "good": 0, "easy": 0, "elapsedSeconds": 0}
        elapsed_seconds = max(0.0, (time.time() * 1000.0 - float(start_ms)) / 1000.0)
        db = getattr(getattr(mw, "col", None), "db", None)
        if db is None:
            return {"startMs": start_ms, "total": 0, "again": 0, "hard": 0, "good": 0, "easy": 0, "elapsedSeconds": elapsed_seconds}
        try:
            rows = db.all("select ease from revlog where id >= ?", start_ms)
        except Exception:
            return {"startMs": start_ms, "total": 0, "again": 0, "hard": 0, "good": 0, "easy": 0, "elapsedSeconds": elapsed_seconds}
        again = hard = good = easy = 0
        for row in rows or []:
            try:
                ease = int(row[0] if isinstance(row, (tuple, list)) else row)
            except Exception:
                continue
            if ease == 1:
                again += 1
            elif ease == 2:
                hard += 1
            elif ease == 3:
                good += 1
            elif ease == 4:
                easy += 1
        return {
            "startMs": start_ms,
            "total": again + hard + good + easy,
            "again": again,
            "hard": hard,
            "good": good,
            "easy": easy,
            "elapsedSeconds": elapsed_seconds,
        }

    def _pause_overview_state(self) -> dict[str, Any]:
        return {
            "visible": bool(self._pause_overview_visible),
            "startMs": int(self._pause_overview_start_ms or 0),
        }

    def _uses_reduced_render_timing(self) -> bool:
        return self.visual_mode in {VISUAL_MODE_LIGHTWEIGHT_ROWS, VISUAL_MODE_NUMBER_ONLY} or self.render_mode == RENDER_MODE_ULTRA_LOW_RESOURCE

    def _current_reduced_live_update_bucket(self) -> int:
        return int(time.monotonic() / 0.5)

    def _should_push_live_update(self) -> bool:
        return False

    def _timer_display_step_ms(self) -> int:
        if self.visual_mode in {VISUAL_MODE_LIGHTWEIGHT_ROWS, VISUAL_MODE_NUMBER_ONLY}:
            return 100
        return 500 if self.render_mode == RENDER_MODE_ULTRA_LOW_RESOURCE else 100

    def _raw_timer_remaining_ms(self, now_ms: int) -> int:
        state = self.engine.state
        if (
            not state.enabled
            or not state.visuals_enabled
            or state.phase == "idle"
            or state.phase_start_epoch_ms <= 0
            or state.phase_limit_ms <= 0
            or (state.phase == "question" and state.first_card_free)
        ):
            return 0
        if state.paused:
            return max(0, int(state.paused_remaining_ms))
        if state.time_drain_auto_paused:
            return max(
                0,
                int(state.phase_limit_ms) - int(state.time_drain_auto_pause_elapsed_ms),
            )
        return max(0, int(state.phase_limit_ms) - max(0, now_ms - int(state.phase_start_epoch_ms)))

    def _snap_timer_remaining_ms(self, remaining_ms: int, step_ms: int) -> int:
        remaining = max(0, int(remaining_ms))
        step = max(1, int(step_ms))
        if remaining <= 0:
            return 0
        return ((remaining + step - 1) // step) * step

    def _build_timer_display_payload(self) -> dict[str, Any]:
        state = self.engine.state
        now_ms = int(time.time() * 1000)
        step_ms = self._timer_display_step_ms()
        remaining_ms = self._snap_timer_remaining_ms(self._raw_timer_remaining_ms(now_ms), step_ms)
        signature = "|".join(
            (
                str(state.phase or "idle"),
                str(int(state.phase_start_epoch_ms or 0)),
                str(int(state.phase_limit_ms or 0)),
                str(int(bool(state.paused))),
                str(int(bool(state.time_drain_auto_paused))),
                str(int(state.time_drain_auto_pause_elapsed_ms or 0)),
                str(int(bool(state.first_card_free))),
                str(int(step_ms)),
            )
        )
        anchor_ms = now_ms
        if signature == self._last_timer_display_signature and remaining_ms == self._last_timer_display_remaining_ms:
            anchor_ms = self._last_timer_display_anchor_ms or now_ms
        else:
            self._last_timer_display_signature = signature
            self._last_timer_display_remaining_ms = remaining_ms
            self._last_timer_display_anchor_ms = now_ms
        return {
            "timerDisplayNowEpochMs": anchor_ms,
            "timerDisplayRemainingMs": remaining_ms,
            "timerDisplayStepMs": step_ms,
            "timerDisplaySecondsText": f"{remaining_ms / 1000:.1f}",
        }

    def _ensure_display_surface(self, reviewer: Reviewer) -> None:
        if self.display_mode == DISPLAY_MODE_COMPATIBILITY:
            self._ensure_floating_sidebar(reviewer)
            return
        if not self.side_panel_enabled:
            if self._sidebar_container is not None:
                self._detach_inline_sidebar()
            self._sidebar_web = None
            self._review_web = getattr(reviewer, "web", None)
            return
        self._ensure_inline_sidebar(reviewer)
        if self._sidebar_container is None and getattr(reviewer, "web", None) is not None:
            # Some host layouts (notably packaged Linux builds) lack an
            # insertable review slot. Keep the card timer and offer recovery.
            self._review_web = reviewer.web
            if not getattr(self, "_missing_layout_notice", False):
                self._missing_layout_notice = True
                tooltip("Inline pane unavailable. Try Visuals → Display mode → Compatibility Window.")

    def _ensure_inline_sidebar(self, reviewer: Reviewer) -> None:
        review_web = getattr(reviewer, "web", None)
        if review_web is None:
            return

        existing_parent = review_web.parentWidget()
        if existing_parent is not None and existing_parent.objectName() == INLINE_CONTAINER_OBJECT_NAME:
            existing_sidebar = existing_parent.findChild(AnkiWebView, INLINE_SIDEBAR_OBJECT_NAME)
            self._sidebar_container = existing_parent
            self._sidebar_web = existing_sidebar
            self._review_web = review_web
            self._apply_inline_side_position()
            self._apply_sidebar_width()
            self._restore_review_focus()
            return

        if self._sidebar_web is not None and self._sidebar_container is not None:
            if self._sidebar_container.parentWidget() is not None:
                return
            self._sidebar_container = None
            self._sidebar_web = None

        if self._floating_window is not None:
            self._floating_window.hide()

        host = review_web.parentWidget()
        if host is None or host.layout() is None or not hasattr(host.layout(), "insertWidget"):
            return

        host_layout = host.layout()
        index = host_layout.indexOf(review_web)
        if index < 0:
            return

        host_layout.removeWidget(review_web)

        container = QWidget(host)
        container.setObjectName(INLINE_CONTAINER_OBJECT_NAME)
        container.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Expanding)
        container.setMinimumHeight(0)
        container.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        layout = QHBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        from .pane_controls import PaneDivider
        self._pane_divider = PaneDivider(container, self)
        sidebar_web = AnkiWebView(container)
        sidebar_web.setObjectName(INLINE_SIDEBAR_OBJECT_NAME)
        sidebar_web.setFixedWidth(SIDEBAR_EXPANDED_WIDTH)
        sidebar_web.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        sidebar_web.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Expanding)
        sidebar_web.setMinimumHeight(0)

        review_web.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        review_web.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        review_web.setMinimumHeight(0)
        sidebar_web.stdHtml(self._sidebar_html())

        if self.inline_side == "right":
            layout.addWidget(review_web, 1)
            layout.addWidget(self._pane_divider.gap)
            layout.addWidget(sidebar_web, 0)
        else:
            layout.addWidget(sidebar_web, 0)
            layout.addWidget(self._pane_divider.gap)
            layout.addWidget(review_web, 1)
        host_layout.insertWidget(index, container, 1)

        self._sidebar_container = container
        self._sidebar_web = sidebar_web
        self._review_web = review_web
        self._apply_sidebar_width()
        self._schedule_sidebar_state_push()
        self._restore_review_focus()

    def _apply_inline_side_position(self) -> None:
        if self._sidebar_container is None or self._sidebar_web is None or self._review_web is None:
            return
        layout = self._sidebar_container.layout()
        if not isinstance(layout, QHBoxLayout):
            return
        if layout.indexOf(self._sidebar_web) == (2 if self.inline_side == "right" else 0):
            return
        layout.removeWidget(self._sidebar_web)
        layout.removeWidget(self._pane_divider.gap)
        layout.removeWidget(self._review_web)
        if self.inline_side == "right":
            layout.addWidget(self._review_web, 1)
            layout.addWidget(self._pane_divider.gap)
            layout.addWidget(self._sidebar_web, 0)
        else:
            layout.addWidget(self._sidebar_web, 0)
            layout.addWidget(self._pane_divider.gap)
            layout.addWidget(self._review_web, 1)
        self._sidebar_container.updateGeometry()
        self._sidebar_container.update()
        self._restore_review_focus()

    def _ensure_floating_sidebar(self, reviewer: Reviewer) -> None:
        review_web = getattr(reviewer, "web", None)
        if review_web is None:
            return

        surface_changed = False

        existing_parent = review_web.parentWidget()
        if existing_parent is not None and existing_parent.objectName() == INLINE_CONTAINER_OBJECT_NAME:
            self._sidebar_container = existing_parent
            self._sidebar_web = existing_parent.findChild(AnkiWebView, INLINE_SIDEBAR_OBJECT_NAME)
            self._review_web = review_web

        if self._sidebar_container is not None:
            self._detach_inline_sidebar()

        self._review_web = review_web
        entering_review_layout = not self._compatibility_review_layout_active
        if entering_review_layout:
            self._remember_pre_compatibility_main_geometry()

        if self._floating_window is None:
            window = FloatingSidebarWindow(self._on_floating_geometry_changed, self._restore_main_window_focus)
            window.web.stdHtml(self._sidebar_html())
            self._floating_window = window
            surface_changed = True
        if self._floating_window is not None and entering_review_layout:
            self._restore_or_place_floating_window()
            self._compatibility_review_layout_active = True
            surface_changed = True
        if self._floating_window is not None:
            self._sidebar_web = self._floating_window.web
            if self._floating_window.isMinimized():
                # While reviewing, only the user may restore this window.
                if not entering_review_layout:
                    return
                self._floating_window.showNormal()
                surface_changed = True
            if not self._floating_window.isVisible():
                self._floating_window.show()
                surface_changed = True
        if surface_changed:
            self._schedule_sidebar_state_push()

    def _set_sidebar_hidden(self, hidden: bool) -> None:
        if self.display_mode == DISPLAY_MODE_COMPATIBILITY:
            self._set_floating_sidebar_hidden(hidden)
            return
        if self._sidebar_web is None:
            return
        hidden = bool(hidden)
        if self._last_inline_sidebar_web is self._sidebar_web and self._last_inline_sidebar_hidden is hidden:
            return
        self._sidebar_web.setVisible(not hidden)
        if not hidden:
            self._apply_sidebar_width()
        else:
            self._sidebar_web.setFixedWidth(0)
            if self._sidebar_container is not None:
                self._pane_divider.sync(False)
        action = "add" if hidden else "remove"
        try:
            self._sidebar_web.eval(
                f"""
                (() => {{
                  const node = document.getElementById("speed-streak-sidebar");
                  if (node) {{
                    node.classList.{action}("hidden");
                  }}
                }})()
                """
            )
        except Exception:
            pass
        self._last_inline_sidebar_web = self._sidebar_web
        self._last_inline_sidebar_hidden = hidden

    def _set_floating_sidebar_hidden(self, hidden: bool) -> None:
        if self._floating_window is None:
            return
        if hidden:
            if not self._floating_window.isMinimized():
                self._floating_geometry = self._floating_window.export_geometry() or self._floating_geometry
            self._floating_window.hide()
            return
        if self._floating_window.isMinimized():
            return
        if not self._floating_window.isVisible():
            self._floating_window.show()

    def _sidebar_html(self) -> str:
        css_link = (
            f'<link rel="stylesheet" href="{_web_asset_url("web", "overlay.css")}">'
            if _web_asset_exists("web", "overlay.css")
            else ""
        )
        js_tag = (
            f'<script src="{_web_asset_url("web", "overlay.js")}"></script>'
            if _web_asset_exists("web", "overlay.js")
            else ""
        )
        inline_css = "" if css_link else _read_web_asset("web", "overlay.css")
        inline_js = "" if js_tag else _read_web_asset("web", "overlay.js")
        return f"""
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  {css_link}
  <style>
    html, body {{
      margin: 0;
      width: 100%;
      height: 100vh;
      min-height: 100vh;
      overflow: hidden;
      background: transparent;
    }}
    body {{
      position: relative;
    }}
    {inline_css}
  </style>
</head>
<body>
  <script>
    (() => {{
      const renderSidebarError = (message) => {{
        const existing = document.getElementById("speed-streak-bootstrap-error");
        if (existing) {{
          existing.textContent = message;
          return;
        }}
        const node = document.createElement("div");
        node.id = "speed-streak-bootstrap-error";
        node.style.cssText = "box-sizing:border-box;margin:12px;padding:12px;border-radius:12px;background:rgba(120,20,40,0.92);color:#fff3f5;font:12px/1.4 -apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;white-space:pre-wrap;";
        node.textContent = message;
        (document.body || document.documentElement).appendChild(node);
      }};
      window.addEventListener("error", (event) => {{
        const details = event && event.error && event.error.stack ? event.error.stack : (event && event.message ? event.message : "Unknown sidebar error");
        renderSidebarError(`Speed Streak sidebar error\\n${{details}}`);
      }});
      window.addEventListener("unhandledrejection", (event) => {{
        const reason = event && event.reason ? (event.reason.stack || String(event.reason)) : "Unknown sidebar rejection";
        renderSidebarError(`Speed Streak sidebar error\\n${{reason}}`);
      }});
    }})()
  </script>
  {js_tag}
  <script>
    {inline_js}
  </script>
</body>
</html>
"""

    def _deck_name_for_card(self, card: Any) -> str:
        did = getattr(card, "odid", 0) or getattr(card, "did", 0)
        try:
            return mw.col.decks.name(did)
        except Exception:
            return "Unknown Deck"

    def _note_id_for_card(self, card: Any) -> int:
        try:
            note = card.note()
            return int(getattr(note, "id", 0) or 0)
        except Exception:
            return 0

    def _card_ord_for_card(self, card: Any) -> int:
        try:
            return int(getattr(card, "ord", 0) or 0)
        except Exception:
            return 0

    def _normalize_timer_policy_mode(self, value: object) -> str:
        normalized = str(value or TIMER_POLICY_NORMAL).strip().lower()
        if normalized in {TIMER_POLICY_EXTRA_TIME, TIMER_POLICY_NO_TIMEOUT}:
            return normalized
        return TIMER_POLICY_NORMAL

    def _timer_policy_candidate(
        self,
        *,
        source: str,
        rule: dict[str, Any],
    ) -> dict[str, Any] | None:
        if not bool(rule.get("enabled", False)):
            return None
        return {
            "source": str(source or "")[:80],
            "question_limit_ms": 0 if bool(rule.get("question_untimed", False)) else max(
                1, int(round(float(rule.get("question_seconds", 1) or 1) * 1000))
            ),
            "answer_limit_ms": 0 if bool(rule.get("answer_untimed", False)) else max(
                1, int(round(float(rule.get("answer_seconds", 1) or 1) * 1000))
            ),
        }

    def _note_for_card(self, card: Any) -> Any:
        try:
            note = card.note()
            return note
        except Exception:
            return None

    def _note_field_value(self, note: Any, field_name: str) -> str:
        if note is None:
            return ""
        try:
            value = note[field_name]
            return str(value or "")
        except Exception:
            pass
        try:
            fields = getattr(note, "items", lambda: [])()
            for name, value in fields:
                if str(name or "").strip().lower() == field_name.strip().lower():
                    return str(value or "")
        except Exception:
            pass
        try:
            keys = getattr(note, "keys", lambda: [])()
            for name in keys:
                if str(name or "").strip().lower() == field_name.strip().lower():
                    try:
                        return str(note[name] or "")
                    except Exception:
                        return ""
        except Exception:
            pass
        return ""

    def _note_tags(self, note: Any) -> set[str]:
        try:
            tags = getattr(note, "tags", []) or []
            return {str(tag or "").strip().lower() for tag in tags if str(tag or "").strip()}
        except Exception:
            return set()

    def _note_type_name(self, card: Any, note: Any) -> str:
        for source in (note, card):
            try:
                note_type = source.note_type()
                if isinstance(note_type, dict):
                    name = str(note_type.get("name", "") or "").strip()
                    if name:
                        return name
            except Exception:
                pass
        try:
            model_id = int(getattr(note, "mid", 0) or 0)
            note_type = mw.col.models.get(model_id) if model_id > 0 else None
            if isinstance(note_type, dict):
                return str(note_type.get("name", "") or "").strip()
        except Exception:
            pass
        return ""

    def _card_template_text(self, card: Any) -> str:
        parts: list[str] = []
        try:
            template = card.template()
            if isinstance(template, dict):
                parts.extend(str(template.get(key, "") or "") for key in ("qfmt", "afmt"))
        except Exception:
            pass
        try:
            note_type = card.note_type()
            templates = note_type.get("tmpls", []) if isinstance(note_type, dict) else []
            ord_value = self._card_ord_for_card(card)
            if 0 <= ord_value < len(templates):
                template = templates[ord_value]
                if isinstance(template, dict):
                    parts.extend(str(template.get(key, "") or "") for key in ("qfmt", "afmt"))
        except Exception:
            pass
        return "\n".join(parts)

    def _is_anking_one_by_one_card(self, card: Any, note: Any) -> bool:
        one_by_one = self._note_field_value(note, "One by one").strip()
        if not one_by_one:
            return False
        selected_clozes = {
            int(value)
            for value in re.findall(r"\d+", one_by_one)
            if int(value) > 0
        }
        if not selected_clozes:
            return True
        return (self._card_ord_for_card(card) + 1) in selected_clozes

    def _is_typed_answer_card(self, card: Any) -> bool:
        template_text = self._card_template_text(card).lower()
        return "{{type:" in template_text

    def _timer_policy_for_card(self, card: Any) -> dict[str, Any]:
        note = self._note_for_card(card)
        candidates: list[dict[str, Any]] = []
        time_drain_flag = int(getattr(self.engine.state, "time_drain_flag", 0) or 0)
        if time_drain_flag > 0 and self._flag_for_card(card) == time_drain_flag:
            candidate = self._timer_policy_candidate(
                source="time_drain_flag",
                rule=dict(self.special_timer_rules.get("time_drain_flag", {})),
            )
            if candidate is not None:
                candidates.append(candidate)
        if bool(self.special_timer_rules.get("tags_enabled", False)):
            note_tags = self._note_tags(note)
            for tag_rule in self.special_timer_rules.get("tags", []):
                tag = str(tag_rule.get("tag", "") or "").strip().lower()
                if not tag or tag not in note_tags:
                    continue
                candidate = self._timer_policy_candidate(
                    source=f"tag:{tag}",
                    rule=tag_rule,
                )
                if candidate is not None:
                    candidates.append(candidate)
        if bool(self.special_timer_rules.get("note_types_enabled", False)):
            note_type_name = self._note_type_name(card, note)
            note_type_key = note_type_name.casefold()
            if note_type_key:
                for note_type_rule in self.special_timer_rules.get("note_types", []):
                    configured_names = {
                        str(name or "").strip().casefold()
                        for name in note_type_rule.get("note_types", [])
                        if str(name or "").strip()
                    }
                    if note_type_key not in configured_names:
                        continue
                    candidate = self._timer_policy_candidate(
                        source=f"note_type:{note_type_name}",
                        rule=note_type_rule,
                    )
                    if candidate is not None:
                        candidates.append(candidate)
        if self.special_timer_rules.get("decks_enabled", False) and mw.col:
            for rule in self.special_timer_rules.get("decks", []):
                if matches_deck(rule, card, mw.col.decks):
                    candidate = self._timer_policy_candidate(source="deck", rule=rule)
                    if candidate is not None:
                        candidates.append(candidate)
        if self._is_anking_one_by_one_card(card, note):
            candidate = self._timer_policy_candidate(
                source="anking_one_by_one",
                rule=dict(self.special_timer_rules.get("anking_one_by_one", {})),
            )
            if candidate is not None:
                candidates.append(candidate)
        if self._is_typed_answer_card(card):
            candidate = self._timer_policy_candidate(
                source="typed_answer",
                rule=dict(self.special_timer_rules.get("typed_answer", {})),
            )
            if candidate is not None:
                candidates.append(candidate)

        if not candidates:
            return {}
        question_limits = [int(candidate["question_limit_ms"]) for candidate in candidates]
        answer_limits = [int(candidate["answer_limit_ms"]) for candidate in candidates]
        best_question = 0 if 0 in question_limits else max(question_limits)
        best_answer = 0 if 0 in answer_limits else max(answer_limits)
        source = "+".join(str(candidate["source"]) for candidate in candidates if str(candidate["source"]))
        return {
            "source": source[:80],
            "mode": TIMER_POLICY_NORMAL,
            "question_limit_ms": best_question,
            "answer_limit_ms": best_answer,
        }

    def _normalize_special_timer_rule(
        self,
        raw: object,
        *,
        default_question_seconds: float,
        default_answer_seconds: float,
    ) -> dict[str, Any]:
        item = dict(raw) if isinstance(raw, dict) else {}
        return {
            "enabled": bool(item.get("enabled", False)),
            "question_seconds": max(0.1, float(item.get("question_seconds", default_question_seconds) or default_question_seconds)),
            "answer_seconds": max(0.1, float(item.get("answer_seconds", default_answer_seconds) or default_answer_seconds)),
            "question_untimed": bool(item.get("question_untimed", False)),
            "answer_untimed": bool(item.get("answer_untimed", False)),
        }

    def _normalize_special_timer_rules(
        self,
        raw: object,
        *,
        general_question_seconds: float,
        general_answer_seconds: float,
    ) -> dict[str, Any]:
        data = dict(raw) if isinstance(raw, dict) else {}
        note_type_rules: list[dict[str, Any]] = []
        for item in data.get("note_types", []) if isinstance(data.get("note_types"), list) else []:
            if not isinstance(item, dict):
                continue
            names: list[str] = []
            seen_names: set[str] = set()
            for raw_name in item.get("note_types", []) if isinstance(item.get("note_types"), list) else []:
                name = str(raw_name or "").strip()
                key = name.casefold()
                if not name or key in seen_names:
                    continue
                seen_names.add(key)
                names.append(name)
            if not names:
                continue
            note_type_rules.append({
                "note_types": names,
                **self._normalize_special_timer_rule(
                    item,
                    default_question_seconds=general_question_seconds,
                    default_answer_seconds=general_answer_seconds,
                ),
            })
        tags: list[dict[str, Any]] = []
        for item in data.get("tags", []) if isinstance(data.get("tags"), list) else []:
            if not isinstance(item, dict):
                continue
            tag = str(item.get("tag", "") or "").strip()
            if not tag:
                continue
            tags.append({
                "tag": tag,
                **self._normalize_special_timer_rule(
                    item,
                    default_question_seconds=general_question_seconds,
                    default_answer_seconds=general_answer_seconds,
                ),
            })
        tags_enabled = bool(data.get("tags_enabled", bool(tags)))
        note_types_enabled = bool(data.get("note_types_enabled", bool(note_type_rules)))
        return {
            "anking_one_by_one": self._normalize_special_timer_rule(
                data.get("anking_one_by_one"),
                default_question_seconds=general_question_seconds,
                default_answer_seconds=general_answer_seconds,
            ),
            "typed_answer": self._normalize_special_timer_rule(
                data.get("typed_answer"),
                default_question_seconds=general_question_seconds,
                default_answer_seconds=general_answer_seconds,
            ),
            "time_drain_flag": self._normalize_special_timer_rule(
                data.get("time_drain_flag"),
                default_question_seconds=general_question_seconds,
                default_answer_seconds=general_answer_seconds,
            ),
            "decks_enabled": bool(data.get("decks_enabled", False)),
            "decks": deck_rules(data.get("decks", []), self._normalize_special_timer_rule, general_question_seconds, general_answer_seconds),
            "note_types_enabled": note_types_enabled,
            "note_types": note_type_rules,
            "tags_enabled": tags_enabled,
            "tags": tags,
        }

    def _migrate_legacy_special_timer_rules(
        self,
        config: dict[str, Any],
        *,
        general_question_seconds: float,
        general_answer_seconds: float,
    ) -> dict[str, Any]:
        def legacy_rule(prefix: str) -> dict[str, Any]:
            mode = self._normalize_timer_policy_mode(config.get(f"{prefix}_mode", TIMER_POLICY_NORMAL))
            return {
                "enabled": mode != TIMER_POLICY_NORMAL,
                "question_seconds": general_question_seconds + max(0.0, float(config.get(f"{prefix}_question_extra_seconds", 0) or 0)),
                "answer_seconds": general_answer_seconds + max(0.0, float(config.get(f"{prefix}_answer_extra_seconds", 0) or 0)),
                "question_untimed": mode == TIMER_POLICY_NO_TIMEOUT,
                "answer_untimed": mode == TIMER_POLICY_NO_TIMEOUT,
            }

        tags: list[dict[str, Any]] = []
        legacy_tag = str(config.get("special_timing_tag", "") or "").strip()
        if legacy_tag:
            tags.append({"tag": legacy_tag, **legacy_rule("special_timing_tag")})
        return {
            "anking_one_by_one": legacy_rule("special_timing_anking"),
            "typed_answer": legacy_rule("special_timing_typed"),
            "time_drain_flag": self._normalize_special_timer_rule(
                None,
                default_question_seconds=general_question_seconds,
                default_answer_seconds=general_answer_seconds,
            ),
            "note_types_enabled": False,
            "note_types": [],
            "tags_enabled": bool(tags),
            "tags": tags,
        }

    def _load_persisted_settings(self) -> None:
        config = mw.addonManager.getConfig(ADDON_PACKAGE) or {}
        feedback_preferences_migrated = False
        try:
            self._whats_new_seen_version = str(config.get("whats_new_seen_version", "") or "").strip()
            self.sprint_enabled = bool(config.get("sprint_time_enabled", False))
            self.sprint_show_record = bool(config.get("sprint_show_record", True))
            self.sprint_show_prior = bool(config.get("sprint_show_prior", False))
            self.sprint_record_mode = "all_time" if str(config.get("sprint_record_mode", "today")) == "all_time" else "today"
            self.sprint_show_title = bool(config.get("sprint_show_title", False))
            self.sprint_text_size = max(50, min(200, int(config.get("sprint_text_size", 100))))
            self.sprint_show_record_label = bool(config.get("sprint_show_record_label", False))
            self.sprint_tracker.set_undo_allowed(bool(config.get("sprint_undo_allowed", True)))
            raw_render_mode = str(config.get("render_mode", RENDER_MODE_WEBGL) or RENDER_MODE_WEBGL)
            raw_visual_mode = str(config.get("visual_mode", "") or "")
            self.display_mode = normalize_display_mode(config.get("display_mode", DISPLAY_MODE_INLINE))
            self.inline_side = "right" if str(config.get("inline_side", "left")).strip().lower() == "right" else "left"
            self.side_panel_enabled = bool(config.get("side_panel_enabled", True))
            requested_scoreboard_layout = config.get("scoreboard_layout", SCOREBOARD_LAYOUT_BEST_ONLY)
            # v2.04 initially wrote Streak Strip as the implicit default. Move
            # that one old default forward once; choices made after this build
            # are preserved normally, including Streak Strip.
            if (
                int(config.get("scoreboard_default_version", 0) or 0) < 2
                and str(requested_scoreboard_layout or "").strip().lower() == "compact"
            ):
                requested_scoreboard_layout = SCOREBOARD_LAYOUT_BEST_ONLY
            self.scoreboard_layout = normalize_scoreboard_layout(requested_scoreboard_layout)
            self.scoreboard_list_mode = normalize_scoreboard_list_mode(
                config.get("scoreboard_list_mode", SCOREBOARD_LIST_BEST)
            )
            # v2.04 used Recent 5 as its implicit default. Move that old
            # default to Best 5 once; later saved choices remain unchanged.
            if (
                int(config.get("scoreboard_default_version", 0) or 0) < 3
                and str(config.get("scoreboard_list_mode", "") or "").strip().lower() == SCOREBOARD_LIST_RECENT
            ):
                self.scoreboard_list_mode = SCOREBOARD_LIST_BEST
            self.scoreboard_list_mode = scoreboard_list_mode_for_layout(
                self.scoreboard_layout,
                self.scoreboard_list_mode,
            )
            self.scoreboard_order = normalize_scoreboard_order(
                config.get("scoreboard_order", SCOREBOARD_ORDER_RANKED)
            )
            self.scoreboard_purity = normalize_scoreboard_purity(
                config.get("scoreboard_purity", SCOREBOARD_PURITY_ALL)
            )
            self.scoreboard_celebration_enabled = bool(
                config.get("scoreboard_celebration_enabled", True)
            )
            self.scoreboard_show_best_label = bool(config.get("scoreboard_show_best_label", True))
            self.scoreboard_text_size = max(50, min(200, int(config.get("scoreboard_text_size", 100))))
            self.scoreboard_colors = normalize_scoreboard_colors(config.get("scoreboard_colors", {}))
            self._scoreboard_color_preview = None
            if raw_visual_mode:
                self.visual_mode = normalize_visual_mode(raw_visual_mode)
            elif raw_render_mode in {"lightweight_rows", "rows"}:
                self.visual_mode = VISUAL_MODE_LIGHTWEIGHT_ROWS
            else:
                self.visual_mode = VISUAL_MODE_SPHERE
            # Migrate the former hidden "orbit animation off" state into the
            # explicit Number Only visual without changing what the user sees.
            if (
                self.visual_mode == VISUAL_MODE_SPHERE
                and not bool(config.get("orbit_animation_enabled", True))
            ):
                self.visual_mode = VISUAL_MODE_NUMBER_ONLY
            self.sphere_mode = normalize_sphere_mode(config.get("sphere_mode", SPHERE_MODE_DEFAULT))
            self.render_mode = normalize_render_mode(raw_render_mode)
            self.crystal_rotation_enabled = bool(config.get("crystal_rotation_enabled", True))
            self.crystal_color_mode = normalize_crystal_color_mode(
                config.get("crystal_color_mode", CRYSTAL_COLOR_MODE_CORE)
            )
            self.visual_color_palettes = normalize_visual_color_palettes(
                config.get("visual_color_palettes"),
                legacy_colors=config.get("custom_colors", {}),
            )
            if self.visual_mode == VISUAL_MODE_LIGHTWEIGHT_ROWS:
                self.render_mode = RENDER_MODE_ULTRA_LOW_RESOURCE
            elif self.visual_mode == VISUAL_MODE_NUMBER_ONLY:
                self.render_mode = RENDER_MODE_ULTRA_LOW_RESOURCE
            elif self.visual_mode == VISUAL_MODE_CRYSTAL_REACTOR:
                self.render_mode = RENDER_MODE_WEBGL
            self._display_mode_prompt_pending = not bool(config.get("display_mode_prompted", False))
            self._floating_geometry = str(config.get("floating_geometry", "") or "")
            compatibility_layout_version = int(config.get("compatibility_layout_version", 0) or 0)
            self._compatibility_main_geometry = (
                str(config.get("compatibility_main_geometry", "") or "")
                if compatibility_layout_version >= COMPATIBILITY_LAYOUT_VERSION
                else ""
            )
            self._window_position_presets = self._normalize_window_position_presets(
                config.get("window_position_presets")
            )
            requested_default_preset = str(config.get("window_position_default_preset_id", "") or "").strip()
            valid_preset_ids = {"default"}
            valid_preset_ids.update(str(item.get("id", "")) for item in self._window_position_presets)
            self._window_position_default_preset_id = (
                requested_default_preset if requested_default_preset in valid_preset_ids else ""
            )
            raw_shortcut_bindings = config.get("shortcut_bindings")
            if raw_shortcut_bindings is None and config.get("pause_shortcut") is not None:
                raw_shortcut_bindings = {"pause": config.get("pause_shortcut")}
            self.shortcut_bindings = normalize_shortcut_bindings(raw_shortcut_bindings)
            self.pause_shortcut_mode = normalize_pause_shortcut_mode(config.get("pause_shortcut_mode"))
            self.block_answer_keys_while_paused = bool(config.get("block_answer_keys_while_paused", False))
            self.developer_mode_enabled = bool(config.get("developer_mode_enabled", False))
            raw_developer_snapshot = config.get("developer_mode_previous_settings")
            self._developer_mode_previous_settings = (
                dict(raw_developer_snapshot) if isinstance(raw_developer_snapshot, dict) else {}
            )
            self.review_later_today_deck_button_enabled = bool(
                config.get("review_later_today_deck_button_enabled", False)
            )
            self.resume_run_after_restart_enabled = bool(config.get("resume_run_after_restart", False))
            general_question_seconds = float(config.get("question_seconds", 12))
            general_answer_seconds = float(config.get("answer_seconds", 8))
            raw_special_timer_rules = config.get("special_timer_rules")
            legacy_special_timing_active = any(
                self._normalize_timer_policy_mode(config.get(key, TIMER_POLICY_NORMAL)) != TIMER_POLICY_NORMAL
                for key in (
                    "special_timing_anking_mode",
                    "special_timing_typed_mode",
                    "special_timing_tag_mode",
                )
            )
            new_rules_are_default = (
                isinstance(raw_special_timer_rules, dict)
                and not bool(dict(raw_special_timer_rules.get("anking_one_by_one", {}) or {}).get("enabled", False))
                and not bool(dict(raw_special_timer_rules.get("typed_answer", {}) or {}).get("enabled", False))
                and not bool(dict(raw_special_timer_rules.get("time_drain_flag", {}) or {}).get("enabled", False))
                and not bool(raw_special_timer_rules.get("note_types_enabled", False))
                and not list(raw_special_timer_rules.get("note_types", []) or [])
                and not bool(raw_special_timer_rules.get("decks_enabled", False))
                and not list(raw_special_timer_rules.get("decks", []) or [])
                and not bool(raw_special_timer_rules.get("tags_enabled", False))
                and not list(raw_special_timer_rules.get("tags", []) or [])
            )
            if not isinstance(raw_special_timer_rules, dict) or (legacy_special_timing_active and new_rules_are_default):
                raw_special_timer_rules = self._migrate_legacy_special_timer_rules(
                    config,
                    general_question_seconds=general_question_seconds,
                    general_answer_seconds=general_answer_seconds,
                )
            self.special_timer_rules = self._normalize_special_timer_rules(
                raw_special_timer_rules,
                general_question_seconds=general_question_seconds,
                general_answer_seconds=general_answer_seconds,
            )
            self.special_timing_anking_mode = self._normalize_timer_policy_mode(
                config.get("special_timing_anking_mode", TIMER_POLICY_NORMAL)
            )
            self.special_timing_anking_question_extra_ms = max(
                0,
                int(round(float(config.get("special_timing_anking_question_extra_seconds", 0) or 0) * 1000)),
            )
            self.special_timing_anking_answer_extra_ms = max(
                0,
                int(round(float(config.get("special_timing_anking_answer_extra_seconds", 15) or 0) * 1000)),
            )
            self.special_timing_typed_mode = self._normalize_timer_policy_mode(
                config.get("special_timing_typed_mode", TIMER_POLICY_NORMAL)
            )
            self.special_timing_typed_question_extra_ms = max(
                0,
                int(round(float(config.get("special_timing_typed_question_extra_seconds", 15) or 0) * 1000)),
            )
            self.special_timing_typed_answer_extra_ms = max(
                0,
                int(round(float(config.get("special_timing_typed_answer_extra_seconds", 0) or 0) * 1000)),
            )
            self.special_timing_tag = str(config.get("special_timing_tag", "") or "").strip()
            self.special_timing_tag_mode = self._normalize_timer_policy_mode(
                config.get("special_timing_tag_mode", TIMER_POLICY_NORMAL)
            )
            self.special_timing_tag_question_extra_ms = max(
                0,
                int(round(float(config.get("special_timing_tag_question_extra_seconds", 15) or 0) * 1000)),
            )
            self.special_timing_tag_answer_extra_ms = max(
                0,
                int(round(float(config.get("special_timing_tag_answer_extra_seconds", 15) or 0) * 1000)),
            )
            # Legacy values are read only for migration. New saves use
            # special_timer_rules exclusively.
            self.special_timing_anking_mode = TIMER_POLICY_NORMAL
            self.special_timing_typed_mode = TIMER_POLICY_NORMAL
            self.special_timing_tag_mode = TIMER_POLICY_NORMAL
            pause_overview_state = dict(config.get("pause_overview_state", {}) or {})
            self._pause_overview_visible = bool(pause_overview_state.get("visible", False))
            self._pause_overview_start_ms = max(0, int(float(pause_overview_state.get("startMs", 0) or 0)))
            reduced_motion_enabled = config.get("reduced_motion")
            if reduced_motion_enabled is None:
                reduced_motion_enabled = self.visual_mode in {VISUAL_MODE_LIGHTWEIGHT_ROWS, VISUAL_MODE_NUMBER_ONLY}
            elif self.visual_mode in {VISUAL_MODE_LIGHTWEIGHT_ROWS, VISUAL_MODE_NUMBER_ONLY}:
                reduced_motion_enabled = True
            elif self.visual_mode in {VISUAL_MODE_SINGULARITY, VISUAL_MODE_PRISM_GATE}:
                reduced_motion_enabled = False
            selected_audio_file = str(config.get("selected_audio_file", DEFAULT_AUDIO_FILE))
            raw_audio_event_files = config.get("audio_event_files")
            if raw_audio_event_files is None:
                raw_audio_event_files = {event_key: selected_audio_file for event_key in default_audio_event_files()}
            persisted_audio_event_files = normalize_audio_event_files(
                raw_audio_event_files,
                fallback_file=selected_audio_file,
            )
            persisted_countdown_audio_file = str(
                config.get("countdown_audio_file", DEFAULT_COUNTDOWN_AUDIO_FILE)
                or DEFAULT_COUNTDOWN_AUDIO_FILE
            )
            # Re-arm haptics on every Anki launch so an accidental toggle-off does
            # not silently persist across sessions.
            startup_haptics_enabled = True
            self.engine.update_time_limits(
                timer_number_mode_value=str(config.get("timer_number_mode", "decimal")),
                card_timer_number_mode_value=str(config.get("card_timer_number_mode") or config.get("timer_number_mode", "decimal")),
                pause_answer_timer=bool(config.get("pause_answer_timer", False)),
                boost_earning_ratings=config.get("boost_earning_ratings", [1, 2, 3, 4]),
                question_seconds=float(config.get("question_seconds", 12)),
                answer_seconds=float(config.get("answer_seconds", 8)),
                free_first_card_on_review_entry=bool(
                    config.get("free_first_card_on_review_entry", True)
                ),
                answer_timeout_breaks_streak=bool(
                    config.get("answer_timeout_breaks_streak", True)
                ),
                time_drain_flag=int(config.get("time_drain_flag", 2)),
                time_drain_review_last=bool(config.get("time_drain_review_last", False)),
                time_drain_auto_pause_enabled=bool(config.get("time_drain_auto_pause_enabled", False)),
                review_later_flag=int(config.get("review_later_flag", 4)),
                audio_enabled=bool(config.get("audio_enabled", DEFAULT_AUDIO_ENABLED)),
                selected_audio_file=selected_audio_file,
                audio_event_files=persisted_audio_event_files,
                audio_event_volumes=normalize_audio_event_volumes(
                    config.get("audio_event_volumes", default_audio_event_volumes())
                ),
                countdown_audio_enabled=bool(
                    config.get("countdown_audio_enabled", DEFAULT_COUNTDOWN_AUDIO_ENABLED)
                ),
                countdown_audio_file=persisted_countdown_audio_file,
                countdown_audio_volume=normalize_audio_volume_percent(
                    config.get("countdown_audio_volume", DEFAULT_AUDIO_VOLUME_PERCENT)
                ),
                countdown_warning_seconds=normalize_countdown_warning_seconds(
                    config.get("countdown_warning_seconds", DEFAULT_COUNTDOWN_WARNING_SECONDS)
                ),
                countdown_audio_alignment_ms=normalize_countdown_alignment_ms(
                    config.get("countdown_audio_alignment_ms", DEFAULT_COUNTDOWN_AUDIO_ALIGNMENT_MS)
                ),
                haptics_enabled=startup_haptics_enabled,
                haptic_controller_profile=str(config.get("haptic_controller_profile", "standard")),
                haptic_event_patterns=normalize_haptic_event_patterns(config.get("haptic_event_patterns", {})),
                visuals_enabled=bool(config.get("visuals_enabled", True)),
                show_card_timer=bool(config.get("show_card_timer", True)),
                show_side_panel_timer=bool(config.get("show_side_panel_timer", True)),
                orbit_animation_enabled=(self.visual_mode != VISUAL_MODE_NUMBER_ONLY),
                reduced_motion_enabled=bool(reduced_motion_enabled),
                custom_timer_colors=bool(config.get("custom_timer_colors", False)),
                custom_timer_color_level=float(config.get("custom_timer_color_level", 0)),
                sidebar_collapsed=bool(config.get("sidebar_collapsed", False)),
                appearance_mode=str(config.get("appearance_mode", "midnight")),
                custom_colors=dict(config.get("custom_colors", {}) or {}),
            )
            self.engine.update_gameplay_settings(
                gameplay_mode=str(config.get("gameplay_mode", GAMEPLAY_MODE_TIME_BOOST)),
                no_pause_mode=bool(config.get("no_pause_mode", False)),
                no_undo_mode=bool(config.get("no_undo_mode", False)),
                show_focus_mode_toggles=bool(config.get("show_focus_mode_toggles", True)),
                boost_seconds=float(config.get("boost_seconds", 10)),
                max_boost_charges=int(config.get("max_boost_charges", 5)),
                starting_boost_charges=int(config.get("starting_boost_charges", 3)),
                cards_per_boost_charge=int(config.get("cards_per_boost_charge", 10)),
            )
            self._normalize_feedback_preferences()
            feedback_preferences_migrated = (
                self.engine.state.audio_event_files != persisted_audio_event_files
                or self.engine.state.countdown_audio_file != persisted_countdown_audio_file
                or self.engine.state.selected_audio_file != selected_audio_file
            )
            if self.developer_mode_enabled:
                # Activating the developer preset initially enables the pause lock,
                # but subsequent launches must respect the user's saved choice.
                self._apply_developer_mode_settings(enable_pause_lock=False)
            self.engine.state.enabled = bool(config.get("enabled", True))
            if self.resume_run_after_restart_enabled:
                self.engine.set_bank_trial(self.lab.active("bank"))
                self.engine.restore_runtime(dict(config.get("runtime_state", {}) or {}))
            if self.developer_mode_enabled:
                self.run_history.discard_active()
            else:
                self.run_history.restore_active(
                    config.get("run_history_active", {}),
                    resume_enabled=self.resume_run_after_restart_enabled,
                    state=self.engine.state,
                )
            self.haptics.set_enabled(self.engine.state.haptics_enabled)
        except Exception:
            self._whats_new_seen_version = ""
            self.display_mode = DISPLAY_MODE_INLINE
            self.inline_side = "left"
            self.side_panel_enabled = True
            self.scoreboard_layout = SCOREBOARD_LAYOUT_BEST_ONLY
            self.scoreboard_list_mode = SCOREBOARD_LIST_BEST
            self.scoreboard_order = SCOREBOARD_ORDER_RANKED
            self.scoreboard_purity = SCOREBOARD_PURITY_ALL
            self.scoreboard_celebration_enabled = True
            self.scoreboard_show_best_label = True
            self.scoreboard_text_size = 100
            self.scoreboard_colors = {}
            self._scoreboard_color_preview = None
            self.visual_mode = VISUAL_MODE_SPHERE
            self.sphere_mode = SPHERE_MODE_DEFAULT
            self.render_mode = RENDER_MODE_WEBGL
            self.crystal_color_mode = CRYSTAL_COLOR_MODE_CORE
            self.visual_color_palettes = {}
            self._display_mode_prompt_pending = True
            self._floating_geometry = ""
            self._compatibility_main_geometry = ""
            self._window_position_presets = []
            self._window_position_default_preset_id = ""
            self.shortcut_bindings = default_shortcut_bindings()
            self.pause_shortcut_mode = PAUSE_SHORTCUT_MODE_COMBINED
            self.block_answer_keys_while_paused = False
            self.developer_mode_enabled = False
            self._developer_mode_previous_settings = {}
            self.review_later_today_deck_button_enabled = False
            self.resume_run_after_restart_enabled = False
            self.special_timing_anking_mode = TIMER_POLICY_NORMAL
            self.special_timing_anking_question_extra_ms = 0
            self.special_timing_anking_answer_extra_ms = 15_000
            self.special_timing_typed_mode = TIMER_POLICY_NORMAL
            self.special_timing_typed_question_extra_ms = 15_000
            self.special_timing_typed_answer_extra_ms = 0
            self.special_timing_tag = ""
            self.special_timing_tag_mode = TIMER_POLICY_NORMAL
            self.special_timing_tag_question_extra_ms = 15_000
            self.special_timing_tag_answer_extra_ms = 15_000
            self.special_timer_rules = self._normalize_special_timer_rules(
                {},
                general_question_seconds=12,
                general_answer_seconds=8,
            )
            self._pause_overview_visible = False
            self._pause_overview_start_ms = 0
            self.engine.update_time_limits(
                question_seconds=12,
                answer_seconds=8,
                free_first_card_on_review_entry=True,
                answer_timeout_breaks_streak=True,
                time_drain_flag=2,
                time_drain_review_last=False,
                time_drain_auto_pause_enabled=False,
                review_later_flag=4,
                audio_enabled=DEFAULT_AUDIO_ENABLED,
                selected_audio_file=DEFAULT_AUDIO_FILE,
                audio_event_files=default_audio_event_files(),
                audio_event_volumes=default_audio_event_volumes(),
                countdown_audio_enabled=DEFAULT_COUNTDOWN_AUDIO_ENABLED,
                countdown_audio_file=DEFAULT_COUNTDOWN_AUDIO_FILE,
                countdown_audio_volume=DEFAULT_AUDIO_VOLUME_PERCENT,
                countdown_warning_seconds=DEFAULT_COUNTDOWN_WARNING_SECONDS,
                countdown_audio_alignment_ms=DEFAULT_COUNTDOWN_AUDIO_ALIGNMENT_MS,
                haptics_enabled=True,
                haptic_controller_profile="standard",
                haptic_event_patterns=default_haptic_event_patterns(),
                visuals_enabled=True,
                show_card_timer=True,
                orbit_animation_enabled=True,
                reduced_motion_enabled=False,
                custom_timer_colors=False,
                custom_timer_color_level=0,
                sidebar_collapsed=False,
                appearance_mode="midnight",
                custom_colors={},
            )
            self.engine.update_gameplay_settings(
                gameplay_mode=GAMEPLAY_MODE_TIME_BOOST,
                no_pause_mode=False,
                no_undo_mode=False,
                show_focus_mode_toggles=True,
                boost_seconds=10,
                max_boost_charges=5,
                starting_boost_charges=3,
                cards_per_boost_charge=10,
            )
            self._normalize_feedback_preferences()
            self.engine.state.enabled = True
            self.haptics.set_enabled(self.engine.state.haptics_enabled)
        try:
            normalized_config = self._build_persisted_settings_config()
            normalized_signature = json.dumps(
                normalized_config,
                sort_keys=True,
                separators=(",", ":"),
            )
            if feedback_preferences_migrated:
                # Persist MP3-to-WAV migrations immediately.  Previously the
                # normalized signature was only cached in memory, which made
                # later saves look unnecessary and allowed the old MP3 choice
                # to return on every Anki launch.
                self._last_saved_config_signature = ""
                self._save_persisted_settings()
            else:
                self._last_saved_config_signature = normalized_signature
        except Exception:
            self._last_saved_config_signature = ""

    def _build_persisted_settings_config(self) -> dict[str, Any]:
        state = self.engine.state
        if self._floating_window is not None:
            self._floating_geometry = self._floating_window.export_geometry() or self._floating_geometry
        return {
            "enabled": bool(state.enabled),
            "runtime_state": self.engine.export_runtime() if self.resume_run_after_restart_enabled else {},
            "resume_run_after_restart": bool(self.resume_run_after_restart_enabled),
            "run_history_active": self.run_history.export_active(),
            "scoreboard_layout": self.scoreboard_layout,
            "scoreboard_default_version": 3,
            "scoreboard_list_mode": self.scoreboard_list_mode,
            "scoreboard_order": self.scoreboard_order,
            "scoreboard_purity": self.scoreboard_purity,
            "scoreboard_celebration_enabled": bool(self.scoreboard_celebration_enabled),
            "scoreboard_show_best_label": bool(self.scoreboard_show_best_label),
            "scoreboard_text_size": int(self.scoreboard_text_size),
            "sprint_time_enabled": bool(self.sprint_enabled),
            "sprint_show_record": bool(self.sprint_show_record),
            "sprint_show_prior": bool(self.sprint_show_prior),
            "sprint_record_mode": self.sprint_record_mode,
            "sprint_show_title": bool(self.sprint_show_title),
            "sprint_text_size": int(self.sprint_text_size),
            "sprint_show_record_label": bool(self.sprint_show_record_label),
            "sprint_undo_allowed": bool(self.sprint_tracker.undo_allowed),
            "scoreboard_colors": dict(self.scoreboard_colors),
            "display_mode": self.display_mode,
            "inline_side": self.inline_side,
            "side_panel_enabled": bool(self.side_panel_enabled),
            "visual_mode": self.visual_mode,
            "sphere_mode": self.sphere_mode,
            "render_mode": self.render_mode,
            "crystal_rotation_enabled": bool(self.crystal_rotation_enabled),
            "crystal_color_mode": self.crystal_color_mode,
            "display_mode_prompted": not self._display_mode_prompt_pending,
            "floating_geometry": self._floating_geometry,
            "compatibility_layout_version": COMPATIBILITY_LAYOUT_VERSION,
            "compatibility_main_geometry": self._compatibility_main_geometry,
            "window_position_presets": self._window_position_presets,
            "window_position_default_preset_id": self._window_position_default_preset_id,
            "whats_new_seen_version": self._whats_new_seen_version,
            "shortcut_bindings": self.current_shortcut_bindings(),
            "pause_shortcut_mode": self.pause_shortcut_mode,
            "block_answer_keys_while_paused": bool(self.block_answer_keys_while_paused),
            "developer_mode_enabled": bool(self.developer_mode_enabled),
            "developer_mode_previous_settings": dict(self._developer_mode_previous_settings),
            "audio_enabled": bool(state.audio_enabled),
            "selected_audio_file": str(state.selected_audio_file),
            "audio_event_files": dict(state.audio_event_files),
            "audio_event_volumes": dict(state.audio_event_volumes),
            "countdown_audio_enabled": bool(state.countdown_audio_enabled),
            "countdown_audio_file": str(state.countdown_audio_file),
            "countdown_audio_volume": int(state.countdown_audio_volume),
            "countdown_warning_seconds": int(state.countdown_warning_seconds),
            "countdown_audio_alignment_ms": int(state.countdown_audio_alignment_ms),
            "haptics_enabled": bool(state.haptics_enabled),
            "haptic_controller_profile": str(state.haptic_controller_profile),
            "haptic_event_patterns": dict(state.haptic_event_patterns),
            "visuals_enabled": bool(state.visuals_enabled),
            "timer_number_mode": state.timer_number_mode,
            "card_timer_number_mode": state.card_timer_number_mode,
            "pause_answer_timer": state.pause_answer_timer,
            "boost_earning_ratings": list(state.boost_earning_ratings),
            "show_card_timer": bool(state.show_card_timer),
            "show_side_panel_timer": bool(state.show_side_panel_timer),
            "orbit_animation_enabled": bool(state.orbit_animation_enabled),
            "reduced_motion": bool(state.reduced_motion_enabled),
            "custom_timer_colors": bool(state.custom_timer_colors),
            "custom_timer_color_level": float(state.custom_timer_color_level),
            "sidebar_collapsed": bool(state.sidebar_collapsed),
            "appearance_mode": str(state.appearance_mode),
            "custom_colors": dict(state.custom_colors),
            "visual_color_palettes": {
                visual: dict(palette)
                for visual, palette in self.visual_color_palettes.items()
            },
            "question_seconds": state.question_limit_ms / 1000,
            "answer_seconds": state.review_limit_ms / 1000,
            "free_first_card_on_review_entry": bool(state.free_first_card_on_review_entry),
            "answer_timeout_breaks_streak": bool(state.answer_timeout_breaks_streak),
            "gameplay_mode": str(state.gameplay_mode),
            "no_pause_mode": bool(state.no_pause_mode),
            "no_undo_mode": bool(state.no_undo_mode),
            "show_focus_mode_toggles": bool(state.show_focus_mode_toggles),
            "boost_seconds": float(state.boost_seconds),
            "max_boost_charges": int(state.max_boost_charges),
            "starting_boost_charges": int(state.starting_boost_charges),
            "cards_per_boost_charge": int(state.cards_per_boost_charge),
            "time_drain_flag": state.time_drain_flag,
            "time_drain_review_last": bool(state.time_drain_review_last),
            "time_drain_auto_pause_enabled": bool(state.time_drain_auto_pause_enabled),
            "review_later_flag": state.review_later_flag,
            "review_later_today_deck_button_enabled": bool(self.review_later_today_deck_button_enabled),
            "special_timing_anking_mode": self.special_timing_anking_mode,
            "special_timing_anking_question_extra_seconds": self.special_timing_anking_question_extra_ms / 1000,
            "special_timing_anking_answer_extra_seconds": self.special_timing_anking_answer_extra_ms / 1000,
            "special_timing_typed_mode": self.special_timing_typed_mode,
            "special_timing_typed_question_extra_seconds": self.special_timing_typed_question_extra_ms / 1000,
            "special_timing_typed_answer_extra_seconds": self.special_timing_typed_answer_extra_ms / 1000,
            "special_timing_tag": self.special_timing_tag,
            "special_timing_tag_mode": self.special_timing_tag_mode,
            "special_timing_tag_question_extra_seconds": self.special_timing_tag_question_extra_ms / 1000,
            "special_timing_tag_answer_extra_seconds": self.special_timing_tag_answer_extra_ms / 1000,
            "special_timer_rules": self.special_timer_rules,
            "pause_overview_state": self._pause_overview_state(),
        }

    def _normalize_window_position_presets(self, raw: object) -> list[dict[str, str]]:
        presets: list[dict[str, str]] = []
        if not isinstance(raw, list):
            return presets
        seen: set[str] = set()
        for index, item in enumerate(raw):
            if not isinstance(item, dict):
                continue
            preset_id = str(item.get("id", "") or "").strip() or f"preset-{index + 1}"
            if preset_id in seen:
                preset_id = f"{preset_id}-{index + 1}"
            name = str(item.get("name", "") or "").strip() or "Saved setup"
            main_geometry = str(item.get("main_geometry", "") or "")
            floating_geometry = str(item.get("floating_geometry", "") or "")
            if not main_geometry or not floating_geometry:
                continue
            seen.add(preset_id)
            presets.append(
                {
                    "id": preset_id[:64],
                    "name": name[:80],
                    "main_geometry": main_geometry,
                    "floating_geometry": floating_geometry,
                }
            )
        return presets

    def _window_position_presets_payload(self) -> list[dict[str, str]]:
        return [
            {"id": str(preset.get("id", "")), "name": str(preset.get("name", ""))}
            for preset in self._window_position_presets
        ]

    def _capture_current_window_position_preset(self, name: str) -> dict[str, str] | None:
        if self._floating_window is None:
            return None
        main_geometry = _export_widget_geometry(mw)
        floating_geometry = self._floating_window.export_geometry()
        if not main_geometry or not floating_geometry:
            return None
        preset_id = f"preset-{int(time.time() * 1000)}"
        return {
            "id": preset_id,
            "name": name.strip()[:80] or "Saved setup",
            "main_geometry": main_geometry,
            "floating_geometry": floating_geometry,
        }

    def _find_window_position_preset(self, preset_id: str) -> dict[str, str] | None:
        for preset in self._window_position_presets:
            if str(preset.get("id", "")) == preset_id:
                return preset
        return None

    def _toggle_default_window_position_preset(self, preset_id: str) -> None:
        normalized = str(preset_id or "").strip()
        if normalized != "default" and self._find_window_position_preset(normalized) is None:
            return
        self._window_position_default_preset_id = (
            "" if self._window_position_default_preset_id == normalized else normalized
        )
        self._save_persisted_settings()
        self._push_state(only_if_changed=False)

    def _save_current_window_position_preset(self) -> None:
        if self.display_mode != DISPLAY_MODE_COMPATIBILITY or self._floating_window is None:
            tooltip("Switch to external window mode before saving a window preset.")
            return
        name, ok = QInputDialog.getText(mw, "Save Window Preset", "Preset name:")
        if not ok:
            return
        preset = self._capture_current_window_position_preset(str(name))
        if preset is None:
            tooltip("Could not save the current window positions.")
            return
        self._window_position_presets.append(preset)
        self._save_persisted_settings()
        self._push_state(only_if_changed=False)

    def _apply_window_position_preset(self, preset_id: str) -> None:
        if preset_id == "default":
            if self.display_mode != DISPLAY_MODE_COMPATIBILITY:
                self.set_display_mode(DISPLAY_MODE_COMPATIBILITY, persist=True, reconfigure=True)
            self._geometry_persistence_suspended = True
            try:
                self._apply_default_compatibility_layout()
            finally:
                self._geometry_persistence_suspended = False
            if self._floating_window is not None:
                self._floating_geometry = self._floating_window.export_geometry() or self._floating_geometry
            self._compatibility_main_geometry = _export_widget_geometry(mw) or self._compatibility_main_geometry
            self._save_persisted_settings()
            self._push_state(only_if_changed=False)
            return
        preset = self._find_window_position_preset(preset_id)
        if preset is None:
            return
        if self.display_mode != DISPLAY_MODE_COMPATIBILITY:
            self.set_display_mode(DISPLAY_MODE_COMPATIBILITY, persist=True, reconfigure=True)
        if self._floating_window is None:
            return
        self._geometry_persistence_suspended = True
        try:
            _restore_widget_geometry(mw, str(preset.get("main_geometry", "") or ""))
            self._floating_window.restore_exported_geometry(str(preset.get("floating_geometry", "") or ""))
        finally:
            self._geometry_persistence_suspended = False
        self._compatibility_main_geometry = _export_widget_geometry(mw) or self._compatibility_main_geometry
        self._floating_geometry = self._floating_window.export_geometry() or self._floating_geometry
        self._save_persisted_settings()
        self._push_state(only_if_changed=False)

    def _rename_window_position_preset(self, preset_id: str) -> None:
        preset = self._find_window_position_preset(preset_id)
        if preset is None:
            return
        name, ok = QInputDialog.getText(
            mw,
            "Rename Window Preset",
            "Preset name:",
            text=str(preset.get("name", "") or "Saved setup"),
        )
        if not ok:
            return
        next_name = str(name).strip()
        if not next_name:
            return
        preset["name"] = next_name[:80]
        self._save_persisted_settings()
        self._push_state(only_if_changed=False)

    def _delete_window_position_preset(self, preset_id: str) -> None:
        preset = self._find_window_position_preset(preset_id)
        if preset is None:
            return
        confirm = QMessageBox.question(
            mw,
            "Delete Window Preset",
            f"Delete preset \"{preset.get('name', 'Saved setup')}\"?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if confirm != QMessageBox.StandardButton.Yes:
            return
        self._window_position_presets = [
            item for item in self._window_position_presets if str(item.get("id", "")) != preset_id
        ]
        if self._window_position_default_preset_id == preset_id:
            self._window_position_default_preset_id = ""
        self._save_persisted_settings()
        self._push_state(only_if_changed=False)

    def _flush_scheduled_persisted_settings_save(self) -> None:
        self._save_persisted_settings()

    def _schedule_persisted_settings_save(self, delay_ms: int = 900) -> None:
        if self._persist_settings_timer.isActive():
            self._persist_settings_timer.stop()
        self._persist_settings_timer.start(max(0, int(delay_ms)))

    def _sync_light_theme(self):
        light_theme.set_enabled(self.engine.state.appearance_mode == "light" or self.lab.active("light"))

    def _save_persisted_settings(self) -> None:
        self._sync_light_theme()
        ensure_meta_json(ADDON_ROOT)
        config = self._build_persisted_settings_config()
        signature = json.dumps(config, sort_keys=True, separators=(",", ":"))
        if signature == self._last_saved_config_signature:
            return
        self._last_saved_config_signature = signature
        mw.addonManager.writeConfig(ADDON_PACKAGE, config)

    def _apply_sidebar_width(self) -> None:
        if self.display_mode != DISPLAY_MODE_INLINE:
            return
        if self._sidebar_web is None or not self._sidebar_web.isVisible():
            return
        width = SIDEBAR_COLLAPSED_WIDTH if self.engine.state.sidebar_collapsed else SIDEBAR_EXPANDED_WIDTH
        resize = self.lab.active("width") and not self.engine.state.sidebar_collapsed
        if self._sidebar_container is None:
            return
        zoom = 1.0
        if resize:
            # Protect the review column and keep at least 288 logical pixels
            # for the timer, flag controls and visual selector.
            width = max(206, min(480, int(self.lab.options.get("width_px", 316)), mw.width() - 300))
            zoom = max(.55, min(1.4, width/288, float(self.lab.options.get("zoom", 1.0))))
            if float(self.lab.options.get("zoom", 1.0)) == 1.0 and width < 316:
                zoom = width/316
        else:
            self._pane_divider.sync(False)
        if self._sidebar_web.width() != width or self._sidebar_web.minimumWidth() != width:
            self._sidebar_web.setFixedWidth(width)
        if resize and getattr(self, "_previous_sidebar_zoom", None) is None:
            self._previous_sidebar_zoom = self._sidebar_web.zoomFactor()
        if not resize:
            previous = getattr(self, "_previous_sidebar_zoom", None)
            if previous is None:
                return
            zoom, self._previous_sidebar_zoom = previous, None
        if abs(self._sidebar_web.zoomFactor() - zoom) > .001:
            self._sidebar_web.setZoomFactor(zoom)
        if resize:
            self._pane_divider.sync(True, self._sidebar_web.zoomFactor())

    def _push_card_timer_state(self, payload: str) -> None:
        if self._review_web is None:
            return
        try:
            self._review_web.eval(
                f"""
                (() => {{
                  if (!window.SpeedStreakCardTimer) {{
                    {self._card_timer_bootstrap}
                  }}
                  if (window.SpeedStreakCardTimer) {{
                    window.SpeedStreakCardTimer.receiveState({payload});
                  }}
                }})()
                """
            )
        except Exception:
            pass

    def _hide_card_timer(self) -> None:
        if self._review_web is None:
            return
        try:
            self._review_web.eval(
                """
                (() => {
                  if (window.SpeedStreakCardTimer) {
                    window.SpeedStreakCardTimer.hide();
                  }
                })()
                """
            )
        except Exception:
            pass

    def _build_card_timer_bootstrap(self) -> str:
        css = _read_web_asset("web", "card_timer.css")
        js = _read_web_asset("web", "card_timer.js")
        css_json = json.dumps(css)
        return f"""
        const existingStyle = document.getElementById("speed-streak-card-timer-style");
        if (!existingStyle) {{
          const style = document.createElement("style");
          style.id = "speed-streak-card-timer-style";
          style.textContent = {css_json};
          document.head.appendChild(style);
        }}
        {js}
        """

    def _default_sidebar_background(self) -> str:
        try:
            color = mw.app.palette().base().color()
            return color.name()
        except Exception:
            return "#2f2f31"

    def _restore_review_focus(self) -> None:
        if self._review_web is None:
            return
        try:
            self._review_web.setFocus()
        except Exception:
            pass

    def _restore_main_window_focus(self) -> None:
        try:
            mw.activateWindow()
            mw.raise_()
        except Exception:
            pass
        self._restore_review_focus()

    def _current_main_window_bounds(self) -> dict[str, int]:
        try:
            geometry = mw.geometry()
            return {
                "x": int(geometry.x()),
                "y": int(geometry.y()),
                "width": int(geometry.width()),
                "height": int(geometry.height()),
            }
        except Exception:
            return {}

    def _remember_pre_compatibility_main_geometry(self) -> None:
        self._pre_compatibility_main_geometry = _export_widget_geometry(mw)

    def _restore_pre_compatibility_main_geometry(self) -> None:
        if not self._pre_compatibility_main_geometry:
            return
        self._geometry_persistence_suspended = True
        try:
            _restore_widget_geometry(mw, self._pre_compatibility_main_geometry)
        finally:
            self._geometry_persistence_suspended = False

    def _compatibility_sidebar_width(self) -> int:
        return SIDEBAR_EXPANDED_WIDTH

    def _place_floating_window_on_right(self, width: int | None = None) -> None:
        if self._floating_window is None:
            return

        _ensure_window_frame_metrics(self._floating_window)
        sidebar_width = max(self._floating_window.minimumWidth(), int(width or self._compatibility_sidebar_width()))
        try:
            main_frame = mw.frameGeometry()
            main_x = int(main_frame.x())
            main_y = int(main_frame.y())
            main_width = int(main_frame.width())
            main_height = int(main_frame.height())
        except Exception:
            return

        height = max(self._floating_window.minimumHeight(), main_height)
        x = main_x + main_width
        y = main_y

        screen = mw.screen() or self._floating_window.screen()
        if screen is not None:
            available = screen.availableGeometry()
            x = max(available.left(), min(x, available.left() + available.width() - sidebar_width))
            y = max(available.top(), min(y, available.top() + available.height() - height))

        _set_window_frame_geometry(self._floating_window, x, y, sidebar_width, height)
        self._floating_geometry = self._floating_window.export_geometry() or self._floating_geometry

    def _apply_default_compatibility_layout(self, sidebar_width: int | None = None) -> None:
        if self._floating_window is None:
            return

        try:
            if mw.isMinimized() or mw.isMaximized() or mw.isFullScreen():
                mw.showNormal()
        except Exception:
            pass

        _ensure_window_frame_metrics(self._floating_window)
        min_main_width = max(1, int(getattr(mw, "minimumWidth", lambda: 0)() or 0))
        min_main_height = max(1, int(getattr(mw, "minimumHeight", lambda: 0)() or 0))
        sidebar_width = max(
            self._floating_window.minimumWidth(),
            int(sidebar_width or self._compatibility_sidebar_width()),
        )
        current = self._current_main_window_bounds()
        if not current:
            return

        screen = mw.screen() or self._floating_window.screen()
        if screen is not None:
            available = screen.availableGeometry()
            max_sidebar_width = max(self._floating_window.minimumWidth(), available.width() - min_main_width)
            sidebar_width = min(sidebar_width, max_sidebar_width)
            target_width = max(min_main_width, available.width() - sidebar_width)
            target_height = max(min_main_height, available.height())
            _set_window_frame_geometry(
                mw,
                available.left(),
                available.top(),
                target_width,
                target_height,
            )
            _set_window_frame_geometry(
                self._floating_window,
                available.left() + target_width,
                available.top(),
                sidebar_width,
                target_height,
            )
            self._floating_geometry = self._floating_window.export_geometry() or self._floating_geometry
        else:
            target_width = max(min_main_width, current["width"] - sidebar_width)
            target_height = max(min_main_height, current["height"])
            mw.setGeometry(current["x"], current["y"], target_width, target_height)
            self._place_floating_window_on_right(sidebar_width)
        bounds = self._current_main_window_bounds()
        if bounds:
            self._compatibility_main_geometry = _export_widget_geometry(mw)

    def _detach_inline_sidebar(self) -> None:
        if self._sidebar_container is None or self._review_web is None:
            reviewer = getattr(mw, "reviewer", None)
            review_web = getattr(reviewer, "web", None) if reviewer else None
            if review_web is not None:
                self._review_web = review_web
            self._sidebar_container = None
            self._sidebar_web = None
            return

        container = self._sidebar_container
        review_web = self._review_web
        host = container.parentWidget()
        host_layout = host.layout() if host is not None else None
        index = host_layout.indexOf(container) if host_layout is not None else -1
        container_layout = container.layout()

        if container_layout is not None:
            container_layout.removeWidget(review_web)
        if host_layout is not None:
            host_layout.removeWidget(container)
            review_web.setParent(host)
            review_web.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
            review_web.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
            review_web.setMinimumHeight(0)
            insert_at = index if index >= 0 else host_layout.count()
            host_layout.insertWidget(insert_at, review_web, 1)

        if self._sidebar_web is not None:
            self._sidebar_web.deleteLater()
        container.hide()
        container.setParent(None)
        container.deleteLater()
        if host_layout is not None:
            try:
                host_layout.invalidate()
                host_layout.activate()
            except Exception:
                pass
        if host is not None:
            try:
                host.updateGeometry()
                host.update()
            except Exception:
                pass

        self._sidebar_container = None
        self._sidebar_web = None
        self._review_web = review_web
        self._restore_review_focus()

    def _deactivate_floating_sidebar(self) -> None:
        if self._floating_window is not None:
            self._floating_geometry = self._floating_window.export_geometry() or self._floating_geometry
            self._floating_window.hide()
        self._sidebar_web = None

    def _on_main_window_geometry_changed(self) -> None:
        if self.display_mode == DISPLAY_MODE_INLINE and self.lab.active("width"):
            self._apply_sidebar_width()
            return
        if (
            self._geometry_persistence_suspended
            or self.display_mode != DISPLAY_MODE_COMPATIBILITY
            or getattr(mw, "state", "") != "review"
        ):
            return
        geometry = _export_widget_geometry(mw)
        if geometry:
            self._compatibility_main_geometry = geometry
            self._schedule_persisted_settings_save()

    def _on_floating_geometry_changed(self, geometry: str) -> None:
        if self._geometry_persistence_suspended or getattr(mw, "state", "") != "review":
            return
        if geometry:
            self._floating_geometry = geometry
            self._schedule_persisted_settings_save()

    def _restore_or_place_floating_window(self) -> None:
        if self._floating_window is None:
            return

        needs_save = False
        self._geometry_persistence_suspended = True
        try:
            default_preset_id = self._window_position_default_preset_id
            if default_preset_id == "default":
                self._apply_default_compatibility_layout()
                needs_save = True
                return
            if default_preset_id:
                preset = self._find_window_position_preset(default_preset_id)
                if preset is not None:
                    restored_default_main = _restore_widget_geometry(
                        mw,
                        str(preset.get("main_geometry", "") or ""),
                    )
                    restored_default_floating = self._floating_window.restore_exported_geometry(
                        str(preset.get("floating_geometry", "") or "")
                    )
                    if restored_default_main and restored_default_floating:
                        self._compatibility_main_geometry = _export_widget_geometry(mw) or self._compatibility_main_geometry
                        self._floating_geometry = self._floating_window.export_geometry() or self._floating_geometry
                        return
            has_saved_main_geometry = bool(self._compatibility_main_geometry)
            restored_main = _restore_widget_geometry(mw, self._compatibility_main_geometry) if has_saved_main_geometry else False
            restored_floating = self._floating_window.restore_exported_geometry(self._floating_geometry)

            if has_saved_main_geometry and restored_main and restored_floating:
                return
            if has_saved_main_geometry and restored_main:
                if not restored_floating:
                    self._place_floating_window_on_right()
                needs_save = True
                return

            preferred_sidebar_width = (
                max(self._floating_window.minimumWidth(), self._floating_window.width())
                if restored_floating
                else None
            )
            self._apply_default_compatibility_layout(preferred_sidebar_width)
            needs_save = True
        finally:
            self._geometry_persistence_suspended = False
            if needs_save:
                self._compatibility_main_geometry = _export_widget_geometry(mw) or self._compatibility_main_geometry
                self._floating_geometry = self._floating_window.export_geometry() or self._floating_geometry
                self._save_persisted_settings()

    def _schedule_sidebar_state_push(self) -> None:
        if self._sidebar_web is None:
            return
        QTimer.singleShot(0, lambda: self._push_state(only_if_changed=False))
        QTimer.singleShot(140, lambda: self._push_state(only_if_changed=False))
        QTimer.singleShot(320, lambda: self._push_state(only_if_changed=False))

    def set_display_mode(self, display_mode: str, *, persist: bool = True, reconfigure: bool = True) -> None:
        normalized = normalize_display_mode(display_mode)
        changed = normalized != self.display_mode or self._display_mode_prompt_pending
        self.display_mode = normalized
        self._display_mode_prompt_pending = False
        if changed and reconfigure:
            if normalized == DISPLAY_MODE_COMPATIBILITY:
                self._detach_inline_sidebar()
                self._compatibility_review_layout_active = False
            else:
                self._deactivate_floating_sidebar()
                if self._compatibility_review_layout_active:
                    self._restore_pre_compatibility_main_geometry()
                self._compatibility_review_layout_active = False
                if not self.side_panel_enabled:
                    self._detach_inline_sidebar()
            self._last_reviewer_signature = ""
            if getattr(mw, "state", "") == "review":
                self._sync_reviewer_surface()
                self._schedule_sidebar_state_push()
        if persist:
            self._save_persisted_settings()

    def _schedule_display_mode_prompt_if_needed(self) -> None:
        if (
            not self._display_mode_prompt_pending
            or self._display_mode_prompt_scheduled
            or self._display_mode_prompt_open
            or getattr(mw, "state", "") != "review"
        ):
            return
        self._display_mode_prompt_scheduled = True
        QTimer.singleShot(1, self._prompt_for_display_mode)

    def _prompt_for_display_mode(self) -> None:
        self._display_mode_prompt_scheduled = False
        if (
            not self._display_mode_prompt_pending
            or self._display_mode_prompt_open
            or getattr(mw, "state", "") != "review"
        ):
            return
        self._display_mode_prompt_open = True
        try:
            choice = self._choose_display_mode()
            self.set_display_mode(choice, persist=True, reconfigure=True)
        finally:
            self._display_mode_prompt_open = False

    def _choose_display_mode(self) -> str:
        dialog = QMessageBox(mw)
        dialog.setProperty("speedStreakDialog", True)
        dialog.setWindowTitle(f"{ADDON_DISPLAY_NAME} Display Mode")
        dialog.setIcon(QMessageBox.Icon.Question)
        dialog.setText("Choose where Speed Streak should appear while you review.")
        dialog.setInformativeText(
            "External Window is recommended. It usually renders more smoothly and plays better with add-ons like "
            "AnkiHub and AMBOSS because it leaves Anki's review layout alone.\n\n"
            "Inline Side Pane keeps Speed Streak docked inside the review screen as a left column."
        )
        inline_button = dialog.addButton("Inline Side Pane", QMessageBox.ButtonRole.ActionRole)
        compatibility_button = dialog.addButton(
            "External Window (Recommended)",
            QMessageBox.ButtonRole.AcceptRole,
        )
        dialog.setDefaultButton(compatibility_button)
        dialog.exec()
        if dialog.clickedButton() is compatibility_button:
            return DISPLAY_MODE_COMPATIBILITY
        return DISPLAY_MODE_INLINE

    def _flag_for_card(self, card: Any) -> int:
        try:
            user_flag = getattr(card, "user_flag", None)
            if callable(user_flag):
                return int(user_flag())
            if user_flag is not None:
                return int(user_flag)
        except Exception:
            pass

        try:
            flags = int(getattr(card, "flags", 0) or 0)
            return flags & 0b111
        except Exception:
            return 0


controller: Optional[ReviewerOverlayController] = None


def install() -> None:
    global controller
    if controller is None:
        controller = ReviewerOverlayController()
        controller.install()
