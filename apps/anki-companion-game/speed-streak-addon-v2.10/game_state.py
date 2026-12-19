from __future__ import annotations

from .request_preferences import timer_number_mode, boost_ratings

from copy import deepcopy
from dataclasses import dataclass, field
import re
import time
from typing import Any, Dict, Optional

from .countdown_audio import (
    DEFAULT_COUNTDOWN_AUDIO_ALIGNMENT_MS,
    DEFAULT_COUNTDOWN_AUDIO_ENABLED,
    DEFAULT_COUNTDOWN_AUDIO_FILE,
    DEFAULT_COUNTDOWN_WARNING_SECONDS,
    normalize_countdown_alignment_ms,
    normalize_countdown_warning_seconds,
)
from .feedback_catalog import (
    DEFAULT_AUDIO_ENABLED,
    DEFAULT_AUDIO_FILE,
    DEFAULT_AUDIO_VOLUME_PERCENT,
    default_audio_event_files,
    default_audio_event_volumes,
    default_haptic_event_patterns,
    normalize_audio_event_files,
    normalize_audio_event_volumes,
    normalize_audio_volume_percent,
    normalize_haptic_controller_profile,
    normalize_haptic_event_patterns,
)


ANSWER_LIMIT_MS = 12_000
REVIEW_LIMIT_MS = 8_000
COLOR_KEYS = ("core", "crystal", "red", "yellow", "green", "blue")
HEX_COLOR_RE = re.compile(r"^#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6})$")
TIMER_POLICY_NORMAL = "normal"
TIMER_POLICY_EXTRA_TIME = "extra_time"
TIMER_POLICY_NO_TIMEOUT = "no_timeout"
GAMEPLAY_MODE_LEGACY = "legacy"
GAMEPLAY_MODE_TIME_BOOST = "time_boost"
GAMEPLAY_MODES = {GAMEPLAY_MODE_LEGACY, GAMEPLAY_MODE_TIME_BOOST}
DEFAULT_BOOST_SECONDS = 10.0
DEFAULT_MAX_BOOST_CHARGES = 5
DEFAULT_STARTING_BOOST_CHARGES = 3
DEFAULT_CARDS_PER_BOOST_CHARGE = 10


def now_epoch_ms() -> int:
    return int(time.time() * 1000)


def review_entry_allowance_after_state_change(
    pending: bool,
    *,
    new_state: str,
    old_state: str,
) -> bool:
    """Arm the next free card only after leaving Review.

    Anki may show the first question before its state_did_change hook announces
    that Review was entered. Re-arming on that late hook would make card two
    free as well.
    """
    if str(old_state or "") == "review" and str(new_state or "") != "review":
        return True
    return bool(pending)


@dataclass
class CardRuntime:
    question_elapsed_ms: int = 0
    question_budget_ms: int = 0
    question_free: bool = False
    answer_elapsed_ms: int = 0


@dataclass
class CompanionState:
    enabled: bool = True
    audio_enabled: bool = DEFAULT_AUDIO_ENABLED
    selected_audio_file: str = DEFAULT_AUDIO_FILE
    audio_event_files: dict[str, str] = field(default_factory=default_audio_event_files)
    audio_event_volumes: dict[str, int] = field(default_factory=default_audio_event_volumes)
    countdown_audio_enabled: bool = DEFAULT_COUNTDOWN_AUDIO_ENABLED
    countdown_audio_file: str = DEFAULT_COUNTDOWN_AUDIO_FILE
    countdown_audio_volume: int = DEFAULT_AUDIO_VOLUME_PERCENT
    countdown_warning_seconds: int = DEFAULT_COUNTDOWN_WARNING_SECONDS
    countdown_audio_alignment_ms: int = DEFAULT_COUNTDOWN_AUDIO_ALIGNMENT_MS
    haptics_enabled: bool = True
    haptic_controller_profile: str = "standard"
    haptic_event_patterns: dict[str, str] = field(default_factory=default_haptic_event_patterns)
    visuals_enabled: bool = True
    timer_number_mode: str = "decimal"
    card_timer_number_mode: str = "decimal"
    pause_answer_timer: bool = False
    boost_earning_ratings: list[int] = field(default_factory=lambda: [1, 2, 3, 4])
    show_card_timer: bool = True
    show_side_panel_timer: bool = True
    free_first_card_on_review_entry: bool = True
    answer_timeout_breaks_streak: bool = True
    gameplay_mode: str = GAMEPLAY_MODE_TIME_BOOST
    no_pause_mode: bool = False
    no_undo_mode: bool = False
    show_focus_mode_toggles: bool = True
    boost_seconds: float = DEFAULT_BOOST_SECONDS
    max_boost_charges: int = DEFAULT_MAX_BOOST_CHARGES
    starting_boost_charges: int = DEFAULT_STARTING_BOOST_CHARGES
    cards_per_boost_charge: int = DEFAULT_CARDS_PER_BOOST_CHARGE
    orbit_animation_enabled: bool = True
    reduced_motion_enabled: bool = False
    custom_timer_colors: bool = False
    custom_timer_color_level: float = 0.0
    sidebar_collapsed: bool = False
    appearance_mode: str = "midnight"
    custom_colors: dict[str, str] = field(default_factory=dict)
    synced: bool = False
    session_active: bool = False
    first_card_free: bool = False
    phase: str = "idle"
    phase_start_epoch_ms: int = 0
    phase_limit_ms: int = 0
    phase_base_limit_ms: int = 0
    phase_boost_remaining_ms: int = 0
    phase_boost_anchor_epoch_ms: int = 0
    answer_shown: bool = False
    current_card_index: int = 0
    current_card_id: str = ""
    deck_name: str = ""
    current_card_flag: int = 0
    previous_card_flag: int = 0
    answered_cards: int = 0
    skipped_cards: int = 0
    lab_bank_ms: int = 120000
    bank_expired: bool = False
    bank_final: int = 0
    lab_saved_ms: int = 0
    score: int = 0
    streak: int = 0
    streak_multiplier: float = 1.0
    boost_charges: int = DEFAULT_STARTING_BOOST_CHARGES
    boost_charge_progress: int = 0
    boosts_used: int = 0
    paused: bool = False
    paused_remaining_ms: int = 0
    failure_visual_active: bool = False
    last_satellite_color: str = "green"
    satellite_colors: list[str] = field(default_factory=list)
    last_event_type: str = ""
    last_event_text: str = ""
    event_nonce: int = 0
    timeout_phase_latch: str = ""
    skip_pending: bool = False
    question_limit_ms: int = ANSWER_LIMIT_MS
    review_limit_ms: int = REVIEW_LIMIT_MS
    total_pause_ms: int = 0
    pause_started_epoch_ms: int = 0
    pause_count_started_epoch_ms: int = 0
    pause_origin: str = ""
    time_drain_flag: int = 2
    time_drain_review_last: bool = False
    time_drain_auto_pause_enabled: bool = False
    time_drain_auto_paused: bool = False
    time_drain_auto_pause_elapsed_ms: int = 0
    review_later_flag: int = 4
    current_timer_policy_source: str = ""
    current_timer_policy_mode: str = TIMER_POLICY_NORMAL
    current_timer_policy_question_extra_ms: int = 0
    current_timer_policy_answer_extra_ms: int = 0
    current_timer_policy_question_limit_ms: int = -1
    current_timer_policy_answer_limit_ms: int = -1


@dataclass
class ReviewUndoSnapshot:
    state: CompanionState
    card: CardRuntime
    last_review_metrics: Optional[Dict[str, Any]]
    finished_lab_run: tuple | None = None


@dataclass
class CompanionGameEngine:
    state: CompanionState = field(default_factory=CompanionState)
    card: CardRuntime = field(default_factory=CardRuntime)
    _last_review_metrics: Optional[Dict[str, Any]] = None
    _review_undo_stack: list[ReviewUndoSnapshot] = field(default_factory=list)

    trial_bank: bool = False
    trial_penalty: bool = False
    trial_saved: bool = False

    def set_bank_trial(self, enabled: bool) -> None:
        if self.trial_bank == enabled:
            return
        self.trial_bank = enabled
        self.state.lab_bank_ms = 120000
        self.state.bank_expired = False
        if self.state.phase in ("question", "answer"):
            was_paused = self.state.paused
            self.restart_current_phase_timer()
            if was_paused:
                self.toggle_pause(count_in_stats=False)

    def pace_at_side_start(self) -> int:
        total = self.state.lab_saved_ms
        if self.state.phase == "answer" and self.card.question_budget_ms > 0:
            total += self.card.question_budget_ms - self.card.question_elapsed_ms
        return total

    def _settle_question_trial(self) -> None:
        s = self.state
        self.card.question_budget_ms = max(0, s.phase_base_limit_ms)
        if self.trial_bank and s.phase_limit_ms > 0:
            s.lab_bank_ms = max(1, s.phase_limit_ms - self._phase_elapsed_ms())

    def _capture_user_preferences(self) -> Dict[str, Any]:
        s = self.state
        return {
            "enabled": bool(s.enabled),
            "audio_enabled": bool(s.audio_enabled),
            "selected_audio_file": str(s.selected_audio_file),
            "audio_event_files": dict(s.audio_event_files),
            "audio_event_volumes": dict(s.audio_event_volumes),
            "countdown_audio_enabled": bool(s.countdown_audio_enabled),
            "countdown_audio_file": str(s.countdown_audio_file),
            "countdown_audio_volume": int(s.countdown_audio_volume),
            "countdown_warning_seconds": int(s.countdown_warning_seconds),
            "countdown_audio_alignment_ms": int(s.countdown_audio_alignment_ms),
            "haptics_enabled": bool(s.haptics_enabled),
            "haptic_controller_profile": str(s.haptic_controller_profile),
            "haptic_event_patterns": dict(s.haptic_event_patterns),
            "visuals_enabled": bool(s.visuals_enabled),
            "timer_number_mode": s.timer_number_mode,
            "card_timer_number_mode": s.card_timer_number_mode,
            "pause_answer_timer": s.pause_answer_timer,
            "boost_earning_ratings": list(s.boost_earning_ratings),
            "show_card_timer": bool(s.show_card_timer),
            "show_side_panel_timer": bool(s.show_side_panel_timer),
            "free_first_card_on_review_entry": bool(s.free_first_card_on_review_entry),
            "answer_timeout_breaks_streak": bool(s.answer_timeout_breaks_streak),
            "gameplay_mode": str(s.gameplay_mode),
            "no_pause_mode": bool(s.no_pause_mode),
            "no_undo_mode": bool(s.no_undo_mode),
            "show_focus_mode_toggles": bool(s.show_focus_mode_toggles),
            "boost_seconds": float(s.boost_seconds),
            "max_boost_charges": int(s.max_boost_charges),
            "starting_boost_charges": int(s.starting_boost_charges),
            "cards_per_boost_charge": int(s.cards_per_boost_charge),
            "orbit_animation_enabled": bool(s.orbit_animation_enabled),
            "reduced_motion_enabled": bool(s.reduced_motion_enabled),
            "custom_timer_colors": bool(s.custom_timer_colors),
            "custom_timer_color_level": float(s.custom_timer_color_level),
            "sidebar_collapsed": bool(s.sidebar_collapsed),
            "appearance_mode": str(s.appearance_mode),
            "custom_colors": dict(s.custom_colors),
            "question_limit_ms": int(s.question_limit_ms),
            "review_limit_ms": int(s.review_limit_ms),
            "time_drain_flag": int(s.time_drain_flag),
            "time_drain_review_last": bool(s.time_drain_review_last),
            "time_drain_auto_pause_enabled": bool(s.time_drain_auto_pause_enabled),
            "review_later_flag": int(s.review_later_flag),
            "current_timer_policy_source": str(s.current_timer_policy_source),
            "current_timer_policy_mode": str(s.current_timer_policy_mode),
            "current_timer_policy_question_extra_ms": int(s.current_timer_policy_question_extra_ms),
            "current_timer_policy_answer_extra_ms": int(s.current_timer_policy_answer_extra_ms),
            "current_timer_policy_question_limit_ms": int(s.current_timer_policy_question_limit_ms),
            "current_timer_policy_answer_limit_ms": int(s.current_timer_policy_answer_limit_ms),
        }

    def _restore_user_preferences(self, preferences: Dict[str, Any]) -> None:
        s = self.state
        s.enabled = bool(preferences.get("enabled", s.enabled))
        s.audio_enabled = bool(preferences.get("audio_enabled", s.audio_enabled))
        s.selected_audio_file = str(preferences.get("selected_audio_file", s.selected_audio_file))
        s.audio_event_files = normalize_audio_event_files(
            preferences.get("audio_event_files", s.audio_event_files),
            fallback_file=s.selected_audio_file,
        )
        s.audio_event_volumes = normalize_audio_event_volumes(
            preferences.get("audio_event_volumes", s.audio_event_volumes)
        )
        s.countdown_audio_enabled = bool(
            preferences.get("countdown_audio_enabled", s.countdown_audio_enabled)
        )
        s.countdown_audio_file = str(
            preferences.get("countdown_audio_file", s.countdown_audio_file) or DEFAULT_COUNTDOWN_AUDIO_FILE
        )
        s.countdown_audio_volume = normalize_audio_volume_percent(
            preferences.get("countdown_audio_volume", s.countdown_audio_volume)
        )
        s.countdown_warning_seconds = normalize_countdown_warning_seconds(
            preferences.get("countdown_warning_seconds", s.countdown_warning_seconds)
        )
        s.countdown_audio_alignment_ms = normalize_countdown_alignment_ms(
            preferences.get("countdown_audio_alignment_ms", s.countdown_audio_alignment_ms)
        )
        s.haptics_enabled = bool(preferences.get("haptics_enabled", s.haptics_enabled))
        s.haptic_controller_profile = normalize_haptic_controller_profile(
            preferences.get("haptic_controller_profile", s.haptic_controller_profile)
        )
        s.haptic_event_patterns = normalize_haptic_event_patterns(
            preferences.get("haptic_event_patterns", s.haptic_event_patterns)
        )
        s.visuals_enabled = bool(preferences.get("visuals_enabled", s.visuals_enabled))
        s.show_card_timer = bool(preferences.get("show_card_timer", s.show_card_timer))
        s.show_side_panel_timer = bool(preferences.get("show_side_panel_timer", s.show_side_panel_timer))
        s.free_first_card_on_review_entry = bool(
            preferences.get("free_first_card_on_review_entry", s.free_first_card_on_review_entry)
        )
        s.answer_timeout_breaks_streak = bool(
            preferences.get("answer_timeout_breaks_streak", s.answer_timeout_breaks_streak)
        )
        s.gameplay_mode = self._normalize_gameplay_mode(preferences.get("gameplay_mode", s.gameplay_mode))
        s.no_pause_mode = bool(preferences.get("no_pause_mode", s.no_pause_mode))
        s.no_undo_mode = bool(preferences.get("no_undo_mode", s.no_undo_mode))
        s.show_focus_mode_toggles = bool(
            preferences.get("show_focus_mode_toggles", s.show_focus_mode_toggles)
        )
        s.boost_seconds = max(0.5, min(120.0, float(preferences.get("boost_seconds", s.boost_seconds))))
        s.max_boost_charges = max(1, min(20, int(preferences.get("max_boost_charges", s.max_boost_charges))))
        s.starting_boost_charges = max(
            0,
            min(s.max_boost_charges, int(preferences.get("starting_boost_charges", s.starting_boost_charges))),
        )
        s.timer_number_mode = timer_number_mode(preferences.get("timer_number_mode", s.timer_number_mode))
        s.card_timer_number_mode = timer_number_mode(preferences.get("card_timer_number_mode", s.timer_number_mode))
        s.pause_answer_timer = bool(preferences.get("pause_answer_timer", s.pause_answer_timer))
        s.boost_earning_ratings = boost_ratings(preferences.get("boost_earning_ratings", s.boost_earning_ratings))
        s.cards_per_boost_charge = max(
            1,
            min(100, int(preferences.get("cards_per_boost_charge", s.cards_per_boost_charge))),
        )
        s.boost_charges = max(0, min(s.max_boost_charges, int(s.boost_charges)))
        s.boost_charge_progress = max(0, min(s.cards_per_boost_charge - 1, int(s.boost_charge_progress)))
        s.orbit_animation_enabled = bool(preferences.get("orbit_animation_enabled", s.orbit_animation_enabled))
        s.reduced_motion_enabled = bool(preferences.get("reduced_motion_enabled", s.reduced_motion_enabled))
        s.custom_timer_colors = bool(preferences.get("custom_timer_colors", s.custom_timer_colors))
        s.custom_timer_color_level = max(
            -1.0,
            min(1.0, float(preferences.get("custom_timer_color_level", s.custom_timer_color_level))),
        )
        s.sidebar_collapsed = bool(preferences.get("sidebar_collapsed", s.sidebar_collapsed))
        s.appearance_mode = str(preferences.get("appearance_mode", s.appearance_mode) or "midnight")
        s.custom_colors = self._normalize_custom_colors(
            preferences.get("custom_colors", s.custom_colors),
            migrate_legacy_crystal=True,
        )
        s.question_limit_ms = int(max(1, preferences.get("question_limit_ms", s.question_limit_ms)))
        s.review_limit_ms = int(max(1, preferences.get("review_limit_ms", s.review_limit_ms)))
        s.time_drain_flag = max(0, int(preferences.get("time_drain_flag", s.time_drain_flag)))
        s.time_drain_review_last = bool(preferences.get("time_drain_review_last", s.time_drain_review_last))
        s.time_drain_auto_pause_enabled = bool(
            preferences.get("time_drain_auto_pause_enabled", s.time_drain_auto_pause_enabled)
        )
        s.review_later_flag = max(0, int(preferences.get("review_later_flag", s.review_later_flag)))
        s.current_timer_policy_source = str(preferences.get("current_timer_policy_source", s.current_timer_policy_source) or "")
        s.current_timer_policy_mode = self._normalize_timer_policy_mode(
            preferences.get("current_timer_policy_mode", s.current_timer_policy_mode)
        )
        s.current_timer_policy_question_extra_ms = max(
            0,
            int(preferences.get("current_timer_policy_question_extra_ms", s.current_timer_policy_question_extra_ms) or 0),
        )
        s.current_timer_policy_answer_extra_ms = max(
            0,
            int(preferences.get("current_timer_policy_answer_extra_ms", s.current_timer_policy_answer_extra_ms) or 0),
        )

        if not s.haptics_enabled and not s.visuals_enabled:
            s.visuals_enabled = True

        if s.phase == "question":
            s.phase_limit_ms = self._question_phase_limit_ms(is_free=s.first_card_free)
        elif s.phase == "answer":
            s.phase_limit_ms = self._answer_phase_limit_ms()
        else:
            s.phase_limit_ms = 0
        s.phase_base_limit_ms = s.phase_limit_ms
        s.phase_boost_remaining_ms = 0
        s.phase_boost_anchor_epoch_ms = 0

        if not s.visuals_enabled:
            self._clear_pause_state(accumulate_active=True)
            self._clear_time_drain_auto_pause()
            s.streak = 0
            s.streak_multiplier = 1.0
            s.failure_visual_active = False
            s.satellite_colors = []
        elif s.paused and s.phase_limit_ms > 0:
            s.paused_remaining_ms = min(max(0, s.paused_remaining_ms), s.phase_limit_ms)
        else:
            s.paused_remaining_ms = max(0, s.paused_remaining_ms)

    def export(self) -> Dict[str, Any]:
        s = self.state
        return {
            "version": 14,
            "enabled": int(s.enabled),
            "audioEnabled": int(s.audio_enabled),
            "selectedAudioFile": s.selected_audio_file,
            "audioEventFiles": dict(s.audio_event_files),
            "audioEventVolumes": dict(s.audio_event_volumes),
            "countdownAudioEnabled": int(s.countdown_audio_enabled),
            "countdownAudioFile": str(s.countdown_audio_file),
            "countdownAudioVolume": int(s.countdown_audio_volume),
            "countdownWarningSeconds": int(s.countdown_warning_seconds),
            "countdownAudioAlignmentMs": int(s.countdown_audio_alignment_ms),
            "hapticsEnabled": int(s.haptics_enabled),
            "hapticControllerProfile": str(s.haptic_controller_profile),
            "hapticEventPatterns": dict(s.haptic_event_patterns),
            "visualsEnabled": int(s.visuals_enabled),
            "timerNumberMode": s.timer_number_mode,
            "cardTimerNumberMode": s.card_timer_number_mode,
            "answerTimerPaused": bool(s.pause_answer_timer and s.phase == "answer"),
            "pauseAnswerTimer": s.pause_answer_timer,
            "boostEarningRatings": list(s.boost_earning_ratings),
            "showCardTimer": int(s.show_card_timer),
            "showSidePanelTimer": int(s.show_side_panel_timer),
            "freeFirstCardOnReviewEntry": int(s.free_first_card_on_review_entry),
            "answerTimeoutBreaksStreak": int(s.answer_timeout_breaks_streak),
            "gameplayMode": s.gameplay_mode,
            "noPauseMode": int(s.no_pause_mode),
            "noUndoMode": int(s.no_undo_mode),
            "showFocusModeToggles": int(s.show_focus_mode_toggles),
            "boostSeconds": round(s.boost_seconds, 1),
            "maxBoostCharges": s.max_boost_charges,
            "startingBoostCharges": s.starting_boost_charges,
            "cardsPerBoostCharge": s.cards_per_boost_charge,
            "orbitAnimationEnabled": int(s.orbit_animation_enabled),
            "reducedMotion": int(s.reduced_motion_enabled),
            "customTimerColors": int(s.custom_timer_colors),
            "customTimerColorLevel": round(s.custom_timer_color_level, 3),
            "sidebarCollapsed": int(s.sidebar_collapsed),
            "appearanceMode": s.appearance_mode,
            "customColors": dict(s.custom_colors),
            "synced": int(s.synced),
            "sessionActive": int(s.session_active),
            "firstCardFree": int(s.first_card_free),
            "phase": s.phase,
            "phaseStartEpochMs": s.phase_start_epoch_ms,
            "phaseLimitMs": s.phase_limit_ms,
            "phaseBaseLimitMs": s.phase_base_limit_ms,
            "phaseBoostRemainingMs": s.phase_boost_remaining_ms,
            "phaseBoostAnchorEpochMs": s.phase_boost_anchor_epoch_ms,
            "answerShown": int(s.answer_shown),
            "currentCardIndex": s.current_card_index,
            "currentCardId": s.current_card_id,
            "deckName": s.deck_name,
            "currentCardFlag": s.current_card_flag,
            "previousCardFlag": s.previous_card_flag,
            "answeredCards": s.answered_cards,
            "skippedCards": s.skipped_cards,
            "score": s.score,
            "streak": s.streak,
            "streakMultiplier": round(s.streak_multiplier, 2),
            "boostCharges": s.boost_charges,
            "boostChargeProgress": s.boost_charge_progress,
            "boostsUsed": s.boosts_used,
            "canUseTimeBoost": int(self.can_use_time_boost()),
            "timeBoostUnavailableReason": self.time_boost_unavailable_reason(),
            "paused": int(s.paused),
            "pausedRemainingMs": s.paused_remaining_ms,
            "failureVisualActive": int(s.failure_visual_active),
            "lastSatelliteColor": s.last_satellite_color,
            "satelliteColors": s.satellite_colors,
            "lastEventType": s.last_event_type,
            "lastEventText": s.last_event_text,
            "eventNonce": s.event_nonce,
            "questionLimitMs": s.question_limit_ms,
            "reviewLimitMs": s.review_limit_ms,
            "totalPauseMs": self.current_round_pause_ms(),
            "timeDrainFlag": s.time_drain_flag,
            "timeDrainReviewLast": int(s.time_drain_review_last),
            "timeDrainAutoPauseEnabled": int(s.time_drain_auto_pause_enabled),
            "timeDrainAutoPaused": int(s.time_drain_auto_paused),
            "timeDrainAutoPauseElapsedMs": int(s.time_drain_auto_pause_elapsed_ms),
            "reviewLaterFlag": s.review_later_flag,
            "timerPolicySource": s.current_timer_policy_source,
            "timerPolicyMode": s.current_timer_policy_mode,
            "timerPolicyQuestionExtraMs": s.current_timer_policy_question_extra_ms,
            "timerPolicyAnswerExtraMs": s.current_timer_policy_answer_extra_ms,
            "timerPolicyQuestionLimitMs": s.current_timer_policy_question_limit_ms,
            "timerPolicyAnswerLimitMs": s.current_timer_policy_answer_limit_ms,
        }

    def export_runtime(self) -> Dict[str, Any]:
        s = self.state
        return {
            "synced": bool(s.synced),
            "session_active": bool(s.session_active),
            "first_card_free": bool(s.first_card_free),
            "phase": str(s.phase),
            "phase_start_epoch_ms": int(s.phase_start_epoch_ms),
            "phase_limit_ms": int(s.phase_limit_ms),
            "lab_bank_ms": s.lab_bank_ms if self.trial_bank else 120000,
            "bank_expired": self.trial_bank and s.bank_expired,
            "bank_final": s.bank_final,
            "question_budget_ms": self.card.question_budget_ms,
            "phase_base_limit_ms": int(s.phase_base_limit_ms),
            "phase_boost_remaining_ms": int(s.phase_boost_remaining_ms),
            "phase_boost_anchor_epoch_ms": int(s.phase_boost_anchor_epoch_ms),
            "answer_shown": bool(s.answer_shown),
            "current_card_index": int(s.current_card_index),
            "current_card_id": str(s.current_card_id),
            "deck_name": str(s.deck_name),
            "current_card_flag": int(s.current_card_flag),
            "previous_card_flag": int(s.previous_card_flag),
            "answered_cards": int(s.answered_cards),
            "skipped_cards": int(s.skipped_cards),
            "score": int(s.score),
            "streak": int(s.streak),
            "streak_multiplier": float(s.streak_multiplier),
            "boost_charges": int(s.boost_charges),
            "boost_charge_progress": int(s.boost_charge_progress),
            "boosts_used": int(s.boosts_used),
            "paused": bool(s.paused),
            "paused_remaining_ms": int(s.paused_remaining_ms),
            "failure_visual_active": bool(s.failure_visual_active),
            "last_satellite_color": str(s.last_satellite_color),
            "satellite_colors": list(s.satellite_colors),
            "timeout_phase_latch": str(s.timeout_phase_latch),
            "skip_pending": bool(s.skip_pending),
            "total_pause_ms": int(s.total_pause_ms),
            "pause_started_epoch_ms": int(s.pause_started_epoch_ms),
            "pause_count_started_epoch_ms": int(s.pause_count_started_epoch_ms),
            "pause_origin": str(s.pause_origin),
            "time_drain_auto_paused": bool(s.time_drain_auto_paused),
            "time_drain_auto_pause_elapsed_ms": int(s.time_drain_auto_pause_elapsed_ms),
            "current_timer_policy_source": str(s.current_timer_policy_source),
            "current_timer_policy_mode": str(s.current_timer_policy_mode),
            "current_timer_policy_question_extra_ms": int(s.current_timer_policy_question_extra_ms),
            "current_timer_policy_answer_extra_ms": int(s.current_timer_policy_answer_extra_ms),
            "card": {
                "question_elapsed_ms": int(self.card.question_elapsed_ms),
                "question_free": bool(self.card.question_free),
                "answer_elapsed_ms": int(self.card.answer_elapsed_ms),
            },
        }

    def restore_runtime(self, runtime: Dict[str, Any]) -> None:
        if not isinstance(runtime, dict):
            return
        s = self.state
        phase = str(runtime.get("phase", "idle") or "idle")
        if phase not in {"idle", "question", "answer"}:
            phase = "idle"
        s.synced = bool(runtime.get("synced", False))
        s.session_active = bool(runtime.get("session_active", False))
        s.first_card_free = bool(runtime.get("first_card_free", False))
        s.phase = phase
        s.phase_start_epoch_ms = max(0, int(runtime.get("phase_start_epoch_ms", 0) or 0))
        s.bank_expired = self.trial_bank and bool(runtime.get("bank_expired"))
        s.bank_final = int(runtime.get("bank_final", 0))
        s.lab_bank_ms = 0 if s.bank_expired else max(1, int(runtime.get("lab_bank_ms", 120000) or 120000))
        s.phase_limit_ms = max(0, int(runtime.get("phase_limit_ms", 0) or 0))
        s.phase_base_limit_ms = max(
            0,
            min(
                s.phase_limit_ms,
                int(runtime.get("phase_base_limit_ms", s.phase_limit_ms) or 0),
            ),
        )
        s.phase_boost_remaining_ms = max(0, int(runtime.get("phase_boost_remaining_ms", 0) or 0))
        s.phase_boost_anchor_epoch_ms = max(0, int(runtime.get("phase_boost_anchor_epoch_ms", 0) or 0))
        s.answer_shown = bool(runtime.get("answer_shown", False))
        s.current_card_index = max(0, int(runtime.get("current_card_index", 0) or 0))
        s.current_card_id = str(runtime.get("current_card_id", "") or "")
        s.deck_name = str(runtime.get("deck_name", "") or "")
        s.current_card_flag = max(0, int(runtime.get("current_card_flag", 0) or 0))
        s.previous_card_flag = max(0, int(runtime.get("previous_card_flag", 0) or 0))
        s.answered_cards = max(0, int(runtime.get("answered_cards", 0) or 0))
        s.skipped_cards = max(0, int(runtime.get("skipped_cards", 0) or 0))
        s.score = max(0, int(runtime.get("score", 0) or 0))
        s.streak = max(0, int(runtime.get("streak", 0) or 0))
        s.streak_multiplier = max(1.0, float(runtime.get("streak_multiplier", 1.0) or 1.0))
        s.boost_charges = max(
            0,
            min(s.max_boost_charges, int(runtime.get("boost_charges", s.starting_boost_charges) or 0)),
        )
        s.boost_charge_progress = max(
            0,
            min(s.cards_per_boost_charge - 1, int(runtime.get("boost_charge_progress", 0) or 0)),
        )
        s.boosts_used = max(0, int(runtime.get("boosts_used", 0) or 0))
        s.paused = bool(runtime.get("paused", False))
        s.paused_remaining_ms = max(0, int(runtime.get("paused_remaining_ms", 0) or 0))
        s.failure_visual_active = bool(runtime.get("failure_visual_active", False))
        s.last_satellite_color = str(runtime.get("last_satellite_color", "green") or "green")
        raw_colors = runtime.get("satellite_colors", [])
        s.satellite_colors = [str(color) for color in raw_colors] if isinstance(raw_colors, list) else []
        s.timeout_phase_latch = str(runtime.get("timeout_phase_latch", "") or "")
        s.skip_pending = bool(runtime.get("skip_pending", False))
        s.total_pause_ms = max(0, int(runtime.get("total_pause_ms", 0) or 0))
        s.pause_started_epoch_ms = max(0, int(runtime.get("pause_started_epoch_ms", 0) or 0))
        s.pause_count_started_epoch_ms = max(0, int(runtime.get("pause_count_started_epoch_ms", 0) or 0))
        s.pause_origin = str(runtime.get("pause_origin", "") or "")
        s.time_drain_auto_paused = bool(runtime.get("time_drain_auto_paused", False))
        s.time_drain_auto_pause_elapsed_ms = max(
            0, int(runtime.get("time_drain_auto_pause_elapsed_ms", 0) or 0)
        )
        s.current_timer_policy_source = str(runtime.get("current_timer_policy_source", "") or "")
        s.current_timer_policy_mode = self._normalize_timer_policy_mode(runtime.get("current_timer_policy_mode", TIMER_POLICY_NORMAL))
        s.current_timer_policy_question_extra_ms = max(0, int(runtime.get("current_timer_policy_question_extra_ms", 0) or 0))
        s.current_timer_policy_answer_extra_ms = max(0, int(runtime.get("current_timer_policy_answer_extra_ms", 0) or 0))
        s.current_timer_policy_question_limit_ms = int(runtime.get("current_timer_policy_question_limit_ms", -1))
        s.current_timer_policy_answer_limit_ms = int(runtime.get("current_timer_policy_answer_limit_ms", -1))
        raw_card = runtime.get("card", {})
        if isinstance(raw_card, dict):
            self.card = CardRuntime(
                question_budget_ms=max(0, int(runtime.get("question_budget_ms", 0))),
                question_elapsed_ms=max(0, int(raw_card.get("question_elapsed_ms", 0) or 0)),
                question_free=bool(raw_card.get("question_free", False)),
                answer_elapsed_ms=max(0, int(raw_card.get("answer_elapsed_ms", 0) or 0)),
            )
        if s.phase == "idle" or not s.current_card_id:
            s.phase = "idle"
            s.phase_start_epoch_ms = 0
            s.phase_limit_ms = 0
            s.phase_base_limit_ms = 0
            s.phase_boost_remaining_ms = 0
            s.phase_boost_anchor_epoch_ms = 0
            s.paused = False
            s.paused_remaining_ms = 0
            s.time_drain_auto_paused = False
            s.time_drain_auto_pause_elapsed_ms = 0
        elif not s.time_drain_auto_pause_enabled or not self._is_time_drain_card():
            self._clear_time_drain_auto_pause()

    def hard_reset(self) -> None:
        preferences = self._capture_user_preferences()
        self.state = CompanionState()
        self.card = CardRuntime()
        self._restore_user_preferences(preferences)
        self.state.boost_charges = self.state.starting_boost_charges
        self.state.boost_charge_progress = 0
        self.state.boosts_used = 0
        self._last_review_metrics = None
        self._publish("reset", "Run reset.")

    def reset_settings_to_defaults(self) -> str:
        s = self.state
        s.question_limit_ms = ANSWER_LIMIT_MS
        s.review_limit_ms = REVIEW_LIMIT_MS
        s.time_drain_flag = 2
        s.time_drain_review_last = False
        s.time_drain_auto_pause_enabled = False
        self._clear_time_drain_auto_pause()
        s.review_later_flag = 4
        s.audio_enabled = DEFAULT_AUDIO_ENABLED
        s.selected_audio_file = DEFAULT_AUDIO_FILE
        s.audio_event_files = default_audio_event_files()
        s.audio_event_volumes = default_audio_event_volumes()
        s.countdown_audio_enabled = DEFAULT_COUNTDOWN_AUDIO_ENABLED
        s.countdown_audio_file = DEFAULT_COUNTDOWN_AUDIO_FILE
        s.countdown_audio_volume = DEFAULT_AUDIO_VOLUME_PERCENT
        s.countdown_warning_seconds = DEFAULT_COUNTDOWN_WARNING_SECONDS
        s.countdown_audio_alignment_ms = DEFAULT_COUNTDOWN_AUDIO_ALIGNMENT_MS
        s.haptics_enabled = True
        s.haptic_controller_profile = "standard"
        s.haptic_event_patterns = default_haptic_event_patterns()
        s.visuals_enabled = True
        s.show_card_timer = True
        s.show_side_panel_timer = True
        s.free_first_card_on_review_entry = True
        s.answer_timeout_breaks_streak = True
        s.gameplay_mode = GAMEPLAY_MODE_TIME_BOOST
        s.no_pause_mode = False
        s.no_undo_mode = False
        s.show_focus_mode_toggles = True
        s.boost_seconds = DEFAULT_BOOST_SECONDS
        s.max_boost_charges = DEFAULT_MAX_BOOST_CHARGES
        s.starting_boost_charges = DEFAULT_STARTING_BOOST_CHARGES
        s.timer_number_mode = "decimal"
        s.card_timer_number_mode = "decimal"
        s.pause_answer_timer = False
        s.boost_earning_ratings = [1, 2, 3, 4]
        s.cards_per_boost_charge = DEFAULT_CARDS_PER_BOOST_CHARGE
        s.boost_charges = min(s.boost_charges, s.max_boost_charges)
        s.boost_charge_progress = min(s.boost_charge_progress, s.cards_per_boost_charge - 1)
        s.orbit_animation_enabled = True
        s.reduced_motion_enabled = False
        s.custom_timer_colors = False
        s.custom_timer_color_level = 0.0
        s.sidebar_collapsed = False
        s.appearance_mode = "midnight"
        s.custom_colors = {}
        self.set_current_timer_policy()

        if s.phase == "question" and not s.first_card_free:
            s.phase_limit_ms = self._question_phase_limit_ms(is_free=False)
        elif s.phase == "answer":
            s.phase_limit_ms = self._answer_phase_limit_ms()
        s.phase_base_limit_ms = s.phase_limit_ms
        s.phase_boost_remaining_ms = 0
        s.phase_boost_anchor_epoch_ms = 0

        self._publish("settings", "Settings reset to defaults.")
        return "settings"

    def set_test_streak(self, streak: int) -> str:
        """Set deterministic visual state for developer performance testing."""
        s = self.state
        next_streak = max(0, min(5000, int(streak or 0)))
        palette = ("red", "yellow", "green", "blue")
        s.streak = next_streak
        s.streak_multiplier = (
            1.0 if s.gameplay_mode == GAMEPLAY_MODE_TIME_BOOST else self._multiplier_for_streak(next_streak)
        )
        s.satellite_colors = [palette[index % len(palette)] for index in range(next_streak)]
        s.last_satellite_color = s.satellite_colors[-1] if s.satellite_colors else "green"
        s.failure_visual_active = False
        self._publish("settings", f"Developer test streak set to {next_streak}.")
        return "settings"

    def set_enabled(self, enabled: bool) -> Optional[str]:
        s = self.state
        next_enabled = bool(enabled)
        if s.enabled == next_enabled:
            return None
        s.enabled = next_enabled
        self._clear_pause_state(accumulate_active=True)
        self._clear_time_drain_auto_pause()
        s.phase = "idle"
        s.phase_start_epoch_ms = 0
        s.phase_limit_ms = 0
        s.phase_base_limit_ms = 0
        s.phase_boost_remaining_ms = 0
        s.phase_boost_anchor_epoch_ms = 0
        s.answer_shown = False
        s.timeout_phase_latch = ""
        self.card = CardRuntime()
        if next_enabled:
            self._publish("enabled", "Speed Streak turned on.")
            return "enabled"
        self._publish("disabled", "Speed Streak turned off.")
        return "disabled"

    def sync_on_question(
        self,
        *,
        card_id: str,
        deck_name: str,
        card_flag: int = 0,
        timer_policy: dict[str, Any] | None = None,
        is_free: bool = True,
    ) -> None:
        s = self.state
        self.set_current_timer_policy(**(timer_policy or {}))
        if s.current_card_index < 1:
            s.current_card_index = 1
        s.previous_card_flag = s.current_card_flag
        s.current_card_id = card_id
        s.deck_name = deck_name
        s.current_card_flag = int(card_flag or 0)
        s.synced = True
        s.session_active = True
        s.answer_shown = False
        s.first_card_free = bool(is_free)
        s.failure_visual_active = False
        self.begin_question_phase(is_free=bool(is_free))
        self._sync_time_drain_auto_pause_for_current_card()
        if is_free:
            self._publish("sync", "Review started. First card is free.")
        else:
            self._publish("sync", "Synced on question side.")

    def sync_visible_question_surface(
        self,
        *,
        card_id: str,
        deck_name: str,
        card_flag: int = 0,
        timer_policy: dict[str, Any] | None = None,
        review_entry: bool = False,
    ) -> str:
        s = self.state
        self.set_current_timer_policy(**(timer_policy or {}))
        entry_is_free = bool(review_entry and s.free_first_card_on_review_entry)
        if not s.synced and s.enabled:
            self.sync_on_question(
                card_id=card_id,
                deck_name=deck_name,
                card_flag=card_flag,
                timer_policy=timer_policy,
                is_free=entry_is_free,
            )
            return "sync"

        if not s.synced:
            s.synced = True
            s.session_active = True
            if s.current_card_index < 1:
                s.current_card_index = 1

        previous_card_id = str(s.current_card_id or "")
        same_question_resync = bool(
            previous_card_id == str(card_id)
            and s.phase == "question"
            and not s.answer_shown
        )
        s.previous_card_flag = s.current_card_flag
        s.current_card_id = card_id
        s.deck_name = deck_name
        s.current_card_flag = int(card_flag or 0)
        s.synced = True
        s.session_active = True

        if not s.enabled:
            s.phase = "idle"
            s.phase_start_epoch_ms = 0
            s.phase_limit_ms = 0
            s.phase_base_limit_ms = 0
            s.phase_boost_remaining_ms = 0
            s.phase_boost_anchor_epoch_ms = 0
            s.answer_shown = False
            s.first_card_free = False
            s.failure_visual_active = False
            s.skip_pending = False
            self._clear_pause_state(accumulate_active=True)
            s.timeout_phase_latch = ""
            self.card = CardRuntime()
            self._publish("question-idle", "Question surface synced while off.")
            return "question-idle"

        if s.current_card_index < 1:
            s.current_card_index = 1
        elif previous_card_id and previous_card_id != card_id:
            s.current_card_index += 1

        if entry_is_free:
            s.failure_visual_active = False
            self.begin_question_phase(is_free=True)
            self._sync_time_drain_auto_pause_for_current_card()
            self._publish("sync", "Review started. First card is free.")
            return "sync"

        if same_question_resync:
            self._publish("question", "Question surface re-synced.")
            return "question"

        s.failure_visual_active = False
        self.begin_question_phase(is_free=False)
        self._sync_time_drain_auto_pause_for_current_card()
        self._publish("question", "Question surface synced.")
        return "question"

    def sync_visible_answer_surface(
        self,
        *,
        card_id: str,
        deck_name: str,
        card_flag: int = 0,
        timer_policy: dict[str, Any] | None = None,
    ) -> str:
        s = self.state
        if timer_policy is not None:
            self.set_current_timer_policy(**timer_policy)
        if not s.synced:
            s.synced = True
            s.session_active = True
            if s.current_card_index < 1:
                s.current_card_index = 1

        previous_card_id = str(s.current_card_id or "")
        current_card_is_free = bool(previous_card_id == str(card_id) and self.card.question_free)
        s.previous_card_flag = s.current_card_flag
        s.current_card_id = card_id
        s.deck_name = deck_name
        s.current_card_flag = int(card_flag or 0)
        s.answer_shown = True
        s.first_card_free = current_card_is_free
        s.failure_visual_active = False
        s.skip_pending = False

        if not s.enabled:
            s.phase = "idle"
            s.phase_start_epoch_ms = 0
            s.phase_limit_ms = 0
            s.phase_base_limit_ms = 0
            s.phase_boost_remaining_ms = 0
            s.phase_boost_anchor_epoch_ms = 0
            self._clear_pause_state(accumulate_active=True)
            s.timeout_phase_latch = ""
            self.card = CardRuntime()
            self._publish("answer-idle", "Answer surface synced while off.")
            return "answer-idle"

        if previous_card_id == str(card_id) and s.phase == "answer":
            self._publish("show-answer", "Answer surface re-synced.")
            return "reveal"

        question_budget_ms = 0
        question_elapsed_ms = 0
        if s.phase == "question" and s.phase_start_epoch_ms > 0:
            question_elapsed_ms = self._phase_elapsed_ms()
            self._settle_question_trial()
            question_budget_ms = self.card.question_budget_ms

        self.card = CardRuntime(
            question_budget_ms=question_budget_ms,
            question_elapsed_ms=question_elapsed_ms,
            question_free=current_card_is_free,
            answer_elapsed_ms=0,
        )
        self.begin_answer_phase()
        self._publish("show-answer", "Answer surface synced.")
        return "reveal"

    def on_question_shown(
        self,
        *,
        card_id: str,
        deck_name: str,
        card_flag: int = 0,
        timer_policy: dict[str, Any] | None = None,
    ) -> Optional[str]:
        s = self.state
        self.set_current_timer_policy(**(timer_policy or {}))
        s.previous_card_flag = s.current_card_flag
        s.current_card_id = card_id
        s.deck_name = deck_name
        s.current_card_flag = int(card_flag or 0)

        if not s.synced:
            self.sync_on_question(card_id=card_id, deck_name=deck_name, card_flag=card_flag, timer_policy=timer_policy)
            return "sync"

        if s.skip_pending:
            s.skip_pending = False
            if s.current_card_index < 1:
                s.current_card_index = 1
            else:
                s.current_card_index += 1
            self.begin_question_phase(is_free=False)
            self._sync_time_drain_auto_pause_for_current_card()
            self._publish("question", "Next question started.")
            return "question"

        if s.phase == "idle":
            self.begin_question_phase(is_free=False)
            self._sync_time_drain_auto_pause_for_current_card()
            self._publish("question", "Question armed.")
            return "question"

        if s.phase != "question" or s.answer_shown:
            self._advance_to_next_question("question", "Next question started.")
            self._sync_time_drain_auto_pause_for_current_card()
            return "question"

        return None

    def on_flag_changed(self, *, card_flag: int) -> Optional[str]:
        s = self.state
        next_flag = int(card_flag or 0)
        if next_flag == s.current_card_flag:
            return None
        previous_flag = s.current_card_flag
        s.previous_card_flag = previous_flag
        s.current_card_flag = next_flag
        if self._is_time_drain_card():
            self._sync_time_drain_auto_pause_for_current_card()
        else:
            self._clear_time_drain_auto_pause(resume_timer=True)
        if s.review_later_flag > 0 and previous_flag != s.review_later_flag and next_flag == s.review_later_flag:
            self._publish("review-later-added", "Review Later")
            return "review-later-added"
        if s.review_later_flag > 0 and previous_flag == s.review_later_flag and next_flag != s.review_later_flag:
            self._publish("review-later-removed", "Removed from 'Review Later'")
            return "review-later-removed"
        self._publish("flag-change", f"Flag changed to {next_flag}.")
        return "flag-change"

    def on_answer_shown(self) -> Optional[str]:
        s = self.state
        if not s.enabled or not s.synced or s.phase != "question":
            return None

        self._settle_question_trial()
        self.card.question_elapsed_ms = self._phase_elapsed_ms()

        s.answer_shown = True
        s.first_card_free = bool(self.card.question_free)
        self.begin_answer_phase()
        text = "Answer revealed on first synced free card." if self.card.question_free else "Answer revealed."
        self._publish("show-answer", text)
        return "reveal"

    def on_skip(self) -> Optional[str]:
        s = self.state
        if not s.enabled or not s.synced:
            return None
        if self.trial_bank and s.phase_limit_ms > 0:
            s.lab_bank_ms = max(1, s.phase_limit_ms - self._phase_elapsed_ms())
        s.skipped_cards += 1
        s.skip_pending = True
        s.phase = "idle"
        s.phase_start_epoch_ms = 0
        s.phase_limit_ms = 0
        s.phase_base_limit_ms = 0
        s.phase_boost_remaining_ms = 0
        s.phase_boost_anchor_epoch_ms = 0
        s.answer_shown = False
        self._clear_pause_state(accumulate_active=True)
        s.timeout_phase_latch = ""
        self.card = CardRuntime()
        self._publish("skip", "Card buried / skipped.")
        return "skip"

    def on_rate(self, ease: int) -> Optional[str]:
        s = self.state
        if not s.enabled or not s.synced or s.phase != "answer" or s.paused:
            return None

        rating_name = {1: "Again", 2: "Hard", 3: "Good", 4: "Easy"}.get(ease, "Good")
        answer_elapsed_ms = self._phase_elapsed_ms()
        total_active_ms = max(0, self.card.question_elapsed_ms + answer_elapsed_ms)
        expired = self.trial_bank and s.bank_expired
        # Completing an expired card still records its Anki rating and time.
        if self.trial_bank and not expired:
            if s.phase_limit_ms > 0:
                s.lab_bank_ms = max(0, s.phase_limit_ms - answer_elapsed_ms)
            if self.card.question_budget_ms > 0 or s.phase_limit_ms > 0:
                s.lab_bank_ms += 12000
        elif not expired and self.trial_saved:
            s.lab_saved_ms = self.pace_at_side_start()
            if s.phase_base_limit_ms > 0:
                s.lab_saved_ms += s.phase_base_limit_ms - answer_elapsed_ms
        s.answered_cards += 1
        s.failure_visual_active = False

        # Rating the answer completes the card. Boost progress deliberately
        # does not depend on whether either side was timed or finished before
        # its deadline; every completed card follows the same earning rule.
        charge_earned = False
        charge_detail = ""
        if not expired and s.gameplay_mode == GAMEPLAY_MODE_TIME_BOOST:
            charge_earned = self._advance_boost_charge_progress() if ease in s.boost_earning_ratings else False
            charge_detail = (
                f"Boost earned ({s.boost_charges}/{s.max_boost_charges})"
                if charge_earned
                else (
                    f"Boosts full ({s.boost_charges}/{s.max_boost_charges})"
                    if s.boost_charges >= s.max_boost_charges
                    else f"Boost {s.boost_charge_progress}/{s.cards_per_boost_charge}"
                )
            )

        if ease == 1:
            event_type = "again"
            color = "red"
            base_points = 1
        elif ease == 2:
            event_type = "hard"
            color = "yellow"
            base_points = 2
        elif ease == 3:
            event_type = "good"
            color = "green"
            base_points = 3
        else:
            event_type = "easy"
            color = "blue"
            base_points = 4

        if expired:
            event_text = "Time bank exhausted. New run begins on the next timed card."
        elif s.visuals_enabled:
            s.streak += 1
            s.last_satellite_color = color
            s.satellite_colors.append(color)
            if s.gameplay_mode == GAMEPLAY_MODE_TIME_BOOST:
                s.streak_multiplier = 1.0
                event_text = f"{rating_name}: streak {s.streak} | {charge_detail}"
            else:
                multiplier = self._multiplier_for_streak(s.streak)
                s.streak_multiplier = multiplier
                reward = max(1, round(base_points * multiplier))
                s.score += reward
                event_text = f"{rating_name}: +{reward} score | streak {s.streak} | x{multiplier:.2f}"
        else:
            s.streak = 0
            s.streak_multiplier = 1.0
            s.failure_visual_active = False
            s.last_satellite_color = color
            s.satellite_colors = []
            event_text = f"{rating_name}: vibration-only mode"
        self._last_review_metrics = {
            "card_id": int(s.current_card_id or 0),
            "deck_name": s.deck_name,
            "bank_expired": expired,
            "active_ms": total_active_ms,
            "ease": int(ease),
            "correct": int(ease != 1),
        }
        self._advance_to_next_question(event_type, event_text)
        return event_type

    def capture_review_undo_snapshot(self) -> ReviewUndoSnapshot:
        return ReviewUndoSnapshot(
            state=deepcopy(self.state),
            card=deepcopy(self.card),
            last_review_metrics=deepcopy(self._last_review_metrics),
        )

    def commit_review_undo_snapshot(self, snapshot: ReviewUndoSnapshot) -> None:
        self._review_undo_stack.append(snapshot)

    def clear_review_undo_history(self) -> None:
        self._review_undo_stack.clear()

    def discard_review_undo_snapshot(self, snapshot: ReviewUndoSnapshot) -> None:
        preferences = self._capture_user_preferences()
        self.state = deepcopy(snapshot.state)
        self.card = deepcopy(snapshot.card)
        self._last_review_metrics = deepcopy(snapshot.last_review_metrics)
        self._restore_user_preferences(preferences)

    def undo_last_review(self) -> bool:
        if not self._review_undo_stack:
            return False
        snapshot = self._review_undo_stack.pop()
        self.discard_review_undo_snapshot(snapshot)
        self._publish("undo", "Last review undone.")
        return True

    def notify_undo_blocked(self) -> str:
        self._publish("undo-blocked", "No Undo mode is active.")
        return "undo-blocked"

    def begin_question_phase(self, *, is_free: bool) -> None:
        s = self.state
        self._clear_pause_state(accumulate_active=True)
        self._clear_time_drain_auto_pause()
        if s.bank_expired:
            s.bank_expired = False
            s.lab_bank_ms = 120000
        self.card = CardRuntime(question_elapsed_ms=0, question_free=is_free, answer_elapsed_ms=0)
        s.phase = "question"
        s.phase_start_epoch_ms = now_epoch_ms()
        s.phase_limit_ms = self._question_phase_limit_ms(is_free=is_free)
        s.phase_base_limit_ms = s.phase_limit_ms
        s.phase_boost_remaining_ms = 0
        s.phase_boost_anchor_epoch_ms = 0
        s.answer_shown = False
        s.first_card_free = is_free
        s.session_active = True
        s.skip_pending = False
        s.timeout_phase_latch = ""

    def begin_answer_phase(self) -> None:
        s = self.state
        self._clear_pause_state(accumulate_active=True)
        if not self._is_time_drain_card():
            self._clear_time_drain_auto_pause()
        elif s.time_drain_auto_paused:
            s.time_drain_auto_pause_elapsed_ms = 0
        s.phase = "answer"
        s.phase_start_epoch_ms = now_epoch_ms()
        s.phase_limit_ms = self._answer_phase_limit_ms()
        s.phase_base_limit_ms = s.phase_limit_ms
        s.phase_boost_remaining_ms = 0
        s.phase_boost_anchor_epoch_ms = 0
        s.timeout_phase_latch = ""

    def toggle_pause(self, *, count_in_stats: bool = True) -> Optional[str]:
        s = self.state
        if not s.enabled or not s.visuals_enabled or not s.synced or s.phase == "idle":
            return None
        if s.phase_limit_ms <= 0:
            return None

        # No Pause is a focus rule for deliberate/manual pauses. The controller
        # passes count_in_stats=False for safety pauses while Anki leaves Review.
        # A safety-paused timer must always be resumable on review re-entry.
        if s.no_pause_mode and count_in_stats and not s.paused:
            self._publish("pause-blocked", "No Pause mode is active.")
            return "pause-blocked"

        if s.paused:
            s.paused = False
            resume_ms = now_epoch_ms()
            if s.paused_remaining_ms > 0:
                s.phase_start_epoch_ms = resume_ms - (s.phase_limit_ms - s.paused_remaining_ms)
            if s.phase_boost_remaining_ms > 0:
                s.phase_boost_anchor_epoch_ms = resume_ms
            self._accumulate_counted_pause_time()
            s.paused_remaining_ms = 0
            s.pause_started_epoch_ms = 0
            s.pause_count_started_epoch_ms = 0
            s.pause_origin = ""
            self._publish("resume", "Timer resumed.")
            return "resume"

        now_ms = now_epoch_ms()
        elapsed = max(0, now_ms - s.phase_start_epoch_ms)
        s.paused_remaining_ms = max(0, s.phase_limit_ms - elapsed)
        s.phase_boost_remaining_ms = self._current_phase_boost_remaining_ms(now_ms)
        s.phase_boost_anchor_epoch_ms = 0
        s.paused = True
        s.pause_started_epoch_ms = now_ms
        s.pause_count_started_epoch_ms = now_ms if count_in_stats else 0
        s.pause_origin = "manual" if count_in_stats else "non-review"
        self._publish("pause", "Timer paused.")
        return "pause"

    def set_time_drain_auto_pause_enabled(self, enabled: bool) -> Optional[str]:
        """Enable the non-blocking Time Drain timer freeze preference."""
        s = self.state
        next_enabled = bool(enabled)
        changed = s.time_drain_auto_pause_enabled != next_enabled
        s.time_drain_auto_pause_enabled = next_enabled
        self._sync_time_drain_auto_pause_for_current_card()
        if not changed:
            return None
        self._publish(
            "time-drain-auto-pause",
            "Time Drain auto-pause turned on." if next_enabled else "Time Drain auto-pause turned off.",
        )
        return "time-drain-auto-pause"

    def _is_time_drain_card(self) -> bool:
        s = self.state
        return bool(
            s.time_drain_flag > 0
            and s.current_card_flag == s.time_drain_flag
            and s.current_timer_policy_source != "time_drain_flag"
            and s.current_timer_policy_mode != TIMER_POLICY_NO_TIMEOUT
        )

    def _sync_time_drain_auto_pause_for_current_card(self) -> None:
        s = self.state
        if (
            not s.time_drain_auto_pause_enabled
            or not s.enabled
            or not s.visuals_enabled
            or s.phase not in {"question", "answer"}
            or s.phase_limit_ms <= 0
            or not self._is_time_drain_card()
        ):
            self._clear_time_drain_auto_pause(resume_timer=True)
            return
        if not s.time_drain_auto_paused:
            s.time_drain_auto_pause_elapsed_ms = min(s.phase_limit_ms, self._phase_elapsed_ms())
            s.time_drain_auto_paused = True

    def _clear_time_drain_auto_pause(self, *, resume_timer: bool = False) -> None:
        s = self.state
        if resume_timer and s.time_drain_auto_paused and s.phase_start_epoch_ms > 0:
            elapsed_ms = max(0, int(s.time_drain_auto_pause_elapsed_ms))
            s.phase_start_epoch_ms = now_epoch_ms() - elapsed_ms
            s.timeout_phase_latch = ""
        s.time_drain_auto_paused = False
        s.time_drain_auto_pause_elapsed_ms = 0

    def update_gameplay_settings(
        self,
        *,
        gameplay_mode: str,
        no_pause_mode: bool,
        boost_seconds: float,
        max_boost_charges: int,
        starting_boost_charges: int,
        cards_per_boost_charge: int,
        no_undo_mode: bool = False,
        show_focus_mode_toggles: bool = True,
    ) -> str:
        s = self.state
        previous_mode = s.gameplay_mode
        s.gameplay_mode = self._normalize_gameplay_mode(gameplay_mode)
        s.no_pause_mode = bool(no_pause_mode)
        s.no_undo_mode = bool(no_undo_mode)
        s.show_focus_mode_toggles = bool(show_focus_mode_toggles)
        s.boost_seconds = max(0.5, min(120.0, float(boost_seconds)))
        s.max_boost_charges = max(1, min(20, int(max_boost_charges)))
        s.starting_boost_charges = max(0, min(s.max_boost_charges, int(starting_boost_charges)))
        s.cards_per_boost_charge = max(1, min(100, int(cards_per_boost_charge)))
        s.boost_charges = max(0, min(s.max_boost_charges, int(s.boost_charges)))
        s.boost_charge_progress = max(0, min(s.cards_per_boost_charge - 1, int(s.boost_charge_progress)))

        if previous_mode != s.gameplay_mode and s.gameplay_mode == GAMEPLAY_MODE_TIME_BOOST:
            s.boost_charges = s.starting_boost_charges
            s.boost_charge_progress = 0
        if s.gameplay_mode == GAMEPLAY_MODE_TIME_BOOST:
            s.streak_multiplier = 1.0

        self._publish(
            "settings",
            "Gameplay mode updated to Time Boost." if s.gameplay_mode == GAMEPLAY_MODE_TIME_BOOST else "Gameplay mode updated to Legacy Points.",
        )
        return "settings"

    def set_focus_rule(self, rule: str, enabled: bool) -> Optional[str]:
        normalized = str(rule or "").strip().lower().replace("_", "-")
        if normalized == "no-pause":
            self.state.no_pause_mode = bool(enabled)
            label = "No Pause"
        elif normalized == "no-undo":
            self.state.no_undo_mode = bool(enabled)
            label = "No Undo"
        else:
            return None
        status = "on" if enabled else "off"
        self._publish("focus-rule", f"{label} mode {status}.")
        return "focus-rule"

    def time_boost_unavailable_reason(self) -> str:
        s = self.state
        if s.gameplay_mode != GAMEPLAY_MODE_TIME_BOOST:
            return "Time Boost mode is off."
        if not s.enabled:
            return "Speed Streak is off."
        if not s.visuals_enabled:
            return "Time Boost is unavailable while visuals are off."
        if not s.synced or s.phase not in {"question", "answer"}:
            return "Wait for the next timed card."
        if s.paused:
            return "Resume the timer before using a Boost."
        if s.first_card_free:
            return "The first card is free, no Boost needed."
        if s.current_timer_policy_mode == TIMER_POLICY_NO_TIMEOUT:
            return "This card is untimed."
        if s.phase_limit_ms <= 0 or s.phase_start_epoch_ms <= 0:
            return "This card has no active timer."
        if s.boost_charges <= 0:
            return "No Boosts are available."
        if self._phase_elapsed_ms() >= s.phase_limit_ms:
            return "The timer has already expired."
        return ""

    def can_use_time_boost(self) -> bool:
        if self.trial_bank:
            return False
        return not self.time_boost_unavailable_reason()

    def notify_time_boost_unavailable(self) -> str:
        reason = self.time_boost_unavailable_reason() or "Time Boost is unavailable."
        self._publish("time-boost-blocked", reason)
        return "time-boost-blocked"

    def use_time_boost(self) -> Optional[str]:
        s = self.state
        if not self.can_use_time_boost():
            return None
        added_ms = max(500, int(round(s.boost_seconds * 1000)))
        boost_now_ms = now_epoch_ms()
        current_boost_ms = self._current_phase_boost_remaining_ms(boost_now_ms)
        s.boost_charges -= 1
        s.boosts_used += 1
        s.phase_limit_ms += added_ms
        s.phase_boost_remaining_ms = current_boost_ms + added_ms
        s.phase_boost_anchor_epoch_ms = boost_now_ms
        s.timeout_phase_latch = ""
        self._publish(
            "time-boost",
            f"Time Boost: +{s.boost_seconds:g}s | {s.boost_charges} Boost{'s' if s.boost_charges != 1 else ''} left.",
        )
        return "time-boost"

    def _current_phase_boost_remaining_ms(self, at_epoch_ms: int | None = None) -> int:
        s = self.state
        remaining = max(0, int(s.phase_boost_remaining_ms))
        anchor = max(0, int(s.phase_boost_anchor_epoch_ms))
        if s.paused or remaining <= 0 or anchor <= 0:
            return remaining
        current_ms = now_epoch_ms() if at_epoch_ms is None else int(at_epoch_ms)
        return max(0, remaining - max(0, current_ms - anchor))

    def current_round_pause_ms(self) -> int:
        s = self.state
        total = int(s.total_pause_ms)
        if s.paused and s.pause_count_started_epoch_ms > 0:
            total += max(0, now_epoch_ms() - s.pause_count_started_epoch_ms)
        return total

    def pause_counts_toward_stats(self) -> bool:
        s = self.state
        return bool(s.paused and s.pause_count_started_epoch_ms > 0)

    def set_pause_stat_tracking_active(self, active: bool) -> bool:
        s = self.state
        if not s.paused or s.pause_origin != "manual":
            return False
        if active:
            if s.pause_count_started_epoch_ms > 0:
                return False
            s.pause_count_started_epoch_ms = now_epoch_ms()
            return True
        if s.pause_count_started_epoch_ms <= 0:
            return False
        self._accumulate_counted_pause_time()
        return True

    def take_last_review_metrics(self) -> Optional[Dict[str, Any]]:
        metrics = self._last_review_metrics
        self._last_review_metrics = None
        return metrics

    def update_time_limits(
        self,
        *,
        question_seconds: float,
        answer_seconds: float,
        time_drain_flag: int | None = None,
        time_drain_review_last: bool | None = None,
        time_drain_auto_pause_enabled: bool | None = None,
        review_later_flag: int | None = None,
        audio_enabled: bool | None = None,
        selected_audio_file: str | None = None,
        audio_event_files: dict[str, str] | None = None,
        audio_event_volumes: dict[str, int] | None = None,
        countdown_audio_enabled: bool | None = None,
        countdown_audio_file: str | None = None,
        countdown_audio_volume: int | None = None,
        countdown_warning_seconds: int | None = None,
        countdown_audio_alignment_ms: int | None = None,
        visuals_enabled: bool | None = None,
        haptics_enabled: bool | None = None,
        haptic_controller_profile: str | None = None,
        haptic_event_patterns: dict[str, str] | None = None,
        timer_number_mode_value: str | None = None,
        card_timer_number_mode_value: str | None = None,
        pause_answer_timer: bool | None = None,
        boost_earning_ratings: list[int] | None = None,
        show_card_timer: bool | None = None,
        show_side_panel_timer: bool | None = None,
        free_first_card_on_review_entry: bool | None = None,
        answer_timeout_breaks_streak: bool | None = None,
        orbit_animation_enabled: bool | None = None,
        reduced_motion_enabled: bool | None = None,
        custom_timer_colors: bool | None = None,
        custom_timer_color_level: float | None = None,
        sidebar_collapsed: bool | None = None,
        appearance_mode: str | None = None,
        custom_colors: dict[str, str] | None = None,
    ) -> Optional[str]:
        s = self.state
        if timer_number_mode_value is not None:
            s.timer_number_mode = timer_number_mode(timer_number_mode_value)
        if card_timer_number_mode_value is not None:
            s.card_timer_number_mode = timer_number_mode(card_timer_number_mode_value)
        if pause_answer_timer is not None:
            s.pause_answer_timer = bool(pause_answer_timer)
        if boost_earning_ratings is not None:
            s.boost_earning_ratings = boost_ratings(boost_earning_ratings)
        question_ms = int(max(1, round(question_seconds * 1000)))
        answer_ms = int(max(1, round(answer_seconds * 1000)))
        s.question_limit_ms = question_ms
        s.review_limit_ms = answer_ms
        if time_drain_flag is not None:
            s.time_drain_flag = max(0, int(time_drain_flag))
        if time_drain_review_last is not None:
            s.time_drain_review_last = bool(time_drain_review_last)
        if time_drain_auto_pause_enabled is not None:
            s.time_drain_auto_pause_enabled = bool(time_drain_auto_pause_enabled)
            self._sync_time_drain_auto_pause_for_current_card()
        if review_later_flag is not None:
            s.review_later_flag = max(0, int(review_later_flag))
        if audio_enabled is not None:
            s.audio_enabled = bool(audio_enabled)
        if selected_audio_file is not None:
            s.selected_audio_file = str(selected_audio_file or DEFAULT_AUDIO_FILE).strip()
        if audio_event_files is not None:
            s.audio_event_files = normalize_audio_event_files(audio_event_files, fallback_file=s.selected_audio_file)
        if audio_event_volumes is not None:
            s.audio_event_volumes = normalize_audio_event_volumes(audio_event_volumes)
        if countdown_audio_enabled is not None:
            s.countdown_audio_enabled = bool(countdown_audio_enabled)
        if countdown_audio_file is not None:
            s.countdown_audio_file = str(countdown_audio_file or DEFAULT_COUNTDOWN_AUDIO_FILE).strip()
        if countdown_audio_volume is not None:
            s.countdown_audio_volume = normalize_audio_volume_percent(countdown_audio_volume)
        if countdown_warning_seconds is not None:
            s.countdown_warning_seconds = normalize_countdown_warning_seconds(countdown_warning_seconds)
        if countdown_audio_alignment_ms is not None:
            s.countdown_audio_alignment_ms = normalize_countdown_alignment_ms(countdown_audio_alignment_ms)
        if visuals_enabled is not None:
            s.visuals_enabled = bool(visuals_enabled)
        if haptics_enabled is not None:
            s.haptics_enabled = bool(haptics_enabled)
        if haptic_controller_profile is not None:
            s.haptic_controller_profile = normalize_haptic_controller_profile(haptic_controller_profile)
        if haptic_event_patterns is not None:
            s.haptic_event_patterns = normalize_haptic_event_patterns(haptic_event_patterns)
        if show_side_panel_timer is not None:
            s.show_side_panel_timer = bool(show_side_panel_timer)
        if show_card_timer is not None:
            s.show_card_timer = bool(show_card_timer)
        if free_first_card_on_review_entry is not None:
            s.free_first_card_on_review_entry = bool(free_first_card_on_review_entry)
        if answer_timeout_breaks_streak is not None:
            s.answer_timeout_breaks_streak = bool(answer_timeout_breaks_streak)
        if orbit_animation_enabled is not None:
            s.orbit_animation_enabled = bool(orbit_animation_enabled)
        if reduced_motion_enabled is not None:
            s.reduced_motion_enabled = bool(reduced_motion_enabled)
        if custom_timer_colors is not None:
            s.custom_timer_colors = bool(custom_timer_colors)
        if custom_timer_color_level is not None:
            s.custom_timer_color_level = max(-1.0, min(1.0, float(custom_timer_color_level)))
        if sidebar_collapsed is not None:
            s.sidebar_collapsed = bool(sidebar_collapsed)
        if appearance_mode is not None:
            normalized = str(appearance_mode).strip().lower() or "midnight"
            if normalized == "default":
                normalized = "classic"
            s.appearance_mode = normalized
        if custom_colors is not None:
            s.custom_colors = self._normalize_custom_colors(custom_colors)

        if not s.haptics_enabled and not s.visuals_enabled:
            s.visuals_enabled = True

        if s.phase == "question" and not s.first_card_free:
            s.phase_limit_ms = self._question_phase_limit_ms(is_free=False)
        elif s.phase == "answer":
            s.phase_limit_ms = self._answer_phase_limit_ms()

        # Settings can be opened while a timed answer is safety-paused.
        # Switching that phase to untimed must also release the blocking pause.
        if s.phase_limit_ms <= 0:
            self._clear_pause_state(accumulate_active=True)
            s.phase_base_limit_ms = 0
            s.phase_boost_remaining_ms = 0
            s.phase_boost_anchor_epoch_ms = 0

        if not s.visuals_enabled:
            self._clear_pause_state(accumulate_active=True)
            s.streak = 0
            s.streak_multiplier = 1.0
            s.failure_visual_active = False
            s.satellite_colors = []

        self._publish(
            "settings",
            f"Timers updated: question {question_seconds:.1f}s, answer {answer_seconds:.1f}s, time drain flag {s.time_drain_flag}, time drain review last {'on' if s.time_drain_review_last else 'off'}, time drain auto-pause {'on' if s.time_drain_auto_pause_enabled else 'off'}, review later flag {s.review_later_flag}, audio {'on' if s.audio_enabled else 'off'}, haptics {'on' if s.haptics_enabled else 'off'}, visuals {'on' if s.visuals_enabled else 'off'}, orbit animation {'on' if s.orbit_animation_enabled else 'off'}, reduced motion {'on' if s.reduced_motion_enabled else 'off'}, appearance {s.appearance_mode}.",
        )
        return "settings"

    def _normalize_custom_colors(
        self,
        custom_colors: dict[str, str],
        *,
        migrate_legacy_crystal: bool = False,
    ) -> dict[str, str]:
        normalized: dict[str, str] = {}
        for key in COLOR_KEYS:
            value = str(custom_colors.get(key, "") or "").strip()
            if not value:
                continue
            if not HEX_COLOR_RE.match(value):
                continue
            if len(value) == 4:
                value = "#" + "".join(ch * 2 for ch in value[1:])
            normalized[key] = value.lower()
        if migrate_legacy_crystal and "crystal" not in normalized and "core" in normalized:
            # Before the dedicated crystal swatch existed, Single Color
            # crystals inherited the sphere's central-orb color.
            normalized["crystal"] = normalized["core"]
        return normalized

    def check_timeout(self) -> Optional[str]:
        s = self.state
        if not s.enabled or not s.visuals_enabled or not s.synced or s.phase == "idle":
            return None
        if s.phase_limit_ms <= 0 or s.phase_start_epoch_ms <= 0:
            return None
        if s.current_timer_policy_mode == TIMER_POLICY_NO_TIMEOUT:
            return None
        if s.paused or s.time_drain_auto_paused:
            return None

        phase_key = f"{s.phase}:{s.phase_start_epoch_ms}"
        if s.timeout_phase_latch == phase_key:
            return None

        elapsed = max(0, now_epoch_ms() - s.phase_start_epoch_ms)
        if elapsed < s.phase_limit_ms:
            return None

        s.timeout_phase_latch = phase_key
        if not self.trial_bank and s.phase == "answer" and not s.answer_timeout_breaks_streak:
            s.failure_visual_active = False
            self._publish("answer-timeout", "Answer timeout: streak preserved.")
            return "answer-timeout"

        if self.trial_penalty and not self.trial_bank and s.gameplay_mode == GAMEPLAY_MODE_LEGACY:
            s.score = max(0, s.score - 1)
            self.restart_current_phase_timer()
            self._publish("point-penalty", "Time expired. One point deducted. Timer restarted.")
            return "point-penalty"
        if self.trial_bank:
            s.bank_expired = True
            s.bank_final = s.streak
            s.lab_bank_ms = 0
            s.phase_limit_ms = s.phase_base_limit_ms = 0
            s.phase_boost_remaining_ms = s.phase_boost_anchor_epoch_ms = 0
        s.streak = 0
        s.streak_multiplier = 1.0
        s.failure_visual_active = True
        s.satellite_colors = []
        self._publish("timeout", "Timeout: streak lost.")
        return "timeout"

    def _advance_to_next_question(self, event_type: str, event_text: str) -> None:
        s = self.state
        if s.current_card_index < 1:
            s.current_card_index = 1
        else:
            s.current_card_index += 1

        self.begin_question_phase(is_free=False)
        self._publish(event_type, event_text)

    def set_current_timer_policy(
        self,
        *,
        source: str = "",
        mode: str = TIMER_POLICY_NORMAL,
        question_extra_ms: int = 0,
        answer_extra_ms: int = 0,
        question_limit_ms: int = -1,
        answer_limit_ms: int = -1,
    ) -> None:
        s = self.state
        s.current_timer_policy_source = str(source or "")[:80]
        s.current_timer_policy_mode = self._normalize_timer_policy_mode(mode)
        s.current_timer_policy_question_extra_ms = max(0, int(question_extra_ms or 0))
        s.current_timer_policy_answer_extra_ms = max(0, int(answer_extra_ms or 0))
        s.current_timer_policy_question_limit_ms = int(question_limit_ms)
        s.current_timer_policy_answer_limit_ms = int(answer_limit_ms)
        if s.phase == "question":
            s.phase_limit_ms = self._question_phase_limit_ms(is_free=s.first_card_free)
        elif s.phase == "answer":
            s.phase_limit_ms = self._answer_phase_limit_ms()
        s.phase_base_limit_ms = s.phase_limit_ms
        s.phase_boost_remaining_ms = 0
        s.phase_boost_anchor_epoch_ms = 0

    def restart_current_phase_timer(self) -> None:
        s = self.state
        if s.phase not in {"question", "answer"}:
            return
        self._clear_pause_state(accumulate_active=True)
        self._clear_time_drain_auto_pause()
        s.phase_start_epoch_ms = now_epoch_ms()
        s.phase_limit_ms = (
            self._question_phase_limit_ms(is_free=s.first_card_free)
            if s.phase == "question"
            else self._answer_phase_limit_ms()
        )
        s.phase_base_limit_ms = s.phase_limit_ms
        s.phase_boost_remaining_ms = 0
        s.phase_boost_anchor_epoch_ms = 0
        s.timeout_phase_latch = ""

    def _normalize_timer_policy_mode(self, value: object) -> str:
        normalized = str(value or TIMER_POLICY_NORMAL).strip().lower()
        if normalized in {TIMER_POLICY_EXTRA_TIME, TIMER_POLICY_NO_TIMEOUT}:
            return normalized
        return TIMER_POLICY_NORMAL

    def _normalize_gameplay_mode(self, value: object) -> str:
        normalized = str(value or GAMEPLAY_MODE_TIME_BOOST).strip().lower()
        if normalized in {"boost", "time", "timeboost", GAMEPLAY_MODE_TIME_BOOST}:
            return GAMEPLAY_MODE_TIME_BOOST
        if normalized in GAMEPLAY_MODES:
            return normalized
        return GAMEPLAY_MODE_TIME_BOOST

    def _advance_boost_charge_progress(self) -> bool:
        s = self.state
        if s.boost_charges >= s.max_boost_charges:
            return False
        s.boost_charge_progress += 1
        if s.boost_charge_progress < s.cards_per_boost_charge:
            return False
        s.boost_charge_progress = 0
        s.boost_charges = min(s.max_boost_charges, s.boost_charges + 1)
        return True

    def _question_phase_limit_ms(self, *, is_free: bool) -> int:
        s = self.state
        if s.bank_expired or is_free or not s.visuals_enabled:
            return 0
        if s.current_timer_policy_mode == TIMER_POLICY_NO_TIMEOUT:
            return 0
        if self.trial_bank and s.current_timer_policy_question_limit_ms != 0:
            return max(1, s.lab_bank_ms)
        if s.current_timer_policy_question_limit_ms >= 0:
            return int(s.current_timer_policy_question_limit_ms)
        return max(1, int(s.question_limit_ms) + int(s.current_timer_policy_question_extra_ms))

    def _answer_phase_limit_ms(self) -> int:
        s = self.state
        if s.bank_expired or s.pause_answer_timer or s.first_card_free or not s.visuals_enabled:
            return 0
        if s.current_timer_policy_mode == TIMER_POLICY_NO_TIMEOUT:
            return 0
        if self.trial_bank and s.current_timer_policy_answer_limit_ms != 0:
            return max(1, s.lab_bank_ms)
        if s.current_timer_policy_answer_limit_ms >= 0:
            return int(s.current_timer_policy_answer_limit_ms)
        return max(1, int(s.review_limit_ms) + int(s.current_timer_policy_answer_extra_ms))

    def _publish(self, event_type: str, event_text: str) -> None:
        s = self.state
        s.last_event_type = event_type
        s.last_event_text = event_text
        s.event_nonce += 1

    def _multiplier_for_streak(self, streak: int) -> float:
        return 1.0 + min(4.0, streak * 0.08)

    def _phase_elapsed_ms(self) -> int:
        s = self.state
        if s.phase_start_epoch_ms <= 0:
            return 0
        if s.paused and s.phase_limit_ms > 0:
            return max(0, s.phase_limit_ms - s.paused_remaining_ms)
        if s.time_drain_auto_paused:
            return max(0, s.time_drain_auto_pause_elapsed_ms)
        return max(0, now_epoch_ms() - s.phase_start_epoch_ms)

    def _clear_pause_state(self, *, accumulate_active: bool) -> None:
        s = self.state
        if accumulate_active:
            self._accumulate_counted_pause_time()
        s.paused = False
        s.paused_remaining_ms = 0
        s.pause_started_epoch_ms = 0
        s.pause_count_started_epoch_ms = 0
        s.pause_origin = ""

    def _accumulate_counted_pause_time(self) -> None:
        s = self.state
        if s.pause_count_started_epoch_ms <= 0:
            return
        s.total_pause_ms += max(0, now_epoch_ms() - s.pause_count_started_epoch_ms)
        s.pause_count_started_epoch_ms = 0
