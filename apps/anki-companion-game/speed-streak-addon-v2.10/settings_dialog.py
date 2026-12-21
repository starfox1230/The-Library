from __future__ import annotations

from .request_controls import (build_timer_appearance, build_timer_visuals_link, build_answer_pause, build_boost_ratings, sync_request_controls, DeckTimerEditor)

from typing import Any, Optional

from aqt import mw
from aqt.qt import (
    QButtonGroup,
    QAbstractSpinBox,
    QApplication,
    QCheckBox,
    QBrush,
    QColor,
    QColorDialog,
    QComboBox,
    QDialog,
    QEvent,
    QDoubleSpinBox,
    QSpinBox,
    QFileDialog,
    QFrame,
    QIcon,
    QKeySequence,
    QLinearGradient,
    QLineF,
    QPainter,
    QPainterPath,
    QPen,
    QPointF,
    QPolygonF,
    QPixmap,
    QRectF,
    QRadialGradient,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListView,
    QListWidget,
    QListWidgetItem,
    QMessageBox,
    QMenu,
    QPalette,
    QPlainTextEdit,
    QPushButton,
    QRadioButton,
    QSlider,
    QStackedWidget,
    QScrollArea,
    QShortcut,
    QSizePolicy,
    QStyleFactory,
    Qt,
    QTimer,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from .build_info import BUILD_ID
from .audio_feedback import native_audio_enabled
from .anki_flag_colors import get_anki_flag_palette
from .display_mode import (
    DISPLAY_MODE_INLINE,
    DISPLAY_MODE_OPTIONS,
)
from .crystal_color_mode import (
    CRYSTAL_COLOR_MODE_ANSWER,
    CRYSTAL_COLOR_MODE_CORE,
    CRYSTAL_COLOR_MODE_ICE,
    CRYSTAL_COLOR_MODE_OPTIONS,
    normalize_crystal_color_mode,
)
from .countdown_audio import (
    DEFAULT_COUNTDOWN_AUDIO_ALIGNMENT_MS,
    DEFAULT_COUNTDOWN_AUDIO_ENABLED,
    DEFAULT_COUNTDOWN_AUDIO_FILE,
    DEFAULT_COUNTDOWN_WARNING_SECONDS,
    MAX_COUNTDOWN_AUDIO_ALIGNMENT_MS,
    MAX_COUNTDOWN_WARNING_SECONDS,
)
from .countdown_sync_dialog import CountdownSyncPointDialog
from .feedback_catalog import (
    DEFAULT_AUDIO_ENABLED,
    DEFAULT_AUDIO_FILE,
    DEFAULT_AUDIO_VOLUME_PERCENT,
    MAX_AUDIO_VOLUME_PERCENT,
    MIN_AUDIO_VOLUME_PERCENT,
    HAPTIC_CONTROLLER_PROFILE_OPTIONS,
    HAPTIC_EVENT_OPTIONS,
    HAPTIC_LAB_GROUPS,
    HAPTIC_PATTERN_OFF,
    HAPTIC_PATTERN_LIBRARY,
    HAPTIC_PATTERN_OPTIONS,
    default_audio_event_files,
    default_audio_event_volumes,
    default_haptic_event_patterns_for_profile,
    default_haptic_event_patterns,
    haptic_pattern_label,
    normalize_audio_event_volumes,
    normalize_audio_volume_percent,
)
from .game_state import (
    GAMEPLAY_MODE_LEGACY,
    GAMEPLAY_MODE_TIME_BOOST,
    TIMER_POLICY_EXTRA_TIME,
    TIMER_POLICY_NORMAL,
    TIMER_POLICY_NO_TIMEOUT,
)
from .render_mode import (
    RENDER_MODE_LOW_RESOURCE,
    RENDER_MODE_ULTRA_LOW_RESOURCE,
    RENDER_MODE_WEBGL,
)
from .run_history import (
    SCOREBOARD_LAYOUT_BEST_ONLY,
    SCOREBOARD_LAYOUT_COMPACT,
    SCOREBOARD_LAYOUT_LADDER,
    SCOREBOARD_LAYOUT_OFF,
    SCOREBOARD_LIST_BEST,
    SCOREBOARD_LIST_RECENT,
    SCOREBOARD_LIST_TODAY,
    SCOREBOARD_ORDER_CHRONOLOGICAL,
    SCOREBOARD_ORDER_RANKED,
    SCOREBOARD_PURITY_ALL,
    SCOREBOARD_PURITY_PURE,
    scoreboard_list_mode_for_layout,
)
from .scoreboard_colors import (
    DEFAULT_SCOREBOARD_COLORS,
    normalize_scoreboard_colors,
)
from .shortcuts import (
    PAUSE_SHORTCUT_MODE_COMBINED,
    PAUSE_SHORTCUT_MODE_SPLIT,
    SHORTCUT_OPTIONS,
    anki_review_shortcut_action,
    default_shortcut_bindings,
    normalize_pause_shortcut_mode,
    normalize_shortcut_value,
)
from .sphere_mode import (
    SPHERE_MODE_DEFAULT,
    SPHERE_MODE_OPTIONS,
)
from .settings_components import (
    ModernButton,
    ModernSectionToggle,
    ModernSurface,
    ModernToolButton,
)
from .visual_mode import (
    VISUAL_MODE_CRYSTAL_REACTOR,
    VISUAL_MODE_LIGHTWEIGHT_ROWS,
    VISUAL_MODE_NUMBER_ONLY,
    VISUAL_MODE_OPTIONS,
    VISUAL_MODE_SINGULARITY,
    VISUAL_MODE_PRISM_GATE,
    VISUAL_MODE_SPHERE,
)
from .visual_colors import (
    VISUAL_COLOR_KEYS,
    normalize_color_overrides,
    normalize_visual_color_palettes,
)


FLAG_OPTIONS = [
    (0, "0 - Off"),
    (1, "1 - Red"),
    (2, "2 - Orange"),
    (3, "3 - Green"),
    (4, "4 - Blue"),
    (5, "5 - Pink"),
    (6, "6 - Turquoise"),
    (7, "7 - Purple"),
]

_dialog: Optional["SettingsDialog"] = None

THEMES = [
    ("light", "Light", "#fafcfe", "#e4edf1"),
    ("classic", "Classic", "#071022", "#0b1530"),
    ("cardmatch", "Card Match", "#2F2F31", "#2F2F31"),
    ("graphite", "Graphite", "#1e2126", "#262b33"),
    ("midnight", "Midnight", "#08090c", "#121418"),
    ("forest", "Forest", "#0d1f1a", "#173229"),
    ("ember", "Ember", "#251317", "#341b21"),
    ("violet", "Violet", "#181427", "#251d3a"),
    ("ocean", "Ocean", "#0a1b28", "#113047"),
]

DEFAULT_CUSTOM_COLORS = {
    "core": "#566ed4",
    "crystal": "#566ed4",
    "red": "#c34f69",
    "yellow": "#c69430",
    "green": "#2b9d73",
    "blue": "#4a74dd",
}

THEME_CUSTOM_COLOR_DEFAULTS = {
    "light": {"core": "#68bcff", "crystal": "#56c3f1", "red": "#ff527e", "yellow": "#ffb627", "green": "#17d5a0", "blue": "#408dff"},
    "classic": {
        "core": "#5b6fcf",
        "crystal": "#5b6fcf",
        "red": "#c9546d",
        "yellow": "#c89a38",
        "green": "#2ea36f",
        "blue": "#4b7de2",
    },
    "cardmatch": {
        "core": "#84a6c7",
        "crystal": "#84a6c7",
        "red": "#b26a6a",
        "yellow": "#b786ad",
        "green": "#419c5f",
        "blue": "#4d8d8d",
    },
    "graphite": {
        "core": "#6982b8",
        "crystal": "#6982b8",
        "red": "#b65b70",
        "yellow": "#b48c42",
        "green": "#3d9b79",
        "blue": "#557fd6",
    },
    "midnight": {
        "core": "#566ed4",
        "crystal": "#566ed4",
        "red": "#c34f69",
        "yellow": "#c69430",
        "green": "#2b9d73",
        "blue": "#4a74dd",
    },
    "forest": {
        "core": "#4f8f9c",
        "crystal": "#4f8f9c",
        "red": "#b45a62",
        "yellow": "#b89a43",
        "green": "#2d9a66",
        "blue": "#3d73b8",
    },
    "ember": {
        "core": "#c66a4b",
        "crystal": "#c66a4b",
        "red": "#cf5664",
        "yellow": "#c98a33",
        "green": "#4e9a72",
        "blue": "#4d74c9",
    },
    "violet": {
        "core": "#7761c5",
        "crystal": "#7761c5",
        "red": "#c15a7f",
        "yellow": "#bc8f3d",
        "green": "#4b9c82",
        "blue": "#5b7ed6",
    },
    "ocean": {
        "core": "#4d8fc2",
        "crystal": "#4d8fc2",
        "red": "#bd5c6c",
        "yellow": "#c39932",
        "green": "#2f9a82",
        "blue": "#3e79cc",
    },
}

RATING_COLOR_FIELDS = [
    ("red", "Again", "Again satellites plus failure and timeout accents."),
    ("yellow", "Hard", "Hard satellites and Hard crystals in Rating Colors mode."),
    ("green", "Good", "Good satellites and Good crystals in Rating Colors mode."),
    ("blue", "Easy", "Easy satellites and Easy crystals in Rating Colors mode."),
]

VISUAL_COLOR_FIELDS = [
    ("core", "Orb / Singularity Core", "The Sphere center and Singularity event horizon, corona, grid energy, and sparks."),
    ("crystal", "Crystal: Single Color", "The complete crystal formation when Single Crystal Color is selected."),
]

COLOR_FIELDS = [*RATING_COLOR_FIELDS, *VISUAL_COLOR_FIELDS]

SPECIAL_TIMING_MODE_OPTIONS = (
    (TIMER_POLICY_NORMAL, "Off"),
    (TIMER_POLICY_EXTRA_TIME, "Extra time"),
    (TIMER_POLICY_NO_TIMEOUT, "No timeout"),
)

SHORTCUT_DEFAULTS = {str(item["key"]): str(item["default"]) for item in SHORTCUT_OPTIONS}

VIBRATION_MODE_DISPLAY_AND_VIBRATION = "display_and_vibration"
VIBRATION_MODE_VIBRATION_ONLY = "vibration_only"

SECTION_STYLE_TOKENS = {
    "actions": {
        "frame_background": "#141d2a",
        "border_color": "#2d4261",
        "title_color": "#b9ccf8",
    },
    "timers": {
        "frame_background": "#132126",
        "border_color": "#28514e",
        "title_color": "#a9e1d9",
    },
    "flags": {
        "frame_background": "#231e19",
        "border_color": "#5a4933",
        "title_color": "#f0cd93",
    },
    "feedback": {
        "frame_background": "#14212d",
        "border_color": "#2e4d63",
        "title_color": "#b8def1",
    },
    "display_style": {
        "frame_background": "#191d32",
        "border_color": "#38436b",
        "title_color": "#b9c4ff",
    },
    "performance": {
        "frame_background": "#211b21",
        "border_color": "#4c3d46",
        "title_color": "#e8c7a6",
    },
    "appearance": {
        "frame_background": "#142329",
        "border_color": "#2d5260",
        "title_color": "#b4def0",
    },
    "help": {
        "frame_background": "#17221b",
        "border_color": "#31533c",
        "title_color": "#b6dec1",
    },
    "shortcuts": {
        "frame_background": "#1e1926",
        "border_color": "#4c3d5f",
        "title_color": "#d8c2ff",
    },
}

SECTION_DESCRIPTIONS = {
    "actions": "Quick tools and reset actions for this profile.",
    "timers": "Set how long Speed Streak gives you during the question and answer phases.",
    "flags": "Choose which Anki flags Speed Streak uses for time-drain and review-later cards.",
    "feedback": "Control per-event audio clips and controller haptic feedback that fire during review events.",
    "display_style": "Choose where Speed Streak appears and which visual helpers stay visible while you review.",
    "performance": "Choose which visual renderer to use and reduce motion if the effects feel heavy on your computer.",
    "appearance": "Choose a theme and orb palette without changing how the game behaves.",
    "help": "A few reminders for how the review workflow fits together.",
    "shortcuts": "Change any Speed Streak shortcuts here. New shortcuts will appear in this section as they are added.",
}

SETTINGS_PAGES = (
    ("gameplay", "Gameplay", "Choose the streak rules, Time Boost economy, and card-marking workflows."),
    ("timers", "Timers", "Set the everyday timers and optional exceptions for particular cards."),
    ("visuals", "Visuals", "Choose the panel layout, renderer, motion, theme, and crystal colors."),
    ("feedback", "Audio/Haptics", "Control sounds and controller vibration without changing gameplay."),
    ("shortcuts", "Shortcuts", "Keep every Speed Streak keyboard control in one predictable place."),
    ("tools", "Tools", "Open statistics and managers, or reset settings and run progress."),
)

_LEGACY_SETTINGS_DIALOG_STYLESHEET = """
QDialog#speedStreakSettingsDialog {
  background: #0b1018;
  color: #edf2f8;
  font-size: 12px;
}
QFrame#speedStreakSettingsCard {
  background: #0f1722;
  border: 1px solid #263247;
  border-radius: 16px;
}
QFrame#speedStreakSettingsHero {
  background: #151f2d;
  border: 1px solid #2d3d54;
  border-radius: 12px;
}
QLabel#speedStreakSettingsTitle {
  color: #f7f9fc;
  font-size: 23px;
  font-weight: 700;
}
QLabel#speedStreakSettingsSub, QLabel[class="sectionCopy"], QLabel[class="helpText"] {
  color: #9cabc0;
}
QLabel#speedStreakSettingsNavigationTitle {
  color: #8290a5;
  font-size: 10px;
  font-weight: 800;
}
QLabel#speedStreakSettingsLiveNote, QLabel#speedStreakSettingsPageDescription {
  color: #95a3b8;
  font-size: 11px;
}
QLabel#speedStreakSettingsPageTitle {
  color: #f2f5fb;
  font-size: 18px;
  font-weight: 800;
}
QLabel#speedStreakHeroEyebrow {
  color: #83adf3;
  font-size: 11px;
  font-weight: 700;
}
QLabel[class="fieldLabel"], QLabel[class="sectionTitle"], QLabel#speedStreakPreviewTitle {
  color: #edf2f8;
  font-weight: 700;
}
QLabel[class="secondsUnit"] {
  color: #b8c3d3;
  font-weight: 600;
}
QLabel[class="fieldLabel"]:disabled, QLabel[class="helpText"]:disabled,
QLabel[class="secondsUnit"]:disabled {
  color: #68758a;
}
QLabel#errorLabel {
  color: #ff96aa;
  font-weight: 700;
}
QToolButton[class="sectionToggle"] {
  color: #e9eef6;
  background: transparent;
  border: none;
  padding: 3px 0;
  text-align: left;
  font-size: 16px;
  font-weight: 700;
}
QToolButton[class="sectionToggle"]:hover, QToolButton[class="sectionToggle"]:checked {
  color: #ffffff;
}
QToolButton[class="sectionToggle"]:disabled {
  color: #68758a;
}
QFrame[class="settingRow"], QFrame[class="toggleBlock"], QFrame[class="buttonRowGroup"] {
  background: #131d29;
  border: 1px solid #263448;
  border-radius: 10px;
}
QFrame[class="settingRow"][disabled="true"] {
  background: #111923;
  border-color: #202b3a;
}
QFrame[class="timerNotice"] {
  background: #172b46;
  border: 1px solid #4979b7;
  border-radius: 8px;
}
QLabel[class="timerNoticeTitle"] {
  color: #e5f0ff;
  font-weight: 700;
}
QLabel[class="timerNoticeBody"] {
  color: #c6d9f2;
}
QPushButton, QToolButton[class="secondaryAction"] {
  color: #f7f9fc;
  background: #344155;
  border: 1px solid #526178;
  border-radius: 8px;
  padding: 8px 12px;
  font-weight: 700;
}
QPushButton:hover, QToolButton[class="secondaryAction"]:hover {
  background: #405069;
  border-color: #6c7f9c;
}
QPushButton:pressed, QToolButton[class="secondaryAction"]:pressed {
  background: #293649;
}
QPushButton[class="primaryAction"] {
  color: #ffffff;
  background: #356dcc;
  border-color: #5d8fe2;
}
QPushButton[class="primaryAction"]:hover {
  background: #427bd9;
  border-color: #76a2ea;
}
QPushButton[class="reviewLaterAction"] {
  color: #ffffff;
  background: #334f7a;
  border-color: #587aa8;
}
QPushButton[class="dangerAction"] {
  color: #fff5f7;
  background: #7a3040;
  border-color: #a94d60;
}
QPushButton[class="dangerAction"]:hover {
  background: #8e3a4c;
  border-color: #c66075;
}
QPushButton:disabled, QToolButton[class="secondaryAction"]:disabled {
  color: #7a8799;
  background: #222c3a;
  border-color: #354255;
}
QToolButton[class="secondaryAction"] {
  text-align: left;
  min-width: 260px;
}
QToolButton[class="secondaryAction"]::menu-indicator {
  subcontrol-origin: padding;
  subcontrol-position: center right;
  right: 10px;
}
QDoubleSpinBox, QSpinBox, QComboBox, QLineEdit {
  min-height: 34px;
  padding: 4px 10px;
  color: #edf2f8;
  background: #0d151f;
  border: 1px solid #35445a;
  border-radius: 8px;
  selection-background-color: #356dcc;
  selection-color: #ffffff;
  font-weight: 600;
}
QDoubleSpinBox:hover, QSpinBox:hover, QComboBox:hover, QLineEdit:hover {
  border-color: #506681;
}
QDoubleSpinBox:focus, QSpinBox:focus, QComboBox:focus, QLineEdit:focus {
  border-color: #6e9de8;
}
QDoubleSpinBox:disabled, QSpinBox:disabled, QComboBox:disabled, QLineEdit:disabled {
  color: #6f7c8e;
  background: #111923;
  border-color: #263243;
}
QComboBox::drop-down {
  width: 24px;
  border: none;
  background: #182333;
}
QComboBox QAbstractItemView, QListWidget {
  color: #edf2f8;
  background: #101924;
  border: 1px solid #35445a;
  selection-background-color: #356dcc;
  selection-color: #ffffff;
  outline: none;
}
QCheckBox, QRadioButton {
  color: #edf2f8;
  spacing: 8px;
  font-weight: 600;
}
QCheckBox:disabled, QRadioButton:disabled {
  color: #6f7c8e;
}
QCheckBox::indicator, QRadioButton::indicator {
  width: 15px;
  height: 15px;
  background: #0d151f;
  border: 1px solid #526178;
}
QCheckBox::indicator { border-radius: 4px; }
QRadioButton::indicator { border-radius: 8px; }
QCheckBox::indicator:checked, QRadioButton::indicator:checked {
  background: #4d82dc;
  border-color: #82aaf0;
}
QScrollArea, QScrollArea > QWidget > QWidget {
  background: #0f1722;
  border: none;
}
QScrollBar:vertical {
  background: #101823;
  width: 9px;
  margin: 3px 0;
}
QScrollBar::handle:vertical {
  background: #40506a;
  min-height: 28px;
  border-radius: 4px;
}
QScrollBar::handle:vertical:hover { background: #526582; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical,
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {
  background: none;
  border: none;
  height: 0;
}
QFrame#speedStreakAppearancePreview {
  background: #101924;
  border: 1px solid #263448;
  border-radius: 10px;
}
QLabel#speedStreakPreviewBody { color: #9cabc0; }
QFrame[swatch="true"] { border: 1px solid #314057; border-radius: 7px; }
QMenu {
  color: #edf2f8;
  background: #111a25;
  border: 1px solid #35445a;
  padding: 5px;
}
QMenu::item { padding: 7px 12px; border-radius: 5px; }
QMenu::item:selected { background: #356dcc; color: #ffffff; }
"""

# The rebuilt dialog deliberately keeps stylesheet work restricted to native
# leaf controls. Cards, rows, disclosures, and actions are painted by the
# deterministic components in settings_components.py, so styling cannot leak
# through a nested widget hierarchy differently on Windows and macOS.
SETTINGS_DIALOG_STYLESHEET = """
QDialog#speedStreakSettingsDialog {
  background: #0b1018;
  color: #edf2f8;
  font-size: 12px;
}
QLabel#speedStreakSettingsTitle {
  color: #f7f9fc;
  font-size: 23px;
  font-weight: 700;
}
QLabel#speedStreakSettingsSub, QLabel[class="sectionCopy"], QLabel[class="helpText"] {
  color: #9cabc0;
}
QLabel#speedStreakHeroEyebrow {
  color: #83adf3;
  font-size: 11px;
  font-weight: 700;
}
QLabel[class="fieldLabel"], QLabel[class="sectionTitle"], QLabel#speedStreakPreviewTitle {
  color: #edf2f8;
  font-weight: 700;
}
QLabel[class="secondsUnit"] { color: #b8c3d3; font-weight: 600; }
QLabel[class="fieldLabel"]:disabled, QLabel[class="helpText"]:disabled,
QLabel[class="secondsUnit"]:disabled { color: #68758a; }
QLabel#errorLabel { color: #ff96aa; font-weight: 700; }
QLabel[class="timerNoticeTitle"] { color: #e5f0ff; font-weight: 700; }
QLabel[class="timerNoticeBody"] { color: #c6d9f2; }
QDoubleSpinBox, QSpinBox, QComboBox, QLineEdit {
  min-height: 34px;
  padding: 4px 10px;
  color: #edf2f8;
  background: #0d151f;
  border: 1px solid #35445a;
  border-radius: 8px;
  selection-background-color: #356dcc;
  selection-color: #ffffff;
  font-weight: 600;
}
QDoubleSpinBox:hover, QSpinBox:hover, QComboBox:hover, QLineEdit:hover { border-color: #506681; }
QDoubleSpinBox:focus, QSpinBox:focus, QComboBox:focus, QLineEdit:focus { border-color: #6e9de8; }
QDoubleSpinBox:disabled, QSpinBox:disabled, QComboBox:disabled, QLineEdit:disabled {
  color: #6f7c8e;
  background: #111923;
  border-color: #263243;
}
QComboBox::drop-down { width: 24px; border: none; background: #182333; }
QComboBox QAbstractItemView, QListWidget {
  color: #edf2f8;
  background: #101924;
  border: 1px solid #35445a;
  selection-background-color: #356dcc;
  selection-color: #ffffff;
  outline: none;
}
QCheckBox, QRadioButton { color: #edf2f8; spacing: 8px; font-weight: 600; }
QCheckBox:disabled, QRadioButton:disabled { color: #6f7c8e; }
QCheckBox::indicator, QRadioButton::indicator {
  width: 15px;
  height: 15px;
  background: #0d151f;
  border: 1px solid #526178;
}
QCheckBox::indicator { border-radius: 4px; }
QRadioButton::indicator { border-radius: 8px; }
QCheckBox::indicator:checked, QRadioButton::indicator:checked {
  background: #4d82dc;
  border-color: #82aaf0;
}
QScrollArea, QScrollArea > QWidget > QWidget { background: #0f1722; border: none; }
QScrollBar:vertical { background: #101823; width: 9px; margin: 3px 0; }
QScrollBar::handle:vertical { background: #40506a; min-height: 28px; border-radius: 4px; }
QScrollBar::handle:vertical:hover { background: #526582; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical,
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {
  background: none;
  border: none;
  height: 0;
}
QMenu { color: #edf2f8; background: #111a25; border: 1px solid #35445a; padding: 5px; }
QMenu::item { padding: 7px 12px; border-radius: 5px; }
QMenu::item:selected { background: #356dcc; color: #ffffff; }
"""

POPUP_DIALOG_STYLESHEET = """
QDialog {
  color: #edf2f8;
  background: #0f1722;
  font-size: 12px;
}
QLabel { color: #edf2f8; }
QLabel[class="helpText"] { color: #9cabc0; }
QFrame { background: #131d29; border: 1px solid #263448; border-radius: 10px; }
QPushButton {
  color: #f7f9fc;
  background: #344155;
  border: 1px solid #526178;
  border-radius: 8px;
  padding: 8px 12px;
  font-weight: 700;
}
QPushButton:hover { background: #405069; border-color: #6c7f9c; }
QPushButton[class="primaryAction"] { background: #356dcc; border-color: #5d8fe2; }
QPushButton[class="dangerAction"] { background: #7a3040; border-color: #a94d60; }
QLineEdit, QComboBox, QDoubleSpinBox, QSpinBox {
  color: #edf2f8;
  background: #0d151f;
  border: 1px solid #35445a;
  border-radius: 8px;
  padding: 5px 9px;
  min-height: 32px;
}
QLineEdit:focus, QComboBox:focus { border-color: #6e9de8; }
QListWidget {
  color: #edf2f8;
  background: #101924;
  border: 1px solid #35445a;
  selection-background-color: #356dcc;
  selection-color: #ffffff;
  outline: none;
}
QCheckBox { color: #edf2f8; spacing: 8px; }
"""


def _apply_consistent_dialog_style(widget: QWidget) -> None:
    try:
        fusion = QStyleFactory.create("Fusion")
        if fusion is not None:
            widget.setStyle(fusion)
    except Exception:
        pass


def normalize_custom_colors(colors: Optional[dict[str, str]]) -> dict[str, str]:
    normalized: dict[str, str] = {}
    if not colors:
        return normalized
    for key, _, _ in COLOR_FIELDS:
        value = str(colors.get(key, "") or "").strip().lower()
        if not value:
            continue
        if not value.startswith("#"):
            value = f"#{value}"
        if len(value) == 4 and all(ch in "0123456789abcdef#" for ch in value):
            value = "#" + "".join(ch * 2 for ch in value[1:])
        if len(value) == 7 and all(ch in "0123456789abcdef#" for ch in value):
            normalized[key] = value
    return normalized


def theme_default_colors(theme_key: str) -> dict[str, str]:
    normalized = str(theme_key or "midnight").strip().lower() or "midnight"
    return dict(THEME_CUSTOM_COLOR_DEFAULTS.get(normalized, DEFAULT_CUSTOM_COLORS))


def adjust_hex_toward_endpoint(hex_color: str, level: float) -> str:
    """Match the timer renderer's RGB mixing for its brightness setting."""

    color = QColor(str(hex_color or ""))
    if not color.isValid():
        return str(hex_color or "#ff6f96")
    amount = max(-1.0, min(1.0, float(level or 0.0)))
    target = 255 if amount > 0 else 0
    mix = abs(amount)
    red, green, blue, _alpha = color.getRgb()
    return QColor(
        round(red + ((target - red) * mix)),
        round(green + ((target - green) * mix)),
        round(blue + ((target - blue) * mix)),
    ).name()


class OrbPreviewButton(QPushButton):
    def __init__(self, kind: str, parent: Optional[QWidget] = None) -> None:
        super().__init__("", parent)
        self.kind = str(kind or "core")
        self.color_hex = "#7fb0ff"
        self.setFlat(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFixedSize(58, 58)

    def set_preview(self, color_hex: str) -> None:
        self.color_hex = str(color_hex or "#7fb0ff")
        self.update()

    def _adjust(self, color_hex: str, level: float) -> QColor:
        color = QColor(color_hex)
        if not color.isValid():
            return QColor("#7fb0ff")
        return color.lighter(int(100 + (level * 100))) if level >= 0 else color.darker(int(100 + (abs(level) * 100)))

    def paintEvent(self, _event: Any) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setPen(Qt.PenStyle.NoPen)

        if self.kind in {"record_label", "record_value", "record_new"}:
            painter.setPen(QColor(self.color_hex))
            font = painter.font()
            font.setBold(True)
            font.setPointSize(11 if self.kind == "record_label" else 14)
            painter.setFont(font)
            painter.drawText(
                self.rect(),
                Qt.AlignmentFlag.AlignCenter,
                "Aa" if self.kind == "record_label" else ("★" if self.kind == "record_new" else "123"),
            )
            return

        side = min(self.width(), self.height()) - 8
        left = (self.width() - side) / 2
        top = (self.height() - side) / 2
        bounds = QRectF(left, top, side, side)
        if self.kind == "core":
            self._paint_core(painter, bounds)
        elif self.kind == "crystal":
            self._paint_crystal(painter, bounds)
        elif self.kind == "brick":
            self._paint_brick(painter, bounds)
        elif self.kind == "prism_gate":
            painter.save()
            painter.translate(bounds.center())
            painter.setPen(QPen(QColor(self.color_hex), 1.8))
            painter.drawEllipse(QRectF(-side * .18, -side * .18, side * .36, side * .36))
            for angle in range(0, 360, 45):
                painter.save()
                painter.rotate(angle)
                painter.drawLine(0, int(-side * .27), int(side * .13), int(-side * .43))
                painter.restore()
            painter.restore()
        elif self.kind == "singularity":
            self._paint_singularity(painter, bounds)
        else:
            self._paint_satellite(painter, bounds)

    def _paint_core(self, painter: QPainter, bounds: QRectF) -> None:
        base = QColor(self.color_hex)
        highlight = self._adjust(self.color_hex, 0.82)
        mid = self._adjust(self.color_hex, 0.24)
        deep = self._adjust(self.color_hex, -0.72)

        halo = QRadialGradient(bounds.center(), bounds.width() * 0.78)
        halo.setColorAt(0.0, QColor(base.red(), base.green(), base.blue(), 56))
        halo.setColorAt(0.46, QColor(base.red(), base.green(), base.blue(), 13))
        halo.setColorAt(1.0, QColor(base.red(), base.green(), base.blue(), 0))
        painter.setBrush(QBrush(halo))
        painter.drawEllipse(bounds.adjusted(-8, -8, 8, 8))

        orb = bounds.adjusted(7, 7, -7, -7)
        shell = QRadialGradient(QPointF(orb.left() + (orb.width() * 0.35), orb.top() + (orb.height() * 0.30)), orb.width() * 0.70)
        shell.setColorAt(0.0, highlight)
        shell.setColorAt(0.20, base)
        shell.setColorAt(0.52, mid)
        shell.setColorAt(0.82, deep)
        painter.setBrush(QBrush(shell))
        painter.drawEllipse(orb)

        inset = QRadialGradient(orb.center(), orb.width() * 0.55)
        inset.setColorAt(0.0, QColor(255, 255, 255, 46))
        inset.setColorAt(1.0, QColor(255, 255, 255, 0))
        painter.setBrush(QBrush(inset))
        painter.drawEllipse(orb.adjusted(2, 2, -2, -2))

    def _paint_satellite(self, painter: QPainter, bounds: QRectF) -> None:
        base = QColor(self.color_hex)
        soft = self._adjust(self.color_hex, 0.72)
        orb_size = bounds.width() * 0.32
        orb = QRectF(
            bounds.left() + (bounds.width() * 0.34),
            bounds.top() + (bounds.height() * 0.34),
            orb_size,
            orb_size,
        )

        glow = QRadialGradient(orb.center(), orb.width() * 1.3)
        glow.setColorAt(0.0, QColor(255, 255, 255, 28))
        glow.setColorAt(1.0, QColor(255, 255, 255, 0))
        painter.setBrush(QBrush(glow))
        painter.drawEllipse(orb.adjusted(-6, -6, 6, 6))

        shell = QRadialGradient(QPointF(orb.left() + (orb.width() * 0.35), orb.top() + (orb.height() * 0.30)), orb.width() * 0.78)
        shell.setColorAt(0.0, soft)
        shell.setColorAt(1.0, base)
        painter.setBrush(QBrush(shell))
        painter.drawEllipse(orb)

    def _paint_crystal(self, painter: QPainter, bounds: QRectF) -> None:
        base = QColor(self.color_hex)
        highlight = self._adjust(self.color_hex, 0.82)
        light = self._adjust(self.color_hex, 0.38)
        mid = self._adjust(self.color_hex, 0.05)
        deep = self._adjust(self.color_hex, -0.58)

        halo = QRadialGradient(bounds.center(), bounds.width() * 0.72)
        halo.setColorAt(0.0, QColor(base.red(), base.green(), base.blue(), 72))
        halo.setColorAt(0.55, QColor(base.red(), base.green(), base.blue(), 20))
        halo.setColorAt(1.0, QColor(base.red(), base.green(), base.blue(), 0))
        painter.setBrush(QBrush(halo))
        painter.drawEllipse(bounds.adjusted(-5, -5, 5, 5))

        cx = bounds.center().x()
        cy = bounds.center().y()
        top = QPointF(cx, bounds.top() + 2)
        upper_left = QPointF(bounds.left() + 7, bounds.top() + (bounds.height() * 0.37))
        lower_left = QPointF(bounds.left() + 12, bounds.bottom() - 7)
        bottom = QPointF(cx, bounds.bottom() - 2)
        lower_right = QPointF(bounds.right() - 12, bounds.bottom() - 7)
        upper_right = QPointF(bounds.right() - 7, bounds.top() + (bounds.height() * 0.37))
        center = QPointF(cx, cy + 2)
        outer = QPolygonF((top, upper_right, lower_right, bottom, lower_left, upper_left))

        painter.setPen(QPen(QColor(255, 255, 255, 54), 0.8))
        painter.setBrush(QBrush(deep))
        painter.drawPolygon(outer)
        painter.setPen(Qt.PenStyle.NoPen)

        facets = (
            (QPolygonF((top, upper_left, center)), highlight),
            (QPolygonF((top, center, upper_right)), light),
            (QPolygonF((upper_right, center, bottom, lower_right)), mid),
            (QPolygonF((upper_left, lower_left, bottom, center)), deep),
            (QPolygonF((top, center, bottom)), QColor(255, 255, 255, 42)),
        )
        for polygon, color in facets:
            painter.setBrush(QBrush(color))
            painter.drawPolygon(polygon)

        painter.setPen(QPen(QColor(255, 255, 255, 76), 0.7))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawPolygon(outer)

    def _paint_brick(self, painter: QPainter, bounds: QRectF) -> None:
        base = QColor(self.color_hex)
        light = self._adjust(self.color_hex, 0.48)
        deep = self._adjust(self.color_hex, -0.45)
        brick = bounds.adjusted(5, 14, -5, -14)
        gradient = QLinearGradient(brick.topLeft(), brick.bottomRight())
        gradient.setColorAt(0.0, light)
        gradient.setColorAt(0.42, base)
        gradient.setColorAt(1.0, deep)
        painter.setPen(QPen(QColor(255, 255, 255, 64), 0.8))
        painter.setBrush(QBrush(gradient))
        painter.drawRoundedRect(brick, 4, 4)
        painter.setPen(QPen(QColor(255, 255, 255, 48), 0.7))
        painter.drawLine(
            QLineF(
                QPointF(brick.left() + 4, brick.top() + 5),
                QPointF(brick.right() - 4, brick.top() + 5),
            )
        )

    def _paint_singularity(self, painter: QPainter, bounds: QRectF) -> None:
        base = QColor(self.color_hex)
        halo = QRadialGradient(bounds.center(), bounds.width() * 0.48)
        halo.setColorAt(0.0, QColor(base.red(), base.green(), base.blue(), 0))
        halo.setColorAt(0.48, QColor(base.red(), base.green(), base.blue(), 20))
        halo.setColorAt(0.70, QColor(base.red(), base.green(), base.blue(), 210))
        halo.setColorAt(0.84, QColor(base.red(), base.green(), base.blue(), 36))
        halo.setColorAt(1.0, QColor(base.red(), base.green(), base.blue(), 0))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(halo))
        painter.drawEllipse(bounds.adjusted(1, 1, -1, -1))
        core = bounds.adjusted(14, 14, -14, -14)
        painter.setBrush(QColor("#020307"))
        painter.drawEllipse(core)
        painter.setPen(QPen(self._adjust(self.color_hex, 0.55), 1.1))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawEllipse(bounds.adjusted(5, 18, -5, -18))


class _WheelGuardMixin:
    def wheelEvent(self, event: Any) -> None:
        event.ignore()


class ScrollSafeComboBox(_WheelGuardMixin, QComboBox):
    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        popup = QListView(self)
        popup.setObjectName("speedStreakComboPopup")
        popup.setUniformItemSizes(True)
        popup.setStyleSheet(
            """
            QListView#speedStreakComboPopup {
              background: rgba(17, 22, 31, 0.99);
              color: #edf1fb;
              border: 1px solid rgba(116, 128, 153, 0.22);
              outline: none;
            }
            QListView#speedStreakComboPopup::item {
              min-height: 26px;
              padding: 4px 8px;
            }
            QListView#speedStreakComboPopup::item:selected {
              background: rgba(74, 118, 207, 0.92);
              color: #f7f9ff;
            }
            """
        )
        palette = popup.palette()
        palette.setColor(QPalette.ColorRole.Base, QColor("#11161f"))
        palette.setColor(QPalette.ColorRole.Text, QColor("#edf1fb"))
        palette.setColor(QPalette.ColorRole.Highlight, QColor("#4a76cf"))
        palette.setColor(QPalette.ColorRole.HighlightedText, QColor("#f7f9ff"))
        popup.setPalette(palette)
        self.setView(popup)


class ScrollSafeDoubleSpinBox(_WheelGuardMixin, QDoubleSpinBox):
    pass


class ScrollSafeSpinBox(_WheelGuardMixin, QSpinBox):
    pass


class ScrollSafeSlider(_WheelGuardMixin, QSlider):
    pass


class ColorCustomizerDialog(QDialog):
    def __init__(self, owner: "SettingsDialog", focus_visual: str = "") -> None:
        super().__init__(owner)
        self.owner = owner
        self.focus_visual = str(focus_visual or "").strip().lower()
        self.draft_colors = dict(owner.custom_colors)
        self.draft_crystal_color_mode = normalize_crystal_color_mode(
            owner.crystal_color_mode_combo.currentData()
            if owner.crystal_color_mode_combo is not None
            else getattr(owner.controller, "crystal_color_mode", CRYSTAL_COLOR_MODE_ICE)
        )
        self.draft_use_custom_timer_colors = bool(owner.use_custom_timer_colors)
        self.draft_timer_color_level = float(owner.timer_color_level)
        self.rows: dict[str, tuple[OrbPreviewButton, QLineEdit]] = {}
        self._picker_dialog: Optional[QColorDialog] = None
        self._picker_key = ""
        self._picker_original_color = ""
        self.setModal(True)
        self.setWindowFlags(Qt.WindowType.Dialog)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, False)
        self.setObjectName("speedStreakColorPicker")
        _apply_consistent_dialog_style(self)
        _legacy_color_stylesheet = """
            QDialog#speedStreakColorPicker {
              background: rgba(4, 8, 20, 168);
            }
            QFrame#speedStreakColorCard {
              background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 rgba(7, 16, 34, 248),
                stop:1 rgba(8, 18, 39, 240));
              border: 1px solid rgba(140, 180, 255, 0.18);
              border-radius: 24px;
            }
            QLabel {
              color: #eef3ff;
            }
            QLabel[class="helpText"] {
              color: #96a7cf;
              font-size: 12px;
            }
            QLabel[class="previewLabel"] {
              color: #c7d3ee;
              font-size: 11px;
              font-weight: 700;
            }
            QFrame[class="colorRow"] {
              border-radius: 16px;
              border: 1px solid rgba(255,255,255,0.08);
              background: rgba(255,255,255,0.04);
            }
            QPushButton[class="colorSwatch"] {
              min-width: 58px;
              max-width: 58px;
              min-height: 58px;
              max-height: 58px;
              border-radius: 29px;
              border: 1px solid rgba(255,255,255,0.14);
              background: transparent;
            }
            QLineEdit {
              min-height: 34px;
              padding: 4px 10px;
              border-radius: 12px;
              border: 1px solid rgba(116, 128, 153, 0.22);
              background: rgba(10, 14, 22, 0.94);
              color: #edf1fb;
              font-size: 12px;
              font-weight: 700;
            }
            QPushButton[class="primaryAction"], QPushButton[class="secondaryAction"] {
              color: #edf1fb;
              border-radius: 14px;
              padding: 9px 12px;
              font-size: 12px;
              font-weight: 800;
              border: 1px solid rgba(125, 137, 161, 0.2);
            }
            QPushButton[class="primaryAction"] {
              background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 rgba(87, 146, 255, 0.95),
                stop:1 rgba(57, 112, 214, 0.95));
              border-color: rgba(123, 171, 255, 0.55);
            }
            QPushButton[class="secondaryAction"] {
              background: rgba(31, 38, 51, 0.96);
            }
            QFrame#timerPreviewTrack {
              border-radius: 12px;
              border: 1px solid rgba(255,255,255,0.1);
              background: rgba(9, 13, 21, 0.95);
            }
            QFrame[previewSegment="true"] {
              border-radius: 999px;
              border: 1px solid rgba(255,255,255,0.06);
            }
            """
        self.setStyleSheet(
            POPUP_DIALOG_STYLESHEET
            + """
            QDialog#speedStreakColorPicker QLabel,
            QDialog#speedStreakColorPicker QCheckBox,
            QDialog#speedStreakColorPicker QScrollArea,
            QDialog#speedStreakColorPicker QWidget#speedStreakColorCard {
              background: transparent;
              border: none;
              border-radius: 0;
            }
            """
        )

        outer = QVBoxLayout(self)
        outer.setContentsMargins(18, 18, 18, 18)
        card = QWidget(self)
        card.setObjectName("speedStreakColorCard")
        layout = QVBoxLayout(card)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(12)

        title = QLabel("Visual Colors", card)
        title.setStyleSheet("font-size: 24px; font-weight: 900;")
        copy = QLabel("Rating colors are shared by satellites and Rating Colors crystals. Sphere and Crystal-specific colors are separate, so each swatch has one clear job.", card)
        copy.setWordWrap(True)
        copy.setProperty("class", "helpText")
        layout.addWidget(title)
        layout.addWidget(copy)

        self._add_color_section_header(
            layout,
            card,
            "Shared Rating Colors",
            "These four colors follow the answer rating. Sphere satellites always use them; crystals use them only in Rating Colors mode.",
        )
        self._add_color_rows(layout, card, RATING_COLOR_FIELDS)

        self._add_color_section_header(
            layout,
            card,
            "Visual-Specific Colors",
            "The Sphere's center and a single-color Crystal formation no longer share one ambiguous swatch.",
        )
        self._add_color_rows(layout, card, [VISUAL_COLOR_FIELDS[0]])
        self._add_crystal_mode_row(layout, card)
        self._add_color_rows(layout, card, [VISUAL_COLOR_FIELDS[1]])
        self.crystal_single_color_row = self.rows["crystal"][0].parentWidget()

        self._add_color_section_header(
            layout,
            card,
            "Timer Colors (Optional)",
            "Timers can borrow the shared Good, Hard, and Again colors as their warning ramp.",
        )

        self.timer_colors_check = QCheckBox("Use these theme/custom warning colors for both timers", card)
        self.timer_colors_check.setChecked(self.draft_use_custom_timer_colors)
        self.timer_colors_check.toggled.connect(self._sync_timer_preview)
        layout.addWidget(self.timer_colors_check)

        preview_title = QLabel("Timer Fade Preview", card)
        preview_title.setProperty("class", "previewLabel")
        layout.addWidget(preview_title)

        self.timer_preview_track = QWidget(card)
        self.timer_preview_track.setObjectName("timerPreviewTrack")
        preview_layout = QVBoxLayout(self.timer_preview_track)
        preview_layout.setContentsMargins(10, 10, 10, 10)
        preview_layout.setSpacing(8)

        self.timer_preview_bar = QVBoxLayout()
        self.timer_preview_bar.setSpacing(7)
        self.preview_segments: list[tuple[QFrame, QFrame]] = []
        for width in (1.0, 0.75, 0.5, 0.25, 0.08):
            row = QHBoxLayout()
            row.setSpacing(10)
            segment = QFrame(self.timer_preview_track)
            segment.setProperty("previewSegment", "true")
            segment.setFixedHeight(10)
            segment.setMinimumWidth(180)
            fill = QFrame(segment)
            fill.setProperty("previewSegment", "true")
            fill.setFixedHeight(10)
            fill.setFixedWidth(max(12, int(180 * width)))
            fill.move(0, 0)
            self.preview_segments.append((segment, fill))
            label = QLabel(f"{int(width * 100)}%", self.timer_preview_track)
            label.setProperty("class", "helpText")
            label.setFixedWidth(34)
            row.addWidget(label)
            row.addWidget(segment, 1)
            self.timer_preview_bar.addLayout(row)
        preview_layout.addLayout(self.timer_preview_bar)

        slider_row = QHBoxLayout()
        slider_label = QLabel("Timer Brightness", self.timer_preview_track)
        slider_label.setProperty("class", "previewLabel")
        self.timer_level_value = QLabel("", self.timer_preview_track)
        self.timer_level_value.setProperty("class", "helpText")
        slider_row.addWidget(slider_label)
        slider_row.addStretch(1)
        slider_row.addWidget(self.timer_level_value)
        preview_layout.addLayout(slider_row)

        self.timer_level_slider = ScrollSafeSlider(Qt.Orientation.Horizontal, self.timer_preview_track)
        self.timer_level_slider.setRange(-100, 100)
        self.timer_level_slider.setValue(int(round(self.draft_timer_color_level * 100)))
        self.timer_level_slider.valueChanged.connect(self._on_timer_level_changed)
        preview_layout.addWidget(self.timer_level_slider)
        layout.addWidget(self.timer_preview_track)

        actions = QHBoxLayout()
        actions.addStretch(1)
        reset_button = QPushButton("Reset Colors", card)
        reset_button.setProperty("class", "secondaryAction")
        reset_button.setCursor(Qt.CursorShape.PointingHandCursor)
        reset_button.setStyleSheet("border-radius: 2px;")
        reset_button.clicked.connect(self.reset_colors)
        save_button = QPushButton("Save Colors", card)
        save_button.setProperty("class", "primaryAction")
        save_button.setCursor(Qt.CursorShape.PointingHandCursor)
        save_button.setStyleSheet("border-radius: 2px;")
        save_button.clicked.connect(self.save_and_close)
        actions.addWidget(reset_button)
        actions.addWidget(save_button)
        layout.addLayout(actions)
        scroll = QScrollArea(self)
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setWidget(card)
        self.scroll = scroll
        outer.addWidget(scroll)

        self._sync_rows()
        self._sync_timer_preview()
        self.resize(760, 780)
        QTimer.singleShot(0, self._focus_requested_visual)

    def _focus_requested_visual(self) -> None:
        if self.focus_visual == "crystal":
            self.scroll.ensureWidgetVisible(self.crystal_mode_combo, 28, 80)
            self.crystal_mode_combo.setFocus(Qt.FocusReason.OtherFocusReason)
        elif self.focus_visual == "sphere":
            self.scroll.verticalScrollBar().setValue(0)

    def _add_color_section_header(
        self,
        layout: QVBoxLayout,
        parent: QWidget,
        title: str,
        description: str,
    ) -> None:
        title_label = QLabel(title, parent)
        title_label.setStyleSheet("font-size: 15px; font-weight: 900; margin-top: 6px;")
        description_label = QLabel(description, parent)
        description_label.setWordWrap(True)
        description_label.setProperty("class", "helpText")
        layout.addWidget(title_label)
        layout.addWidget(description_label)

    def _add_color_rows(
        self,
        layout: QVBoxLayout,
        parent: QWidget,
        fields: list[tuple[str, str, str]],
    ) -> None:
        for key, label, help_text in fields:
            row = ModernSurface("row", parent)
            row.setProperty("class", "colorRow")
            row_layout = QHBoxLayout(row)
            row_layout.setContentsMargins(12, 10, 12, 10)
            row_layout.setSpacing(10)
            copy_layout = QVBoxLayout()
            copy_layout.setSpacing(2)
            title_label = QLabel(label, row)
            title_label.setStyleSheet("font-size: 12px; font-weight: 800;")
            help_label = QLabel(help_text, row)
            help_label.setWordWrap(True)
            help_label.setProperty("class", "helpText")
            copy_layout.addWidget(title_label)
            copy_layout.addWidget(help_label)
            row_layout.addLayout(copy_layout, 1)

            swatch = OrbPreviewButton(key, row)
            swatch.setProperty("class", "colorSwatch")
            swatch.clicked.connect(lambda _=False, color_key=key: self.pick_color(color_key))
            row_layout.addWidget(swatch)

            field = QLineEdit(row)
            field.setMaxLength(7)
            field.setPlaceholderText(theme_default_colors(self.owner.current_theme_key)[key])
            field.editingFinished.connect(lambda color_key=key: self.commit_hex(color_key))
            row_layout.addWidget(field)

            self.rows[key] = (swatch, field)
            layout.addWidget(row)

    def _add_crystal_mode_row(self, layout: QVBoxLayout, parent: QWidget) -> None:
        row = QWidget(parent)
        row_layout = QVBoxLayout(row)
        row_layout.setContentsMargins(0, 4, 0, 4)
        row_layout.setSpacing(7)
        title = QLabel("Crystal Color Source", row)
        title.setStyleSheet("font-size: 12px; font-weight: 800;")
        help_text = QLabel(
            "Ice uses its built-in sheen. Rating Colors follows the shared answer colors above. Single Crystal Color uses the dedicated crystal swatch below.",
            row,
        )
        help_text.setWordWrap(True)
        help_text.setProperty("class", "helpText")
        self.crystal_mode_combo = ScrollSafeComboBox(row)
        for value, label in CRYSTAL_COLOR_MODE_OPTIONS:
            self.crystal_mode_combo.addItem(label, value)
        self.crystal_mode_combo.setCurrentIndex(
            max(0, self.crystal_mode_combo.findData(self.draft_crystal_color_mode))
        )
        self.crystal_mode_combo.setStyleSheet("border-radius: 2px;")
        self.crystal_mode_combo.currentIndexChanged.connect(self._on_crystal_mode_changed)
        row_layout.addWidget(title)
        row_layout.addWidget(help_text)
        row_layout.addWidget(self.crystal_mode_combo)
        layout.addWidget(row)

    def _on_crystal_mode_changed(self, *_args: Any) -> None:
        self.draft_crystal_color_mode = normalize_crystal_color_mode(
            self.crystal_mode_combo.currentData()
        )
        if hasattr(self, "crystal_single_color_row"):
            # Keep the crystal actionable in every mode. Clicking or editing
            # it promotes the source to Single Crystal Color.
            self.crystal_single_color_row.setEnabled(True)

    def resolved_color(self, key: str) -> str:
        return normalize_custom_colors(self.draft_colors).get(key, theme_default_colors(self.owner.current_theme_key)[key])

    def _sync_rows(self) -> None:
        normalized = normalize_custom_colors(self.draft_colors)
        defaults = theme_default_colors(self.owner.current_theme_key)
        for key, _, _ in COLOR_FIELDS:
            swatch, field = self.rows[key]
            color = normalized.get(key, defaults[key])
            swatch.set_preview(color)
            field.setPlaceholderText(defaults[key])
            if field.text() != color:
                field.setText(color)
        self._on_crystal_mode_changed()
        self._sync_timer_preview()

    def _adjust_hex(self, hex_color: str, level: float) -> str:
        color = QColor(hex_color)
        if not color.isValid():
            return hex_color
        if level >= 0:
            return str(color.lighter(int(100 + (level * 100))).name())
        return str(color.darker(int(100 + (abs(level) * 100))).name())

    def _timer_preview_colors(self) -> list[str]:
        palette = {
            **theme_default_colors(self.owner.current_theme_key),
            **normalize_custom_colors(self.draft_colors),
        }
        level = self.draft_timer_color_level
        green = self._adjust_hex(palette["green"], level)
        yellow = self._adjust_hex(palette["yellow"], level)
        red = self._adjust_hex(palette["red"], level)
        return [green, green, yellow, red, red]

    def _sync_timer_preview(self) -> None:
        enabled = bool(self.timer_colors_check.isChecked())
        self.timer_preview_track.setVisible(enabled)
        if not enabled:
            return
        for (track, fill), color in zip(self.preview_segments, self._timer_preview_colors()):
            track.setStyleSheet("background: rgba(255,255,255,0.08); border-radius: 0; border: none;")
            fill.setProperty("speedStreakColorSample", True)
            fill.setStyleSheet(f"background: {color}; border-radius: 0; border: none;")
        value = self.timer_level_slider.value() / 100.0
        self.timer_level_value.setText(f"{value:+.2f}")

    def _on_timer_level_changed(self, value: int) -> None:
        self.draft_timer_color_level = max(-1.0, min(1.0, value / 100.0))
        self._sync_timer_preview()

    def pick_color(self, key: str) -> None:
        if key == "crystal":
            index = self.crystal_mode_combo.findData(CRYSTAL_COLOR_MODE_CORE)
            if index >= 0:
                self.crystal_mode_combo.setCurrentIndex(index)
        current = QColor(self.resolved_color(key))
        self._picker_key = key
        self._picker_original_color = self.draft_colors.get(key, "")
        dialog = QColorDialog(current, self)
        dialog.setOption(QColorDialog.ColorDialogOption.DontUseNativeDialog, True)
        dialog.setWindowTitle(f"Choose {key.title()} Color")
        dialog.currentColorChanged.connect(self._preview_picker_color)
        dialog.colorSelected.connect(self._accept_picker_color)
        dialog.rejected.connect(self._cancel_picker_color)
        self._picker_dialog = dialog
        dialog.open()

    def _preview_picker_color(self, color: QColor) -> None:
        if not color.isValid() or not self._picker_key:
            return
        self.draft_colors[self._picker_key] = str(color.name())
        self._sync_rows()

    def _accept_picker_color(self, color: QColor) -> None:
        if not self._picker_key or not color.isValid():
            self._clear_picker_state()
            return
        self.draft_colors[self._picker_key] = str(color.name())
        self._sync_rows()
        self._clear_picker_state()

    def _cancel_picker_color(self) -> None:
        if not self._picker_key:
            self._clear_picker_state()
            return
        if self._picker_original_color:
            self.draft_colors[self._picker_key] = self._picker_original_color
        else:
            self.draft_colors.pop(self._picker_key, None)
        self._sync_rows()
        self._clear_picker_state()

    def _clear_picker_state(self) -> None:
        self._picker_dialog = None
        self._picker_key = ""
        self._picker_original_color = ""

    def commit_hex(self, key: str) -> None:
        if key == "crystal":
            index = self.crystal_mode_combo.findData(CRYSTAL_COLOR_MODE_CORE)
            if index >= 0:
                self.crystal_mode_combo.setCurrentIndex(index)
        _, field = self.rows[key]
        text = field.text().strip()
        if not text:
            self.draft_colors.pop(key, None)
        else:
            normalized = normalize_custom_colors({key: text}).get(key)
            if normalized:
                self.draft_colors[key] = normalized
        self._sync_rows()

    def reset_colors(self) -> None:
        self.draft_colors = {}
        self.draft_use_custom_timer_colors = False
        self.timer_colors_check.setChecked(False)
        self.draft_timer_color_level = 0.0
        self.timer_level_slider.setValue(0)
        self._sync_rows()

    def save_and_close(self) -> None:
        self.owner.set_custom_colors(
            normalize_custom_colors(self.draft_colors),
            bool(self.timer_colors_check.isChecked()),
            float(self.draft_timer_color_level),
            crystal_color_mode=self.draft_crystal_color_mode,
        )
        self.close()


VISUAL_COLOR_EDITOR_OPTIONS = (
    (VISUAL_MODE_CRYSTAL_REACTOR, "Crystal"),
    (VISUAL_MODE_SPHERE, "Satellite"),
    (VISUAL_MODE_LIGHTWEIGHT_ROWS, "Brick"),
    (VISUAL_MODE_SINGULARITY, "Singularity"),
    (VISUAL_MODE_PRISM_GATE, "Pulse Rings"),
    ("streak_records", "Streak Records"),
)

VISUAL_COLOR_EDITOR_FIELDS = {
    VISUAL_MODE_PRISM_GATE: (
        ("core", "Ring Core", "The glow at the center of the rotating rings."),
        ("red", "Again", "Fracture energy."),
        ("yellow", "Hard", "Hard answer pulse."),
        ("green", "Good", "Good answer pulse."),
        ("blue", "Easy", "Easy answer pulse."),
    ),
    VISUAL_MODE_SPHERE: (
        ("core", "Center", "The center orb."),
        ("red", "Again", "Again satellites."),
        ("yellow", "Hard", "Hard satellites."),
        ("green", "Good", "Good satellites."),
        ("blue", "Easy", "Easy satellites."),
    ),
    VISUAL_MODE_LIGHTWEIGHT_ROWS: (
        ("red", "Again", "Again bricks."),
        ("yellow", "Hard", "Hard bricks."),
        ("green", "Good", "Good bricks."),
        ("blue", "Easy", "Easy bricks."),
    ),
    VISUAL_MODE_SINGULARITY: (
        ("core", "Core", "The event horizon, corona, grid, and sparks."),
        ("red", "Again", "Again event energy."),
        ("yellow", "Hard", "Hard event energy."),
        ("green", "Good", "Good event energy."),
        ("blue", "Easy", "Easy event energy."),
    ),
}


class VisualColorCustomizerDialog(QDialog):
    """One visual at a time color editor with independent saved palettes."""

    def __init__(self, owner: "SettingsDialog", focus_visual: str = "") -> None:
        super().__init__(owner)
        self.owner = owner
        self._allow_close = False
        self._picker_dialog: Optional[QColorDialog] = None
        self._picker_key = ""
        self._picker_original_color = ""
        self.rows: dict[str, tuple[OrbPreviewButton, QLineEdit]] = {}
        self.draft_palettes = normalize_visual_color_palettes(
            getattr(owner, "visual_color_palettes", {}),
            legacy_colors=owner.custom_colors,
        )
        self.draft_scoreboard_colors = normalize_scoreboard_colors(
            getattr(owner, "scoreboard_colors", {})
        )
        owner_mode = str(
            getattr(owner.visual_mode_combo, "currentData", lambda: VISUAL_MODE_SPHERE)()
            or VISUAL_MODE_SPHERE
        )
        self.selected_visual = self._normalize_editor_visual(focus_visual or owner_mode)
        current_crystal_mode = normalize_crystal_color_mode(
            owner.crystal_color_mode_combo.currentData()
            if owner.crystal_color_mode_combo is not None
            else getattr(owner.controller, "crystal_color_mode", CRYSTAL_COLOR_MODE_CORE)
        )
        self.draft_crystal_color_mode = (
            CRYSTAL_COLOR_MODE_ANSWER
            if current_crystal_mode == CRYSTAL_COLOR_MODE_ANSWER
            else CRYSTAL_COLOR_MODE_CORE
        )
        self._saved_palettes = {
            visual: dict(palette) for visual, palette in self.draft_palettes.items()
        }
        self._saved_scoreboard_colors = dict(self.draft_scoreboard_colors)
        self._saved_crystal_color_mode = self.draft_crystal_color_mode

        self.setModal(True)
        self.setWindowTitle("Visual Colors")
        self.setObjectName("speedStreakVisualColorEditor")
        self.setMinimumSize(620, 560)
        _apply_consistent_dialog_style(self)
        self.setStyleSheet(
            """
            QDialog#speedStreakVisualColorEditor {
              background: #0d141f;
              color: #edf3ff;
              font-size: 12px;
            }
            QDialog#speedStreakVisualColorEditor QLabel {
              color: #edf3ff;
              background: transparent;
              border: none;
            }
            QScrollArea,
            QScrollArea > QWidget > QWidget,
            QWidget#visualColorContent {
              background: #0d141f;
              border: none;
            }
            QFrame[visualColorRow="true"] {
              background: transparent;
              border: none;
              border-radius: 0;
            }
            QFrame[visualColorSeparator="true"] {
              min-height: 1px;
              max-height: 1px;
              background: rgba(130, 153, 190, 0.16);
              border: none;
            }
            QLineEdit, QComboBox {
              min-height: 34px;
              padding: 3px 10px;
              background: #101a28;
              color: #edf3ff;
              border: 1px solid #34465e;
              border-radius: 5px;
              font-weight: 700;
            }
            QLineEdit { max-width: 112px; }
            QLineEdit:hover, QComboBox:hover { border-color: #4d6687; }
            QLineEdit:focus, QComboBox:focus { border-color: #6d9ce7; }
            QComboBox::drop-down {
              width: 24px;
              border: none;
              background: transparent;
            }
            QComboBox QAbstractItemView {
              color: #edf3ff;
              background: #111b29;
              border: 1px solid #34465e;
              selection-background-color: #315f9f;
              selection-color: #ffffff;
              outline: none;
            }
            QPushButton[visualColorSwatch="true"] {
              background: transparent;
              border: none;
              padding: 0;
            }
            QPushButton[primaryAction="true"] {
              background: #356dcc;
              color: white;
              border: 1px solid #5d8fe2;
              border-radius: 5px;
              padding: 8px 15px;
              font-weight: 800;
            }
            QPushButton[primaryAction="true"]:hover {
              background: #4079d5;
            }
            QPushButton[secondaryAction="true"] {
              background: transparent;
              color: #aebdd2;
              border: none;
              border-radius: 0;
              padding: 8px 10px;
              font-weight: 700;
            }
            QPushButton[secondaryAction="true"]:hover {
              color: #ffffff;
              background: transparent;
            }
            QScrollBar:vertical {
              background: transparent;
              width: 8px;
              margin: 2px 0;
            }
            QScrollBar::handle:vertical {
              background: #3b4c64;
              min-height: 28px;
              border-radius: 4px;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical,
            QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {
              background: none;
              border: none;
              height: 0;
            }
            """
        )

        outer = QVBoxLayout(self)
        outer.setContentsMargins(20, 18, 20, 18)
        outer.setSpacing(10)
        header = QHBoxLayout()
        header.setSpacing(18)
        title = QLabel("Visual Colors", self)
        title.setStyleSheet("font-size: 22px; font-weight: 800;")
        header.addWidget(title)
        header.addStretch(1)
        selector = QVBoxLayout()
        selector.setSpacing(3)
        selector_label = QLabel("EDITING", self)
        selector_label.setStyleSheet("font-size: 10px; font-weight: 800; color: #8397b5;")
        selector.addWidget(selector_label)
        self.visual_combo = ScrollSafeComboBox(self)
        self.visual_combo.setFixedWidth(180)
        for value, label in VISUAL_COLOR_EDITOR_OPTIONS:
            self.visual_combo.addItem(label, value)
        self.visual_combo.setCurrentIndex(max(0, self.visual_combo.findData(self.selected_visual)))
        self.visual_combo.currentIndexChanged.connect(self._on_visual_changed)
        selector.addWidget(self.visual_combo)
        header.addLayout(selector)
        outer.addLayout(header)

        scroll = QScrollArea(self)
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.content = QWidget(scroll)
        self.content.setObjectName("visualColorContent")
        self.content_layout = QVBoxLayout(self.content)
        self.content_layout.setContentsMargins(0, 8, 0, 8)
        self.content_layout.setSpacing(0)
        scroll.setWidget(self.content)
        outer.addWidget(scroll, 1)

        actions = QHBoxLayout()
        self.reset_button = QPushButton("Reset This Visual", self)
        self.reset_button.setProperty("secondaryAction", "true")
        self.reset_button.clicked.connect(self.reset_selected_visual)
        actions.addWidget(self.reset_button)
        actions.addStretch(1)
        cancel_button = QPushButton("Close", self)
        cancel_button.setProperty("secondaryAction", "true")
        cancel_button.clicked.connect(self.close)
        actions.addWidget(cancel_button)
        save_button = QPushButton("Save Colors", self)
        save_button.setProperty("primaryAction", "true")
        save_button.clicked.connect(self.save_and_close)
        actions.addWidget(save_button)
        outer.addLayout(actions)

        self._rebuild_content()
        self.resize(700, 660)

    def _normalize_editor_visual(self, value: str) -> str:
        aliases = {
            "crystal": VISUAL_MODE_CRYSTAL_REACTOR,
            "satellite": VISUAL_MODE_SPHERE,
            "brick": VISUAL_MODE_LIGHTWEIGHT_ROWS,
        }
        raw = str(value or "").strip().lower()
        if raw in aliases:
            return aliases[raw]
        if raw in {item[0] for item in VISUAL_COLOR_EDITOR_OPTIONS}:
            return raw
        return VISUAL_MODE_SPHERE

    def _on_visual_changed(self, *_args: Any) -> None:
        was_streak_records = self.selected_visual == "streak_records"
        self._commit_visible_hex_fields()
        if was_streak_records:
            self.owner.preview_scoreboard_colors(self.draft_scoreboard_colors)
        self.selected_visual = self._normalize_editor_visual(str(self.visual_combo.currentData() or ""))
        self._rebuild_content()

    def _clear_content(self) -> None:
        while self.content_layout.count():
            item = self.content_layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()
        self.rows = {}

    def _rebuild_content(self) -> None:
        self._clear_content()
        if self.selected_visual == "streak_records":
            self.reset_button.setText("Reset Record Colors")
            self._add_color_row(
                "label",
                "Record labels",
                "All-Time Best, Today's Best, Live, list headings, ranks, and dates.",
            )
            self._add_color_row(
                "value",
                "Streak numbers",
                "The best, live, and five-record streak values.",
            )
            self._add_color_row(
                "new_record",
                "New record",
                "The record number, label, and glow after you beat a saved best.",
            )
        elif self.selected_visual == VISUAL_MODE_CRYSTAL_REACTOR:
            self.reset_button.setText("Reset This Visual")
            self._add_crystal_controls()
        else:
            self.reset_button.setText("Reset This Visual")
            for field in VISUAL_COLOR_EDITOR_FIELDS[self.selected_visual]:
                self._add_color_row(*field)
        self.content_layout.addStretch(1)
        self._sync_rows()

    def _preview_kind(self) -> str:
        if self.selected_visual == "streak_records":
            return "core"
        if self.selected_visual == VISUAL_MODE_CRYSTAL_REACTOR:
            return "crystal"
        if self.selected_visual == VISUAL_MODE_LIGHTWEIGHT_ROWS:
            return "brick"
        if self.selected_visual == VISUAL_MODE_PRISM_GATE:
            return "prism_gate"
        if self.selected_visual == VISUAL_MODE_SINGULARITY:
            return "singularity"
        return "satellite"

    def _add_crystal_controls(self) -> None:
        mode_row = QWidget(self.content)
        mode_layout = QHBoxLayout(mode_row)
        mode_layout.setContentsMargins(4, 5, 4, 11)
        mode_layout.setSpacing(12)
        label = QLabel("Color mode", mode_row)
        label.setStyleSheet("font-size: 12px; font-weight: 800;")
        mode_layout.addWidget(label)
        mode_layout.addStretch(1)
        self.crystal_mode_combo = ScrollSafeComboBox(mode_row)
        self.crystal_mode_combo.setFixedWidth(180)
        self.crystal_mode_combo.addItem("Single crystal color", CRYSTAL_COLOR_MODE_CORE)
        self.crystal_mode_combo.addItem("Rating colors", CRYSTAL_COLOR_MODE_ANSWER)
        self.crystal_mode_combo.setCurrentIndex(
            max(0, self.crystal_mode_combo.findData(self.draft_crystal_color_mode))
        )
        self.crystal_mode_combo.currentIndexChanged.connect(self._on_crystal_mode_changed)
        mode_layout.addWidget(self.crystal_mode_combo)
        self.content_layout.addWidget(mode_row)
        self._add_separator()
        if self.draft_crystal_color_mode == CRYSTAL_COLOR_MODE_ANSWER:
            for field in (
                ("red", "Again", "Again crystals."),
                ("yellow", "Hard", "Hard crystals."),
                ("green", "Good", "Good crystals."),
                ("blue", "Easy", "Easy crystals."),
            ):
                self._add_color_row(*field)
        else:
            self._add_color_row(
                "crystal",
                "Crystal color",
                "The original Ice appearance is used until you choose a color.",
            )

    def _on_crystal_mode_changed(self, *_args: Any) -> None:
        self._commit_visible_hex_fields()
        self.draft_crystal_color_mode = (
            CRYSTAL_COLOR_MODE_ANSWER
            if self.crystal_mode_combo.currentData() == CRYSTAL_COLOR_MODE_ANSWER
            else CRYSTAL_COLOR_MODE_CORE
        )
        self._rebuild_content()

    def _add_color_row(self, key: str, label: str, help_text: str) -> None:
        row = QFrame(self.content)
        row.setProperty("visualColorRow", "true")
        row_layout = QHBoxLayout(row)
        row_layout.setContentsMargins(4, 11, 4, 11)
        row_layout.setSpacing(12)
        copy = QVBoxLayout()
        copy.setSpacing(2)
        title = QLabel(label, row)
        title.setStyleSheet("font-size: 13px; font-weight: 850;")
        help_label = QLabel(help_text, row)
        help_label.setWordWrap(True)
        help_label.setStyleSheet("font-size: 11px; color: #91a5c5;")
        copy.addWidget(title)
        copy.addWidget(help_label)
        row_layout.addLayout(copy, 1)
        preview_kind = self._preview_kind()
        if self.selected_visual == "streak_records":
            preview_kind = (
                "record_new"
                if key == "new_record"
                else ("record_value" if key == "value" else "record_label")
            )
        swatch = OrbPreviewButton(preview_kind, row)
        swatch.setProperty("visualColorSwatch", "true")
        swatch.setToolTip(f"Choose {label.lower()}")
        swatch.clicked.connect(lambda _checked=False, color_key=key: self.pick_color(color_key))
        row_layout.addWidget(swatch)
        field = QLineEdit(row)
        field.setMaxLength(7)
        field.editingFinished.connect(lambda color_key=key: self.commit_hex(color_key))
        row_layout.addWidget(field)
        self.rows[key] = (swatch, field)
        self.content_layout.addWidget(row)
        self._add_separator()

    def _add_separator(self) -> None:
        separator = QFrame(self.content)
        separator.setProperty("visualColorSeparator", "true")
        separator.setFixedHeight(1)
        self.content_layout.addWidget(separator)

    def _current_palette(self) -> dict[str, str]:
        if self.selected_visual == "streak_records":
            return self.draft_scoreboard_colors
        return self.draft_palettes.setdefault(self.selected_visual, {})

    def _normalize_current_palette(self, value: dict[str, str]) -> dict[str, str]:
        if self.selected_visual == "streak_records":
            return normalize_scoreboard_colors(value)
        return normalize_color_overrides(value)

    def _current_defaults(self) -> dict[str, str]:
        if self.selected_visual == "streak_records":
            return dict(DEFAULT_SCOREBOARD_COLORS)
        return theme_default_colors(self.owner.current_theme_key)

    def resolved_color(self, key: str) -> str:
        defaults = self._current_defaults()
        return self._normalize_current_palette(self._current_palette()).get(key, defaults[key])

    def _sync_rows(self) -> None:
        defaults = self._current_defaults()
        palette = self._normalize_current_palette(self._current_palette())
        for key, (swatch, field) in self.rows.items():
            color = palette.get(key, defaults[key])
            swatch.set_preview(color)
            field.setPlaceholderText(defaults[key])
            if field.text() != color:
                field.setText(color)
        if self.selected_visual == "streak_records":
            self.owner.preview_scoreboard_colors(self.draft_scoreboard_colors)

    def _commit_visible_hex_fields(self) -> None:
        for key, (_swatch, field) in list(self.rows.items()):
            if not field.isModified():
                continue
            text = field.text().strip()
            if not text:
                self._current_palette().pop(key, None)
                continue
            color = self._normalize_current_palette({key: text}).get(key)
            if color:
                self._current_palette()[key] = color

    def commit_hex(self, key: str) -> None:
        row = self.rows.get(key)
        if row is None:
            return
        text = row[1].text().strip()
        if not text:
            self._current_palette().pop(key, None)
        else:
            color = self._normalize_current_palette({key: text}).get(key)
            if color:
                self._current_palette()[key] = color
        self._sync_rows()

    def pick_color(self, key: str) -> None:
        self._commit_visible_hex_fields()
        self._picker_key = key
        self._picker_original_color = self._current_palette().get(key, "")
        dialog = QColorDialog(QColor(self.resolved_color(key)), self)
        dialog.setOption(QColorDialog.ColorDialogOption.DontUseNativeDialog, True)
        dialog.setWindowTitle("Choose Color")
        dialog.currentColorChanged.connect(self._preview_picker_color)
        dialog.colorSelected.connect(self._accept_picker_color)
        dialog.rejected.connect(self._cancel_picker_color)
        self._picker_dialog = dialog
        dialog.open()

    def _preview_picker_color(self, color: QColor) -> None:
        if color.isValid() and self._picker_key:
            self._current_palette()[self._picker_key] = str(color.name())
            self._sync_rows()

    def _accept_picker_color(self, color: QColor) -> None:
        if color.isValid() and self._picker_key:
            self._current_palette()[self._picker_key] = str(color.name())
            self._sync_rows()
        self._clear_picker_state()

    def _cancel_picker_color(self) -> None:
        if self._picker_key:
            if self._picker_original_color:
                self._current_palette()[self._picker_key] = self._picker_original_color
            else:
                self._current_palette().pop(self._picker_key, None)
            self._sync_rows()
        self._clear_picker_state()

    def _clear_picker_state(self) -> None:
        self._picker_dialog = None
        self._picker_key = ""
        self._picker_original_color = ""

    def reset_selected_visual(self) -> None:
        if self.selected_visual == "streak_records":
            self.draft_scoreboard_colors = {}
        else:
            self.draft_palettes.pop(self.selected_visual, None)
        if self.selected_visual == VISUAL_MODE_CRYSTAL_REACTOR:
            self.draft_crystal_color_mode = CRYSTAL_COLOR_MODE_CORE
        self._rebuild_content()

    def _is_dirty(self) -> bool:
        self._commit_visible_hex_fields()
        normalized = normalize_visual_color_palettes(self.draft_palettes)
        saved = normalize_visual_color_palettes(self._saved_palettes)
        return (
            normalized != saved
            or normalize_scoreboard_colors(self.draft_scoreboard_colors)
            != normalize_scoreboard_colors(self._saved_scoreboard_colors)
            or self.draft_crystal_color_mode != self._saved_crystal_color_mode
        )

    def _save(self) -> None:
        self._commit_visible_hex_fields()
        self.owner.set_visual_color_palettes(
            normalize_visual_color_palettes(self.draft_palettes),
            crystal_color_mode=self.draft_crystal_color_mode,
        )
        self.owner.set_scoreboard_colors(normalize_scoreboard_colors(self.draft_scoreboard_colors))
        self._saved_palettes = normalize_visual_color_palettes(self.draft_palettes)
        self._saved_scoreboard_colors = normalize_scoreboard_colors(self.draft_scoreboard_colors)
        self._saved_crystal_color_mode = self.draft_crystal_color_mode

    def save_and_close(self) -> None:
        self._save()
        self._allow_close = True
        self.accept()

    def reject(self) -> None:
        # Escape and the native title-bar close button must use the same
        # unsaved-change path as the explicit Close action.
        self.close()

    def closeEvent(self, event: Any) -> None:
        if self._allow_close or not self._is_dirty():
            self.owner.cancel_scoreboard_color_preview()
            event.accept()
            return
        prompt = QMessageBox(self)
        prompt.setIcon(QMessageBox.Icon.Warning)
        prompt.setWindowTitle("Unsaved Changes")
        prompt.setText("Save your changes before closing?")
        save_button = prompt.addButton("Save", QMessageBox.ButtonRole.AcceptRole)
        discard_button = prompt.addButton("Discard", QMessageBox.ButtonRole.DestructiveRole)
        keep_button = prompt.addButton("Cancel", QMessageBox.ButtonRole.RejectRole)
        prompt.setDefaultButton(save_button)
        prompt.setEscapeButton(keep_button)
        prompt.exec()
        clicked = prompt.clickedButton()
        if clicked is save_button:
            self._save()
            self._allow_close = True
            event.accept()
        elif clicked is discard_button:
            self.owner.cancel_scoreboard_color_preview()
            self._allow_close = True
            event.accept()
        else:
            if clicked is keep_button:
                self.raise_()
            event.ignore()


class SidebarSwitch(QCheckBox):
    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__("", parent)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFixedSize(54, 30)

    def paintEvent(self, _event: Any) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)

        track_rect = QRectF(3, 5, self.width() - 6, self.height() - 10)
        knob_size = track_rect.height() - 4
        knob_x = track_rect.right() - knob_size - 2 if self.isChecked() else track_rect.left() + 2
        knob_rect = QRectF(knob_x, track_rect.top() + 2, knob_size, knob_size)

        track_gradient = QLinearGradient(track_rect.topLeft(), track_rect.topRight())
        if self.isChecked():
            track_gradient.setColorAt(0.0, QColor("#5f9cff"))
            track_gradient.setColorAt(1.0, QColor("#7fb0ff"))
            border_color = QColor(180, 214, 255, 120)
        else:
            track_gradient.setColorAt(0.0, QColor(40, 47, 61, 235))
            track_gradient.setColorAt(1.0, QColor(24, 30, 41, 235))
            border_color = QColor(125, 138, 162, 86)

        if not self.isEnabled():
            painter.setOpacity(0.45)

        painter.setPen(QPen(border_color, 1))
        painter.setBrush(track_gradient)
        painter.drawRoundedRect(track_rect, track_rect.height() / 2, track_rect.height() / 2)

        knob_gradient = QRadialGradient(knob_rect.center(), knob_rect.width() * 0.65)
        knob_gradient.setColorAt(0.0, QColor(255, 255, 255, 250))
        knob_gradient.setColorAt(1.0, QColor(222, 231, 245, 250))
        painter.setPen(QPen(QColor(255, 255, 255, 48), 1))
        painter.setBrush(knob_gradient)
        painter.drawEllipse(knob_rect)

        if self.hasFocus():
            focus_rect = QRectF(1.5, 3.5, self.width() - 3, self.height() - 7)
            painter.setOpacity(1.0)
            painter.setPen(QPen(QColor(132, 181, 255, 170), 1.4))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawRoundedRect(focus_rect, focus_rect.height() / 2, focus_rect.height() / 2)

        painter.end()

    def hitButton(self, pos: Any) -> bool:
        return self.rect().contains(pos)


class ThemePickerDialog(QDialog):
    def __init__(self, owner: "SettingsDialog") -> None:
        super().__init__(owner)
        self.owner = owner
        self.setModal(True)
        self.setWindowFlags(Qt.WindowType.Dialog)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, False)
        self.setObjectName("speedStreakThemePicker")
        _apply_consistent_dialog_style(self)
        _legacy_theme_stylesheet = """
            QDialog#speedStreakThemePicker {
              background: rgba(4, 8, 20, 168);
            }
            QFrame#themePickerCard {
              background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 rgba(7, 16, 34, 248),
                stop:1 rgba(8, 18, 39, 240));
              border: 1px solid rgba(140, 180, 255, 0.18);
              border-radius: 24px;
            }
            QLabel {
              color: #eef3ff;
            }
            QPushButton {
              color: #eef3ff;
              border-radius: 16px;
              padding: 10px 12px;
              font-size: 12px;
              font-weight: 800;
              border: 1px solid rgba(255,255,255,0.12);
              background: rgba(255,255,255,0.06);
            }
            QPushButton:hover {
              background: rgba(255,255,255,0.12);
            }
            QPushButton[current="true"] {
              border-color: rgba(127,176,255,0.36);
              background: rgba(127,176,255,0.18);
            }
            """
        self.setStyleSheet(POPUP_DIALOG_STYLESHEET)

        outer = QVBoxLayout(self)
        outer.setContentsMargins(18, 18, 18, 18)
        card = ModernSurface("popup_card", self)
        card.setObjectName("themePickerCard")
        layout = QVBoxLayout(card)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(14)

        title = QLabel("Choose A Theme", card)
        title.setStyleSheet("font-size: 24px; font-weight: 900;")
        copy = QLabel("Pick a night-mode palette for the sidebar.", card)
        copy.setStyleSheet("color: #96a7cf; font-size: 13px;")
        layout.addWidget(title)
        layout.addWidget(copy)

        grid = QGridLayout()
        grid.setHorizontalSpacing(12)
        grid.setVerticalSpacing(12)
        current = self.owner.current_theme_key
        for index, (key, label, top, bottom) in enumerate(THEMES):
            button = ModernButton(label, card)
            button.setProperty("current", "true" if key == current else "false")
            button.setProperty("themeTop", top)
            button.setProperty("themeBottom", bottom)
            button.setMinimumHeight(72)
            button.clicked.connect(lambda _=False, theme_key=key: self._pick(theme_key))
            row, col = divmod(index, 2)
            grid.addWidget(button, row, col)
        layout.addLayout(grid)
        outer.addWidget(card)
        self.resize(620, 520)

    def _pick(self, theme_key: str) -> None:
        self.owner.set_theme(theme_key)
        self.close()


class NoteTypePickerDialog(QDialog):
    def __init__(
        self,
        parent: QWidget,
        note_type_names: list[str],
        selected_names: list[str],
    ) -> None:
        super().__init__(parent)
        _apply_consistent_dialog_style(self)
        self.setStyleSheet(POPUP_DIALOG_STYLESHEET)
        self.setWindowTitle("Choose Note Types")
        self.setModal(True)
        self.resize(560, 620)
        self.setMinimumSize(440, 420)

        selected_keys = {name.casefold() for name in selected_names}
        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(10)

        title = QLabel("Select note types for this timer rule", self)
        title.setStyleSheet("font-size: 17px; font-weight: 800; color: #f2f5fb;")
        layout.addWidget(title)
        help_text = QLabel(
            "Search the note types in this Anki collection, then check every note type that should share these timer settings.",
            self,
        )
        help_text.setWordWrap(True)
        help_text.setProperty("class", "helpText")
        layout.addWidget(help_text)

        self.filter_input = QLineEdit(self)
        self.filter_input.setPlaceholderText("Filter note types...")
        self.filter_input.setClearButtonEnabled(True)
        layout.addWidget(self.filter_input)

        self.note_type_list = QListWidget(self)
        self.note_type_list.setAlternatingRowColors(True)
        for name in sorted(note_type_names, key=str.casefold):
            item = QListWidgetItem(name, self.note_type_list)
            item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
            item.setCheckState(
                Qt.CheckState.Checked if name.casefold() in selected_keys else Qt.CheckState.Unchecked
            )
        layout.addWidget(self.note_type_list, 1)

        utility_row = QHBoxLayout()
        self.selection_label = QLabel("", self)
        self.selection_label.setProperty("class", "helpText")
        utility_row.addWidget(self.selection_label, 1)
        select_visible = ModernButton("Select Visible", self)
        clear_visible = ModernButton("Clear Visible", self)
        select_visible.clicked.connect(lambda _=False: self._set_visible_items_checked(True))
        clear_visible.clicked.connect(lambda _=False: self._set_visible_items_checked(False))
        utility_row.addWidget(select_visible)
        utility_row.addWidget(clear_visible)
        layout.addLayout(utility_row)

        action_row = QHBoxLayout()
        action_row.addStretch(1)
        cancel_button = ModernButton("Cancel", self)
        apply_button = ModernButton("Apply Selection", self)
        apply_button.setProperty("class", "primaryAction")
        cancel_button.setAutoDefault(False)
        apply_button.setAutoDefault(False)
        cancel_button.clicked.connect(self.reject)
        apply_button.clicked.connect(self.accept)
        action_row.addWidget(cancel_button)
        action_row.addWidget(apply_button)
        layout.addLayout(action_row)

        self.filter_input.textChanged.connect(self._apply_filter)
        self.note_type_list.itemChanged.connect(lambda _item: self._update_selection_label())
        self._update_selection_label()
        self.filter_input.setFocus()

    def selected_names(self) -> list[str]:
        return [
            self.note_type_list.item(index).text()
            for index in range(self.note_type_list.count())
            if self.note_type_list.item(index).checkState() == Qt.CheckState.Checked
        ]

    def _apply_filter(self, text: str) -> None:
        query = str(text or "").strip().casefold()
        for index in range(self.note_type_list.count()):
            item = self.note_type_list.item(index)
            item.setHidden(bool(query and query not in item.text().casefold()))

    def _set_visible_items_checked(self, checked: bool) -> None:
        state = Qt.CheckState.Checked if checked else Qt.CheckState.Unchecked
        for index in range(self.note_type_list.count()):
            item = self.note_type_list.item(index)
            if not item.isHidden():
                item.setCheckState(state)

    def _update_selection_label(self) -> None:
        count = len(self.selected_names())
        self.selection_label.setText(f"{count} note type{'s' if count != 1 else ''} selected")

    def keyPressEvent(self, event: Any) -> None:
        if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            event.accept()
            return
        super().keyPressEvent(event)


class AudioDiagnosticsDialog(QDialog):
    _EVENT_KEYS = ("again", "hard", "good", "easy")

    def __init__(self, owner: "SettingsDialog") -> None:
        super().__init__(owner)
        self.owner = owner
        self.controller = owner.controller
        self.setWindowTitle("Audio Check")
        self.setModal(True)
        self.resize(680, 610)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(10)

        title = QLabel("Audio playback check", self)
        title.setStyleSheet("font-size: 17px; font-weight: 800;")
        layout.addWidget(title)
        help_text = QLabel(
            "Play the sound currently selected for each rating through Speed Streak's native "
            "and browser playback paths. Then record what you heard and copy the privacy-safe report.",
            self,
        )
        help_text.setWordWrap(True)
        help_text.setProperty("class", "helpText")
        layout.addWidget(help_text)

        self.event_combo = ScrollSafeComboBox(self)
        labels = {str(item["event"]): str(item["label"]) for item in HAPTIC_EVENT_OPTIONS}
        for event_key in self._EVENT_KEYS:
            self.event_combo.addItem(labels.get(event_key, event_key.title()), event_key)
        self.event_combo.currentIndexChanged.connect(self._refresh_report)
        layout.addWidget(self.event_combo)

        self.file_label = QLabel("", self)
        self.file_label.setWordWrap(True)
        self.file_label.setProperty("class", "helpText")
        layout.addWidget(self.file_label)

        test_row = QHBoxLayout()
        native_button = ModernButton("Play Native", self)
        native_button.setProperty("class", "secondaryAction")
        native_button.clicked.connect(self._play_native)
        if not native_audio_enabled():
            native_button.setEnabled(False)
            native_button.setText("Native disabled on macOS")
            help_text.setText("This build uses browser audio on macOS to avoid the QtMultimedia crash. Play Browser, then copy the report to verify your build and playback result.")
        compatibility_button = ModernButton("Play Browser", self)
        compatibility_button.setProperty("class", "secondaryAction")
        compatibility_button.clicked.connect(self._play_compatibility)
        test_row.addWidget(native_button)
        test_row.addWidget(compatibility_button)
        test_row.addStretch(1)
        layout.addLayout(test_row)

        self.status_label = QLabel(
            "Browser playback is available when this window is opened while a review card is on screen.",
            self,
        )
        self.status_label.setWordWrap(True)
        self.status_label.setProperty("class", "helpText")
        layout.addWidget(self.status_label)

        result_label = QLabel("What did you hear?", self)
        result_label.setProperty("class", "fieldLabel")
        layout.addWidget(result_label)
        self.result_combo = ScrollSafeComboBox(self)
        for label, value in (
            ("Not answered", "not answered"),
            ("Both tests", "both"),
            ("Low-latency only", "low-latency only"),
            ("Compatibility only", "compatibility only"),
            ("Neither test", "neither"),
        ):
            self.result_combo.addItem(label, value)
        self.result_combo.currentIndexChanged.connect(self._refresh_report)
        layout.addWidget(self.result_combo)

        self.report_box = QPlainTextEdit(self)
        self.report_box.setReadOnly(True)
        self.report_box.setMinimumHeight(235)
        layout.addWidget(self.report_box, 1)

        action_row = QHBoxLayout()
        copy_button = ModernButton("Copy Report", self)
        copy_button.setProperty("class", "primaryAction")
        copy_button.clicked.connect(self._copy_report)
        close_button = ModernButton("Close", self)
        close_button.clicked.connect(self.accept)
        action_row.addStretch(1)
        action_row.addWidget(copy_button)
        action_row.addWidget(close_button)
        layout.addLayout(action_row)
        self._refresh_report()

    def _context(self) -> tuple[str, str, int]:
        event_key = str(self.event_combo.currentData() or "again")
        selected = self.owner._current_audio_file_for_event(event_key)
        normalized = self.controller.normalize_audio_feedback_file(selected)
        volume = self.owner._current_audio_volume_for_event(event_key)
        return event_key, normalized, volume

    def _refresh_report(self, *_args: Any) -> None:
        event_key, file_name, volume = self._context()
        self.file_label.setText(
            f"Test file: {file_name or 'unavailable'} · Volume: {volume}%"
        )
        result = str(self.result_combo.currentData() or "not answered")
        report = self.controller.audio_diagnostic_report(event_key, file_name, volume, result)
        self.report_box.setPlainText(report)

    def _play_native(self, _checked: bool = False) -> None:
        _event_key, file_name, volume = self._context()
        played = self.controller.preview_native_audio_diagnostic(file_name, volume)
        self.status_label.setText(
            "Native playback was triggered. Mark what you actually heard below."
            if played
            else "Native playback failed; that result is included in the report."
        )
        self._refresh_report()

    def _play_compatibility(self, _checked: bool = False) -> None:
        _event_key, file_name, volume = self._context()
        played = self.controller.preview_compatibility_audio_diagnostic(file_name, volume)
        self.status_label.setText(
            "Browser playback was triggered. Mark what you actually heard below."
            if played
            else "Browser playback needs an active review card. Close Settings, enter review, and open Audio Check again."
        )
        self._refresh_report()

    def _copy_report(self, _checked: bool = False) -> None:
        self._refresh_report()
        QApplication.clipboard().setText(self.report_box.toPlainText())
        self.status_label.setText("Diagnostic report copied. It contains no absolute file paths.")


class SettingsDialog(QDialog):
    def __init__(self, controller: Any) -> None:
        super().__init__(mw)
        self.controller = controller
        self._syncing = False
        self.custom_colors: dict[str, str] = {}
        self.visual_color_palettes: dict[str, dict[str, str]] = {}
        self.scoreboard_colors: dict[str, str] = {}
        self.use_custom_timer_colors = False
        self.timer_color_level = 0.0
        self.audio_event_files = default_audio_event_files()
        self.audio_event_volumes = default_audio_event_volumes()
        self.audio_event_buttons: dict[str, QToolButton] = {}
        self.audio_upload_buttons: dict[str, QPushButton] = {}
        self.audio_preview_buttons: dict[str, QPushButton] = {}
        self.audio_volume_sliders: dict[str, QSlider] = {}
        self.audio_volume_labels: dict[str, QLabel] = {}
        self.audio_volume_persist_timer = QTimer(self)
        self.audio_volume_persist_timer.setSingleShot(True)
        self.audio_volume_persist_timer.setInterval(140)
        self.audio_volume_persist_timer.timeout.connect(self.persist_settings)
        self.countdown_audio_enabled_switch: SidebarSwitch | None = None
        self.countdown_audio_file = DEFAULT_COUNTDOWN_AUDIO_FILE
        self.countdown_audio_volume = DEFAULT_AUDIO_VOLUME_PERCENT
        self.countdown_warning_spin: ScrollSafeSpinBox | None = None
        self.countdown_alignment_slider: QSlider | None = None
        self.countdown_alignment_spin: ScrollSafeSpinBox | None = None
        self.countdown_alignment_preview_button: QPushButton | None = None
        self.countdown_alignment_summary: QLabel | None = None
        self.countdown_audio_group: QWidget | None = None
        self.haptic_event_patterns = default_haptic_event_patterns()
        self.haptic_controller_profile = "standard"
        self.haptic_profile_combo: ScrollSafeComboBox | None = None
        self.haptic_event_combos: dict[str, ScrollSafeComboBox] = {}
        self.haptic_preview_buttons: dict[str, QPushButton] = {}
        self.haptic_lab_buttons: dict[str, QPushButton] = {}
        self.shortcut_bindings = default_shortcut_bindings()
        self.shortcut_inputs: dict[str, QLineEdit] = {}
        self.shortcuts_section: QFrame | None = None
        self.timers_section: QFrame | None = None
        self.gameplay_panel: QFrame | None = None
        self.pause_shortcut_mode_combo: ScrollSafeComboBox | None = None
        self.block_answer_keys_while_paused_check: QCheckBox | None = None
        self.developer_status_timer: QTimer | None = None
        self.developer_hold_timer = QTimer(self)
        self.developer_hold_timer.setSingleShot(True)
        self.developer_hold_timer.setInterval(7000)
        self.developer_hold_timer.timeout.connect(self._complete_developer_hold)
        self._developer_hold_active = False
        self._developer_hold_filter_targets: list[QWidget] = []
        self.developer_testing_section: QWidget | None = None
        self.test_streak_spin: ScrollSafeSpinBox | None = None
        self.side_panel_enabled_check: QCheckBox | None = None
        self.display_mode_row: QFrame | None = None
        self.resume_run_after_restart_check: QCheckBox | None = None
        self.free_first_card_on_review_entry_check: QCheckBox | None = None
        self.answer_timeout_breaks_streak_check: QCheckBox | None = None
        self.gameplay_mode_combo: ScrollSafeComboBox | None = None
        self.scoreboard_layout_combo: ScrollSafeComboBox | None = None
        self.scoreboard_list_mode_combo: ScrollSafeComboBox | None = None
        self.scoreboard_order_combo: ScrollSafeComboBox | None = None
        self.scoreboard_purity_combo: ScrollSafeComboBox | None = None
        self.scoreboard_celebration_check: QCheckBox | None = None
        self.scoreboard_show_best_label_check: QCheckBox | None = None
        self.scoreboard_text_size_spin: ScrollSafeSpinBox | None = None
        self.sprint_time_enabled_check: QCheckBox | None = None
        self.sprint_show_record_check: QCheckBox | None = None
        self.sprint_show_prior_check: QCheckBox | None = None
        self.sprint_record_mode_combo: ScrollSafeComboBox | None = None
        self.sprint_undo_rule_combo: ScrollSafeComboBox | None = None
        self.sprint_show_title_check: QCheckBox | None = None
        self.sprint_text_size_spin: ScrollSafeSpinBox | None = None
        self.sprint_show_record_label_check: QCheckBox | None = None
        self.sprint_timer_section: QFrame | None = None
        self.scoreboard_section: QFrame | None = None
        self.scoreboard_detail_rows: list[QWidget] = []
        self.crystal_color_mode_combo: ScrollSafeComboBox | None = None
        # Kept as a compatibility attribute only. Render mode is controlled
        # by the side-panel visual/resource chooser.
        self.render_mode_combo: ScrollSafeComboBox | None = None
        self.no_pause_mode_check: QCheckBox | None = None
        self.no_undo_mode_check: QCheckBox | None = None
        self.show_focus_mode_toggles_check: QCheckBox | None = None
        self.boost_seconds_spin: ScrollSafeDoubleSpinBox | None = None
        self.max_boost_charges_spin: ScrollSafeSpinBox | None = None
        self.starting_boost_charges_spin: ScrollSafeSpinBox | None = None
        self.cards_per_boost_charge_spin: ScrollSafeSpinBox | None = None
        self.time_boost_setting_rows: list[QWidget] = []
        self.special_timing_anking_mode_combo: ScrollSafeComboBox | None = None
        self.special_timing_anking_question_spin: ScrollSafeDoubleSpinBox | None = None
        self.special_timing_anking_answer_spin: ScrollSafeDoubleSpinBox | None = None
        self.special_timing_typed_mode_combo: ScrollSafeComboBox | None = None
        self.special_timing_typed_question_spin: ScrollSafeDoubleSpinBox | None = None
        self.special_timing_typed_answer_spin: ScrollSafeDoubleSpinBox | None = None
        self.special_timing_tag_input: QLineEdit | None = None
        self.special_timing_tag_mode_combo: ScrollSafeComboBox | None = None
        self.special_timing_tag_question_spin: ScrollSafeDoubleSpinBox | None = None
        self.special_timing_tag_answer_spin: ScrollSafeDoubleSpinBox | None = None
        self.special_timer_rule_controls: dict[str, dict[str, QWidget]] = {}
        self.special_timer_tag_controls: list[dict[str, Any]] = []
        self.special_timer_tags_enabled_check: QCheckBox | None = None
        self.special_timer_tags_content: QWidget | None = None
        self.special_timer_tags_layout: QVBoxLayout | None = None
        self.special_timer_note_type_controls: list[dict[str, Any]] = []
        self.special_timer_note_types_enabled_check: QCheckBox | None = None
        self.special_timer_note_types_content: QWidget | None = None
        self.special_timer_note_types_layout: QVBoxLayout | None = None
        self.settings_scroll: QScrollArea | None = None
        self.settings_stack: QStackedWidget | None = None
        self.settings_page_scrolls: dict[str, QScrollArea] = {}
        self.settings_page_indices: dict[str, int] = {}
        self.settings_nav_buttons: dict[str, ModernButton] = {}
        self.current_settings_page = "gameplay"
        self.flag_palette = get_anki_flag_palette()

        self.setModal(False)
        self.setWindowTitle(f"Speed Streak Settings - {BUILD_ID}")
        self.setWindowFlag(Qt.WindowType.Window, True)
        self.setWindowFlag(Qt.WindowType.WindowMinMaxButtonsHint, True)
        # Keep the fully built dialog alive after the first close. Reopening
        # only resyncs values, avoiding repeated widget and stylesheet setup.
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose, False)
        self.setObjectName("speedStreakSettingsDialog")
        _apply_consistent_dialog_style(self)
        _legacy_settings_stylesheet = """
            QDialog#speedStreakSettingsDialog {
              background: #0d1117;
            }
            QFrame#speedStreakSettingsCard {
              background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 rgba(18, 24, 35, 250),
                stop:1 rgba(13, 18, 27, 250));
              border: 1px solid rgba(144, 157, 181, 0.14);
              border-radius: 20px;
            }
            QFrame#speedStreakSettingsHero {
              background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                stop:0 rgba(101, 140, 214, 0.10),
                stop:0.58 rgba(255, 255, 255, 0.02),
                stop:1 rgba(255, 255, 255, 0.01));
              border: 1px solid rgba(139, 153, 183, 0.12);
              border-radius: 16px;
            }
            QLabel#speedStreakSettingsTitle {
              color: #f2f5fb;
              font-size: 24px;
              font-weight: 800;
            }
            QLabel#speedStreakSettingsSub {
              color: #9eaabd;
              font-size: 12px;
            }
            QLabel[class="sectionTitle"] {
              color: #eef2fb;
              font-size: 15px;
              font-weight: 750;
            }
            QLabel#speedStreakHeroEyebrow {
              color: #8eb6ff;
              font-size: 11px;
              font-weight: 800;
              letter-spacing: 1px;
            }
            QLabel[class="sectionCopy"] {
              color: #93a1b8;
              font-size: 11px;
            }
            QToolButton[class="sectionToggle"] {
              color: #dce5f5;
              background: transparent;
              border: none;
              padding: 2px 0;
              text-align: left;
              font-size: 17px;
              font-weight: 800;
            }
            QToolButton[class="sectionToggle"]:hover {
              color: #f4f7ff;
              background: rgba(255, 255, 255, 0.045);
            }
            QToolButton[class="sectionToggle"]:checked {
              color: #f4f7ff;
              background: rgba(105, 156, 255, 0.08);
            }
            QToolButton[class="sectionToggle"]:pressed {
              color: #ffffff;
              background: rgba(105, 156, 255, 0.14);
            }
            QToolButton[class="sectionToggle"]:disabled {
              color: #687387;
              background: transparent;
            }
            QLabel[class="fieldLabel"] {
              color: #e5eaf5;
              font-size: 12px;
              font-weight: 700;
            }
            QLabel[class="fieldLabel"]:disabled {
              color: #6f7b91;
            }
            QLabel[class="helpText"] {
              color: #95a3ba;
              font-size: 11px;
            }
            QLabel[class="helpText"]:disabled {
              color: #687387;
            }
            QLabel[class="secondsUnit"] {
              color: #aeb9cc;
              font-size: 12px;
              font-weight: 700;
            }
            QLabel[class="secondsUnit"]:disabled {
              color: #687387;
            }
            QFrame[class="timerNotice"] {
              background: rgba(65, 111, 202, 0.18);
              border: 1px solid rgba(126, 174, 255, 0.58);
              border-radius: 10px;
            }
            QLabel[class="timerNoticeTitle"] {
              color: #dceaff;
              font-size: 13px;
              font-weight: 900;
            }
            QLabel[class="timerNoticeBody"] {
              color: #c5d8fa;
              font-size: 12px;
              font-weight: 700;
            }
            QLabel#errorLabel {
              color: #f58ea5;
              font-size: 12px;
              font-weight: 700;
            }
            QPushButton[class="primaryAction"], QPushButton[class="secondaryAction"], QPushButton[class="reviewLaterAction"], QPushButton#speedStreakSettingsClose, QToolButton[class="secondaryAction"] {
              color: #edf1fb;
              border-radius: 12px;
              padding: 8px 12px;
              font-size: 12px;
              font-weight: 800;
              border: 1px solid rgba(125, 137, 161, 0.18);
            }
            QPushButton[class="primaryAction"] {
              background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 rgba(95, 146, 245, 0.94),
                stop:1 rgba(65, 111, 202, 0.94));
              border-color: rgba(127, 169, 245, 0.42);
            }
            QPushButton[class="reviewLaterAction"] {
              background: rgba(44, 57, 81, 0.96);
              border-color: rgba(103, 143, 214, 0.26);
            }
            QPushButton[class="secondaryAction"], QPushButton#speedStreakSettingsClose, QToolButton[class="secondaryAction"] {
              background: rgba(33, 40, 54, 0.96);
            }
            QToolButton[class="secondaryAction"] {
              text-align: left;
              min-width: 260px;
            }
            QToolButton[class="secondaryAction"]::menu-indicator {
              subcontrol-origin: padding;
              subcontrol-position: center right;
              right: 10px;
            }
            QPushButton[class="dangerAction"] {
              color: #fff2f4;
              border-radius: 12px;
              padding: 8px 12px;
              font-size: 12px;
              font-weight: 800;
              border: 1px solid rgba(198, 103, 121, 0.24);
              background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 rgba(116, 50, 66, 0.92),
                stop:1 rgba(82, 35, 46, 0.92));
            }
            QPushButton[class="primaryAction"]:hover {
              background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 rgba(110, 158, 250, 0.96),
                stop:1 rgba(76, 122, 214, 0.96));
            }
            QPushButton[class="secondaryAction"]:hover, QPushButton[class="reviewLaterAction"]:hover, QPushButton#speedStreakSettingsClose:hover, QToolButton[class="secondaryAction"]:hover {
              background: rgba(42, 50, 66, 0.98);
            }
            QPushButton[class="dangerAction"]:hover {
              background: rgba(135, 56, 74, 0.96);
            }
            QPushButton:disabled, QToolButton[class="secondaryAction"]:disabled {
              color: #687387;
              background: rgba(20, 25, 35, 0.72);
              border-color: rgba(125, 137, 161, 0.08);
            }
            QFrame[class="sectionCard"] {
              border-radius: 16px;
            }
            QFrame[class="settingRow"], QFrame[class="toggleBlock"], QFrame[class="buttonRowGroup"] {
              background: rgba(255, 255, 255, 0.035);
              border: 1px solid rgba(151, 164, 188, 0.10);
              border-radius: 14px;
            }
            QFrame[class="settingRow"][disabled="true"] {
              background: rgba(255, 255, 255, 0.018);
              border-color: rgba(151, 164, 188, 0.06);
            }
            QDoubleSpinBox, QSpinBox, QComboBox, QLineEdit {
              min-height: 34px;
              padding: 4px 10px;
              border-radius: 12px;
              border: 1px solid rgba(127, 142, 169, 0.18);
              background: rgba(12, 17, 26, 0.92);
              color: #edf1fb;
              font-size: 12px;
              font-weight: 700;
            }
            QDoubleSpinBox:hover, QSpinBox:hover, QComboBox:hover, QLineEdit:hover {
              border-color: rgba(141, 171, 227, 0.28);
            }
            QDoubleSpinBox:focus, QSpinBox:focus, QComboBox:focus, QLineEdit:focus {
              border-color: rgba(105, 156, 255, 0.54);
              color: #f7f9ff;
            }
            QDoubleSpinBox:disabled, QSpinBox:disabled, QComboBox:disabled, QLineEdit:disabled {
              background: rgba(12, 17, 26, 0.42);
              color: #6f7b91;
              border-color: rgba(127, 142, 169, 0.08);
            }
            QLineEdit {
              selection-background-color: #4a76cf;
              selection-color: #f7f9ff;
            }
            QComboBox::drop-down {
              border: none;
              width: 22px;
              background: transparent;
            }
            QComboBox QAbstractItemView {
              border: 1px solid rgba(116, 128, 153, 0.22);
              background: rgba(17, 22, 31, 0.99);
              color: #edf1fb;
              selection-background-color: rgba(74, 118, 207, 0.92);
              selection-color: #f7f9ff;
              outline: none;
            }
            QCheckBox, QRadioButton {
              color: #edf1fb;
              font-size: 12px;
              font-weight: 700;
              spacing: 8px;
            }
            QCheckBox:hover, QRadioButton:hover {
              color: #ffffff;
            }
            QCheckBox:disabled, QRadioButton:disabled {
              color: #687387;
            }
            QCheckBox::indicator, QRadioButton::indicator {
              width: 15px;
              height: 15px;
            }
            QScrollArea {
              border: none;
              background: transparent;
            }
            QScrollArea > QWidget > QWidget {
              background: transparent;
            }
            QScrollBar:vertical {
              background: rgba(255,255,255,0.02);
              width: 8px;
              margin: 4px 0 4px 0;
              border-radius: 4px;
            }
            QScrollBar::handle:vertical {
              background: rgba(117, 140, 184, 0.34);
              min-height: 24px;
              border-radius: 4px;
            }
            QFrame#speedStreakAppearancePreview {
              border-radius: 14px;
              border: 1px solid rgba(112, 124, 149, 0.14);
              background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                stop:0 rgba(25, 32, 44, 0.94),
                stop:1 rgba(16, 21, 30, 0.94));
            }
            QLabel#speedStreakPreviewTitle {
              color: #eef2fb;
              font-size: 12px;
              font-weight: 800;
            }
            QLabel#speedStreakPreviewBody {
              color: #98a3b8;
              font-size: 11px;
            }
            QFrame[swatch="true"] {
              border-radius: 7px;
              border: 1px solid rgba(255,255,255,0.06);
            }
            """
        self.setStyleSheet(SETTINGS_DIALOG_STYLESHEET)

        outer = QVBoxLayout(self)
        outer.setContentsMargins(18, 18, 18, 18)

        card = ModernSurface("card", self)
        card.setObjectName("speedStreakSettingsCard")
        card.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(18, 14, 18, 16)
        card_layout.setSpacing(12)

        settings_shell = QWidget(card)
        settings_shell.setAutoFillBackground(False)
        settings_shell_layout = QHBoxLayout(settings_shell)
        settings_shell_layout.setContentsMargins(0, 0, 0, 0)
        settings_shell_layout.setSpacing(12)

        navigation = ModernSurface("row", settings_shell)
        navigation.setObjectName("speedStreakSettingsNavigation")
        navigation.setMinimumWidth(154)
        navigation.setMaximumWidth(178)
        navigation_layout = QVBoxLayout(navigation)
        navigation_layout.setContentsMargins(10, 12, 10, 12)
        navigation_layout.setSpacing(7)
        navigation_title = QLabel("SETTINGS", navigation)
        navigation_title.setObjectName("speedStreakSettingsNavigationTitle")
        navigation_layout.addWidget(navigation_title)
        for page_key, page_title, _page_description in SETTINGS_PAGES:
            button = ModernButton(page_title, navigation)
            button.setProperty("settingsNavigation", True)
            button.setCheckable(True)
            button.setMinimumHeight(40)
            button.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
            button.clicked.connect(
                lambda _checked=False, selected_page=page_key: self._select_settings_page(selected_page)
            )
            self.settings_nav_buttons[page_key] = button
            navigation_layout.addWidget(button)
        navigation_layout.addStretch(1)
        live_note = QLabel("Changes apply instantly.", navigation)
        live_note.setWordWrap(True)
        live_note.setObjectName("speedStreakSettingsLiveNote")
        navigation_layout.addWidget(live_note)
        settings_shell_layout.addWidget(navigation, 0)

        stack = QStackedWidget(settings_shell)
        stack.setObjectName("speedStreakSettingsPages")
        self.settings_stack = stack
        page_bodies: dict[str, QWidget] = {}
        page_layouts: dict[str, QVBoxLayout] = {}
        for page_key, page_title, page_description in SETTINGS_PAGES:
            body, body_layout = self._create_settings_page(
                stack,
                page_key,
                page_title,
                page_description,
            )
            page_bodies[page_key] = body
            page_layouts[page_key] = body_layout

        gameplay_body = page_bodies["gameplay"]
        gameplay_layout = page_layouts["gameplay"]
        self._mode_section, mode_layout = self._build_section_card(
            gameplay_body, "Gameplay mode", "timers", collapsible=False, description="")
        self._mode_layout = mode_layout
        gameplay_layout.addWidget(self._mode_section)
        self.developer_testing_section = self._build_developer_testing_section(gameplay_body)
        self.developer_testing_section.setVisible(bool(getattr(self.controller, "developer_mode_enabled", False)))
        if self.controller.lab.authorized:
            lab_button = QPushButton("Suggestion Lab…", gameplay_body)
            lab_button.clicked.connect(lambda: self.controller.open_suggestion_lab(self))
            gameplay_layout.addWidget(lab_button)
        gameplay_layout.addWidget(self.developer_testing_section)
        gameplay_layout.addWidget(self._build_gameplay_section(gameplay_body))
        gameplay_layout.addWidget(self._build_focus_section(gameplay_body))
        gameplay_layout.addWidget(self._build_scoreboard_section(gameplay_body))
        gameplay_layout.addWidget(self._build_flags_section(gameplay_body))
        controls, buttons = self._build_section_card(gameplay_body, "Review controls", "timers", expanded=False, description="")
        self._review_option(controls, buttons, "touch", "Show pause and flag buttons",
                            "Use filled buttons on the card for Pause, Time Drain and Review Later.")
        if self.controller.lab.authorized:
            setup = QPushButton("Review Later deck moves · Open Lab…", controls)
            setup.clicked.connect(lambda: self.controller.open_suggestion_lab(self, "move_flag"))
            buttons.addWidget(setup)
        gameplay_layout.addWidget(controls)
        gameplay_layout.addStretch(1)

        timers_body = page_bodies["timers"]
        page_layouts["timers"].addWidget(self._build_timers_section(timers_body))
        page_layouts["timers"].addStretch(1)

        visuals_body = page_bodies["visuals"]
        page_layouts["visuals"].addWidget(self._build_timer_appearance_section(visuals_body))
        page_layouts["visuals"].addWidget(self._build_display_style_section(visuals_body))
        pane, layout = self._build_section_card(visuals_body, "Pane and colors", "timers", expanded=False, description="")
        self._review_option(pane, layout, "width", "Drag to resize the inline pane",
                            "Drag the visible edge facing the card or the gap beside it. Double-click the divider to reset width and zoom.")
        self._review_option(pane, layout, "single_color", "One color for every rating",
                            "Use a single color for earned pieces. Individual rating colors stay saved.")
        self.single_color_button = QPushButton(pane)
        self.single_color_button.clicked.connect(self._pick_single_color)
        layout.addWidget(self.single_color_button)
        page_layouts["visuals"].addWidget(pane)
        page_layouts["visuals"].addWidget(self._build_performance_section(visuals_body))
        page_layouts["visuals"].addWidget(self._build_appearance_section(visuals_body))
        page_layouts["visuals"].addStretch(1)

        feedback_body = page_bodies["feedback"]
        page_layouts["feedback"].addWidget(self._build_feedback_section(feedback_body))
        page_layouts["feedback"].addStretch(1)

        shortcuts_body = page_bodies["shortcuts"]
        page_layouts["shortcuts"].addWidget(self._build_shortcuts_section(shortcuts_body))
        page_layouts["shortcuts"].addStretch(1)

        tools_body = page_bodies["tools"]
        page_layouts["tools"].addWidget(self._build_actions_section(tools_body))
        page_layouts["tools"].addStretch(1)

        settings_shell_layout.addWidget(stack, 1)
        card_layout.addWidget(settings_shell, 1)
        self._select_settings_page("gameplay")

        self.error_label = QLabel("", card)
        self.error_label.setObjectName("errorLabel")
        self.error_label.setWordWrap(True)
        card_layout.addWidget(self.error_label)

        self.developer_status_label = QLabel("", card)
        self.developer_status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.developer_status_label.setStyleSheet(
            """
            color: #f4f7ff;
            background: #304468;
            border: 1px solid #5977a8;
            border-radius: 10px;
            padding: 8px 12px;
            font-size: 12px;
            font-weight: 800;
            """
        )
        palette = self.palette()
        palette.setColor(QPalette.ColorRole.Window, QColor("#0d1117"))
        palette.setColor(QPalette.ColorRole.WindowText, QColor("#edf1fb"))
        palette.setColor(QPalette.ColorRole.Base, QColor("#0c111a"))
        palette.setColor(QPalette.ColorRole.AlternateBase, QColor("#11161f"))
        palette.setColor(QPalette.ColorRole.Text, QColor("#edf1fb"))
        palette.setColor(QPalette.ColorRole.Button, QColor("#212836"))
        palette.setColor(QPalette.ColorRole.ButtonText, QColor("#edf1fb"))
        palette.setColor(QPalette.ColorRole.Highlight, QColor("#4a76cf"))
        palette.setColor(QPalette.ColorRole.HighlightedText, QColor("#f7f9ff"))
        palette.setColor(QPalette.ColorRole.PlaceholderText, QColor("#78859b"))
        palette.setColor(QPalette.ColorGroup.Disabled, QPalette.ColorRole.WindowText, QColor("#687387"))
        palette.setColor(QPalette.ColorGroup.Disabled, QPalette.ColorRole.Text, QColor("#687387"))
        palette.setColor(QPalette.ColorGroup.Disabled, QPalette.ColorRole.ButtonText, QColor("#687387"))
        self.setPalette(palette)
        self.developer_status_label.hide()
        card_layout.addWidget(self.developer_status_label)

        self.developer_toggle_shortcut = QShortcut(QKeySequence("Ctrl+Shift+W"), self)
        # Keep the hidden developer toggle reliable regardless of which
        # settings page or editor currently owns focus. WindowShortcut also
        # avoids relying on the nested stacked-page ancestry introduced in
        # v1.35.
        self.developer_toggle_shortcut.setContext(Qt.ShortcutContext.WindowShortcut)
        self.developer_toggle_shortcut.setAutoRepeat(False)
        self.developer_toggle_shortcut.activated.connect(self._toggle_developer_preferences)
        self.developer_toggle_shortcut.activatedAmbiguously.connect(self._toggle_developer_preferences)

        # Watch mouse events at the application level so the hidden hold
        # gesture works over every child control in the settings window.
        # Observe only this dialog's own widget tree. Installing the reusable
        # dialog on QApplication would leave a hidden QWidget participating in
        # every Anki event and, more importantly, in Qt's application teardown.
        self._install_developer_hold_filters()

        outer.addWidget(card, 1)
        self.sync_from_state()

        self.setMinimumSize(760, 700)
        if mw is not None:
            self.resize(min(860, max(780, int(mw.width() * 0.58))), min(860, max(720, int(mw.height() * 0.82))))
        else:
            self.resize(820, 780)

    def closeEvent(self, event: Any) -> None:
        # WA_DeleteOnClose is intentionally disabled so the next Settings
        # open reuses this widget tree instead of rebuilding every section.
        self._flush_audio_volume_persist()
        self._cancel_developer_hold()
        super().closeEvent(event)

    def _install_developer_hold_filters(self) -> None:
        self._remove_developer_hold_filters()
        targets = [self, *self.findChildren(QWidget)]
        for target in targets:
            self._add_developer_hold_filter_target(target)

    def _add_developer_hold_filter_target(self, target: QWidget) -> None:
        if target in self._developer_hold_filter_targets:
            return
        try:
            target.installEventFilter(self)
        except RuntimeError:
            return
        self._developer_hold_filter_targets.append(target)

    def _remove_developer_hold_filters(self) -> None:
        for target in self._developer_hold_filter_targets:
            try:
                target.removeEventFilter(self)
            except RuntimeError:
                # A dynamically rebuilt settings control may already have
                # been deleted by Qt.
                pass
        self._developer_hold_filter_targets.clear()

    def prepare_for_shutdown(self) -> None:
        """Detach event observers before Qt begins destroying Anki widgets."""
        self._cancel_developer_hold()
        self._remove_developer_hold_filters()

    def eventFilter(self, watched: Any, event: Any) -> bool:
        event_type = event.type()
        if event_type == QEvent.Type.ChildAdded:
            # Some settings rows are rebuilt after the initial widget tree.
            # Enroll those children locally as they appear without observing
            # unrelated Anki widgets through QApplication.
            child = getattr(event, "child", lambda: None)()
            if isinstance(child, QWidget):
                self._add_developer_hold_filter_target(child)
                for descendant in child.findChildren(QWidget):
                    self._add_developer_hold_filter_target(descendant)
        elif event_type == QEvent.Type.MouseButtonPress:
            is_settings_widget = isinstance(watched, QWidget) and (
                watched is self or self.isAncestorOf(watched)
            )
            if is_settings_widget and event.button() == Qt.MouseButton.LeftButton:
                self._developer_hold_active = True
                self.developer_hold_timer.start()
        elif (
            event_type == QEvent.Type.MouseButtonRelease
            and self._developer_hold_active
            and event.button() == Qt.MouseButton.LeftButton
        ):
            self._cancel_developer_hold()
        elif watched is self and event_type in (
            QEvent.Type.Hide,
            QEvent.Type.Close,
            QEvent.Type.WindowDeactivate,
        ):
            self._cancel_developer_hold()
        return super().eventFilter(watched, event)

    def _cancel_developer_hold(self) -> None:
        self._developer_hold_active = False
        self.developer_hold_timer.stop()

    def _complete_developer_hold(self) -> None:
        if not self._developer_hold_active:
            return
        self._developer_hold_active = False
        if not self.isVisible():
            return
        if not (QApplication.mouseButtons() & Qt.MouseButton.LeftButton):
            return
        self._set_developer_preferences(True)

    def keyPressEvent(self, event: Any) -> None:
        if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            # QDialog treats Enter as an implicit accept action. Settings save
            # live, so Enter should never dismiss the entire window.
            event.accept()
            return
        super().keyPressEvent(event)

    def _create_settings_page(
        self,
        stack: QStackedWidget,
        page_key: str,
        title: str,
        description: str,
    ) -> tuple[QWidget, QVBoxLayout]:
        scroll = QScrollArea(stack)
        scroll.setObjectName(f"speedStreakSettingsPage_{page_key}")
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.viewport().setAutoFillBackground(False)

        body = QWidget(scroll)
        body.setAutoFillBackground(False)
        body_layout = QVBoxLayout(body)
        body_layout.setContentsMargins(2, 2, 8, 2)
        body_layout.setSpacing(12)

        page_header = ModernSurface("row", body)
        page_header.setObjectName(f"speedStreakSettingsPageHeader_{page_key}")
        header_layout = QVBoxLayout(page_header)
        header_layout.setContentsMargins(14, 12, 14, 12)
        header_layout.setSpacing(4)
        page_title = QLabel(title, page_header)
        page_title.setObjectName("speedStreakSettingsPageTitle")
        page_description = QLabel(description, page_header)
        page_description.setObjectName("speedStreakSettingsPageDescription")
        page_description.setWordWrap(True)
        header_layout.addWidget(page_title)
        header_layout.addWidget(page_description)
        body_layout.addWidget(page_header)

        scroll.setWidget(body)
        page_index = stack.addWidget(scroll)
        self.settings_page_scrolls[page_key] = scroll
        self.settings_page_indices[page_key] = page_index
        return body, body_layout

    def _select_settings_page(self, page_key: str) -> None:
        normalized = str(page_key or "gameplay")
        if normalized not in self.settings_page_indices:
            normalized = "gameplay"
        if self.settings_stack is None:
            return
        self.current_settings_page = normalized
        self.settings_stack.setCurrentIndex(self.settings_page_indices[normalized])
        self.settings_scroll = self.settings_page_scrolls.get(normalized)
        for key, button in self.settings_nav_buttons.items():
            selected = key == normalized
            button.blockSignals(True)
            try:
                button.setChecked(selected)
                button.setProperty("current", "true" if selected else "false")
                button.setProperty("themeTop", "#456fae" if selected else "")
                button.setProperty("themeBottom", "#304f82" if selected else "")
            finally:
                button.blockSignals(False)
            button.update()
        if self.settings_scroll is not None:
            self.settings_scroll.setFocus(Qt.FocusReason.OtherFocusReason)

    def _build_section_card(
        self,
        parent: QWidget,
        title: str,
        accent: str,
        *,
        collapsible: bool = True,
        expanded: bool = False,
        description: str | None = None,
    ) -> tuple[QFrame, QVBoxLayout]:
        frame = ModernSurface("section", parent, accent=accent)
        frame.setProperty("class", "sectionCard")
        frame.setProperty("accent", accent)
        frame.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        frame.setObjectName(f"speedStreakSectionCard_{accent}")
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(0)
        self._apply_section_card_style(frame, accent)
        title_color = SECTION_STYLE_TOKENS.get(accent, SECTION_STYLE_TOKENS["appearance"])["title_color"]
        if collapsible:
            heading_button = ModernSectionToggle(frame, accent=accent)
            heading_button.setProperty("class", "sectionToggle")
            heading_button.setText(title)
            heading_button.setChecked(bool(expanded))
            heading_button.setArrowType(Qt.ArrowType.DownArrow if expanded else Qt.ArrowType.RightArrow)
            heading_button.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
            heading_button.setFocusPolicy(Qt.FocusPolicy.NoFocus)
            layout.addWidget(heading_button)
        else:
            heading = QLabel(title, frame)
            heading.setProperty("class", "sectionTitle")
            heading_palette = heading.palette()
            heading_palette.setColor(QPalette.ColorRole.WindowText, QColor(title_color))
            heading.setPalette(heading_palette)
            layout.addWidget(heading)
        content = QWidget(frame)
        content.setAutoFillBackground(False)
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(0, 10, 0, 0)
        content_layout.setSpacing(12)
        section_description = SECTION_DESCRIPTIONS.get(accent, "") if description is None else description
        if section_description:
            copy = QLabel(section_description, content)
            copy.setWordWrap(True)
            copy.setProperty("class", "sectionCopy")
            content_layout.addWidget(copy)
        content.setVisible(not collapsible or bool(expanded))
        layout.addWidget(content)
        if collapsible:
            heading_button.toggled.connect(
                lambda checked, button=heading_button, section_content=content: self._set_section_expanded(
                    button,
                    section_content,
                    checked,
                )
            )
        return frame, content_layout

    def _set_section_expanded(self, button: QToolButton, content: QWidget, expanded: bool) -> None:
        scroll_value = self._capture_settings_scroll_value()
        self.setUpdatesEnabled(False)
        try:
            button.setArrowType(Qt.ArrowType.DownArrow if expanded else Qt.ArrowType.RightArrow)
            content.setVisible(bool(expanded))
            parent_layout = content.parentWidget().layout() if content.parentWidget() is not None else None
            if parent_layout is not None:
                parent_layout.activate()
        finally:
            self._restore_settings_scroll_value(scroll_value)
            self.setUpdatesEnabled(True)
            self.update()
            self._restore_settings_scroll_value_later(scroll_value)

    def _set_widget_visible_atomic(self, widget: QWidget, visible: bool) -> None:
        scroll_value = self._capture_settings_scroll_value()
        self.setUpdatesEnabled(False)
        try:
            widget.setVisible(bool(visible))
            parent_layout = widget.parentWidget().layout() if widget.parentWidget() is not None else None
            if parent_layout is not None:
                parent_layout.activate()
        finally:
            self._restore_settings_scroll_value(scroll_value)
            self.setUpdatesEnabled(True)
            self.update()
            self._restore_settings_scroll_value_later(scroll_value)

    def _capture_settings_scroll_value(self) -> int | None:
        if self.settings_scroll is None:
            return None
        return int(self.settings_scroll.verticalScrollBar().value())

    def _restore_settings_scroll_value(self, value: int | None) -> None:
        if value is None or self.settings_scroll is None:
            return
        bar = self.settings_scroll.verticalScrollBar()
        bar.setValue(max(bar.minimum(), min(int(value), bar.maximum())))

    def _restore_settings_scroll_value_later(self, value: int | None) -> None:
        if value is None:
            return
        QTimer.singleShot(0, lambda saved=value: self._restore_settings_scroll_value(saved))

    def _build_feedback_panel(
        self,
        parent: QWidget,
        title: str,
        *,
        expanded: bool = False,
    ) -> tuple[QFrame, QVBoxLayout]:
        frame = ModernSurface("row", parent)
        frame.setProperty("class", "settingRow")
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(8)

        heading_button = ModernSectionToggle(
            frame,
            accent=str(getattr(parent, "surface_accent", "feedback") or "feedback"),
        )
        heading_button.setProperty("class", "sectionToggle")
        heading_button.setText(title)
        heading_button.setChecked(bool(expanded))
        heading_button.setArrowType(Qt.ArrowType.DownArrow if expanded else Qt.ArrowType.RightArrow)
        heading_button.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        heading_button.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        layout.addWidget(heading_button)

        content = QWidget(frame)
        content.setAutoFillBackground(False)
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(0, 6, 0, 0)
        content_layout.setSpacing(8)
        content.setVisible(bool(expanded))
        layout.addWidget(content)
        heading_button.toggled.connect(
            lambda checked, button=heading_button, section_content=content: self._set_section_expanded(
                button,
                section_content,
                checked,
            )
        )
        return frame, content_layout

    def _build_lazy_settings_panel(
        self,
        parent: QWidget,
        title: str,
        builder: Any,
        on_built: Any = None,
    ) -> QFrame:
        frame = ModernSurface("row", parent)
        frame.setProperty("class", "settingRow")
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(8)

        heading_button = ModernSectionToggle(
            frame,
            accent=str(getattr(parent, "surface_accent", "feedback") or "feedback"),
        )
        heading_button.setProperty("class", "sectionToggle")
        heading_button.setText(title)
        heading_button.setArrowType(Qt.ArrowType.RightArrow)
        heading_button.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        heading_button.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        layout.addWidget(heading_button)

        content = QWidget(frame)
        content.setAutoFillBackground(False)
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(0, 6, 0, 0)
        content_layout.setSpacing(8)
        content.setVisible(False)
        layout.addWidget(content)

        built = False

        def toggle(checked: bool) -> None:
            nonlocal built
            scroll_value = self._capture_settings_scroll_value()
            self.setUpdatesEnabled(False)
            try:
                if checked and not built:
                    builder(content, content_layout)
                    built = True
                    if callable(on_built):
                        on_built()
                heading_button.setArrowType(Qt.ArrowType.DownArrow if checked else Qt.ArrowType.RightArrow)
                content.setVisible(bool(checked))
                layout.activate()
            finally:
                self._restore_settings_scroll_value(scroll_value)
                self.setUpdatesEnabled(True)
                self.update()
                self._restore_settings_scroll_value_later(scroll_value)

        heading_button.toggled.connect(toggle)
        return frame

    def _apply_section_card_style(self, frame: QFrame, accent: str) -> None:
        # ModernSurface paints the entire section. Avoid per-widget
        # stylesheets, which previously broke descendant styling by scope.
        if isinstance(frame, ModernSurface):
            frame.surface_accent = str(accent or "appearance")
            frame.update()

    def _build_setting_row(
        self,
        parent: QWidget,
        label_text: str,
        help_text: str,
        control: QWidget,
        *,
        control_width: int = 176,
    ) -> QFrame:
        row = ModernSurface("row", parent)
        row.setProperty("class", "settingRow")
        layout = QVBoxLayout(row)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(8)

        copy = QVBoxLayout()
        copy.setSpacing(3)
        label = QLabel(label_text, row)
        label.setProperty("class", "fieldLabel")
        copy.addWidget(label)
        if help_text:
            help_label = QLabel(help_text, row)
            help_label.setWordWrap(True)
            help_label.setProperty("class", "helpText")
            copy.addWidget(help_label)
        layout.addLayout(copy)

        control.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        if control_width > 0:
            control.setMinimumWidth(control_width)
            control.setMaximumWidth(max(control_width, int(control_width * 1.2)))
        layout.addWidget(control, 0, Qt.AlignmentFlag.AlignLeft)
        return row

    def _build_toggle_block(self, parent: QWidget, checkbox: QWidget, help_text: str) -> QFrame:
        block = ModernSurface("toggle", parent)
        block.setProperty("class", "toggleBlock")
        layout = QVBoxLayout(block)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(4)
        layout.addWidget(checkbox)
        if help_text:
            help_label = QLabel(help_text, block)
            help_label.setWordWrap(True)
            help_label.setProperty("class", "helpText")
            layout.addWidget(help_label)
        return block

    def _build_button_group(self, parent: QWidget) -> tuple[QFrame, QGridLayout]:
        block = ModernSurface("button_group", parent)
        block.setProperty("class", "buttonRowGroup")
        layout = QGridLayout(block)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setHorizontalSpacing(8)
        layout.setVerticalSpacing(8)
        return block, layout

    def _build_inline_controls(self, parent: QWidget, *widgets: QWidget) -> QWidget:
        container = QWidget(parent)
        layout = QHBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)
        for index, widget in enumerate(widgets):
            stretch = 1 if index == 0 else 0
            layout.addWidget(widget, stretch)
        return container

    def _build_audio_controls(self, parent: QWidget, event_key: str, *widgets: QWidget) -> QWidget:
        container = QWidget(parent)
        layout = QVBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(7)
        layout.addWidget(self._build_inline_controls(container, *widgets))

        volume_row = QHBoxLayout()
        volume_row.setContentsMargins(0, 0, 0, 0)
        volume_row.setSpacing(8)
        title = QLabel("Volume", container)
        title.setProperty("class", "helpText")
        volume_row.addWidget(title)
        # Scrolling the settings page must not alter a cue's volume merely
        # because the pointer happens to pass over its slider. Clicking and
        # dragging remain available for deliberate adjustments.
        slider = ScrollSafeSlider(Qt.Orientation.Horizontal, container)
        slider.setRange(MIN_AUDIO_VOLUME_PERCENT, MAX_AUDIO_VOLUME_PERCENT)
        slider.setSingleStep(5)
        slider.setPageStep(10)
        slider.setValue(self._current_audio_volume_for_event(event_key))
        slider.setToolTip("100% is the midpoint. 200% is twice that output level.")
        value_label = QLabel("", container)
        value_label.setMinimumWidth(42)
        value_label.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        value_label.setProperty("class", "helpText")
        self.audio_volume_sliders[event_key] = slider
        self.audio_volume_labels[event_key] = value_label
        slider.valueChanged.connect(
            lambda value, key=event_key: self._on_audio_volume_changed(key, value)
        )
        slider.sliderReleased.connect(self._flush_audio_volume_persist)
        volume_row.addWidget(slider, 1)
        volume_row.addWidget(value_label)
        layout.addLayout(volume_row)
        self._refresh_audio_volume_label(event_key)
        return container

    def _build_developer_testing_section(self, parent: QWidget) -> QWidget:
        frame, layout = self._build_section_card(
            parent,
            "Developer Testing",
            "actions",
            collapsible=True, expanded=False,
        )
        self.test_streak_spin = ScrollSafeSpinBox(frame)
        self.test_streak_spin.setRange(0, 5000)
        self.test_streak_spin.setSingleStep(1)
        self.test_streak_spin.setSuffix(" satellites")
        self.test_streak_spin.setAlignment(Qt.AlignmentFlag.AlignRight)
        self.test_streak_spin.setMinimumWidth(160)
        apply_button = ModernButton("Apply Test Streak", frame)
        apply_button.setProperty("class", "secondaryAction")
        apply_button.clicked.connect(self.apply_test_streak)
        quick_buttons: list[ModernButton] = []
        for streak_value in (48, 248, 498):
            quick_button = ModernButton(str(streak_value), frame)
            quick_button.setProperty("class", "secondaryAction")
            quick_button.setToolTip(f"Set the test streak to {streak_value}")
            quick_button.setMinimumWidth(52)
            quick_button.clicked.connect(
                lambda _checked=False, value=streak_value: self.apply_test_streak_value(value)
            )
            quick_buttons.append(quick_button)
        controls = self._build_inline_controls(
            frame,
            self.test_streak_spin,
            apply_button,
            *quick_buttons,
        )
        layout.addWidget(
            self._build_setting_row(
                frame,
                "Current streak / satellite count",
                "Enter any count, or use 48, 248, and 498 to jump just below the major Fusion milestones.",
                controls,
                control_width=0,
            )
        )
        return frame

    def _configure_seconds_input(
        self,
        spin: ScrollSafeDoubleSpinBox,
        *,
        minimum: float,
    ) -> None:
        spin.setDecimals(1)
        spin.setRange(minimum, 999999.0)
        spin.setSingleStep(0.5)
        spin.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.NoButtons)
        spin.setAlignment(Qt.AlignmentFlag.AlignRight)
        spin.setMinimumWidth(112)
        spin.setMaximumWidth(112)
        spin.lineEdit().setMaxLength(8)

    def _build_text_size_input(self, parent: QWidget, spin: ScrollSafeSpinBox) -> QWidget:
        container = QWidget(parent)
        layout = QHBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)
        spin.setRange(50, 200)
        spin.setSingleStep(10)
        spin.setSuffix("%")
        spin.setValue(100)
        spin.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.NoButtons)
        spin.setAlignment(Qt.AlignmentFlag.AlignCenter)
        spin.setFixedWidth(80)
        minus = ModernButton("−", container)
        plus = ModernButton("+", container)
        for button, name in ((minus, "Decrease text size"), (plus, "Increase text size")):
            button.setFixedWidth(40)
            button.setAccessibleName(name)
            button.setToolTip(name)
        minus.clicked.connect(lambda _checked=False: spin.stepDown())
        plus.clicked.connect(lambda _checked=False: spin.stepUp())
        layout.addWidget(minus)
        layout.addWidget(spin)
        layout.addWidget(plus)
        spin.valueChanged.connect(self.persist_settings)
        return container

    def _build_seconds_input(
        self,
        parent: QWidget,
        spin: ScrollSafeDoubleSpinBox,
        *trailing_controls: QWidget,
    ) -> QWidget:
        container = QWidget(parent)
        layout = QHBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)
        layout.addWidget(spin, 0)
        unit = QLabel("seconds", container)
        unit.setProperty("class", "secondsUnit")
        setattr(spin, "_seconds_unit_label", unit)
        layout.addWidget(unit, 0)
        for control in trailing_controls:
            layout.addWidget(control, 0)
        layout.addStretch(1)
        return container

    def _build_gameplay_section(self, parent: QWidget) -> QWidget:
        return self._build_gameplay_panel(parent)

    def _build_scoreboard_section(self, parent: QWidget) -> QWidget:
        frame, layout = self._build_section_card(
            parent,
            "Streak Records",
            "stats",
            collapsible=True, expanded=False,
            description="Choose what appears above the game.",
        )
        self.scoreboard_section = frame

        self.scoreboard_layout_combo = ScrollSafeComboBox(frame)
        self.scoreboard_layout_combo.addItem("Off", SCOREBOARD_LAYOUT_OFF)
        self.scoreboard_layout_combo.addItem("Best only", SCOREBOARD_LAYOUT_BEST_ONLY)
        self.scoreboard_layout_combo.addItem("Streak strip", SCOREBOARD_LAYOUT_COMPACT)
        self.scoreboard_layout_combo.addItem("Five streaks", SCOREBOARD_LAYOUT_LADDER)
        self.scoreboard_layout_combo.currentIndexChanged.connect(self._on_scoreboard_setting_changed)
        layout.addWidget(
            self._build_setting_row(
                frame,
                "Review-window display",
                "Best Only is the default. Streak Strip also shows the live streak; Five Streaks adds a compact record list.",
                self.scoreboard_layout_combo,
                control_width=260,
            )
        )

        self.scoreboard_list_mode_combo = ScrollSafeComboBox(frame)
        self.scoreboard_list_mode_combo.addItem("All-time best", SCOREBOARD_LIST_BEST)
        self.scoreboard_list_mode_combo.addItem("All-time + recent 5", SCOREBOARD_LIST_RECENT)
        self.scoreboard_list_mode_combo.addItem("Today's best", SCOREBOARD_LIST_TODAY)
        self.scoreboard_list_mode_combo.currentIndexChanged.connect(self._on_scoreboard_setting_changed)
        list_row = self._build_setting_row(
            frame,
            "Comparison set",
            "Sets the streak to beat. All-time + recent 5 is available only with the Five Streaks display.",
            self.scoreboard_list_mode_combo,
            control_width=260,
        )
        layout.addWidget(list_row)

        self.scoreboard_order_combo = ScrollSafeComboBox(frame)
        self.scoreboard_order_combo.addItem("Highest first", SCOREBOARD_ORDER_RANKED)
        self.scoreboard_order_combo.addItem("Newest first", SCOREBOARD_ORDER_CHRONOLOGICAL)
        self.scoreboard_order_combo.currentIndexChanged.connect(self._on_scoreboard_setting_changed)
        order_row = self._build_setting_row(
            frame,
            "Row order",
            "Choose how the five rows are ordered.",
            self.scoreboard_order_combo,
            control_width=260,
        )
        layout.addWidget(order_row)
        self.scoreboard_detail_rows = [list_row, order_row]
        self.scoreboard_list_row = list_row
        self.scoreboard_order_row = order_row

        self.scoreboard_purity_combo = ScrollSafeComboBox(frame)
        self.scoreboard_purity_combo.addItem("All streaks", SCOREBOARD_PURITY_ALL)
        self.scoreboard_purity_combo.addItem("Pure streaks only", SCOREBOARD_PURITY_PURE)
        self.scoreboard_purity_combo.currentIndexChanged.connect(self._on_scoreboard_setting_changed)
        layout.addWidget(
            self._build_setting_row(
                frame,
                "Record qualification",
                "All streaks includes every completed run. Pure streaks excludes runs with pauses, Review departures, restart continuation, or undo.",
                self.scoreboard_purity_combo,
                control_width=260,
            )
        )

        self.scoreboard_show_best_label_check = QCheckBox("Show best streak title", frame)
        self.scoreboard_show_best_label_check.toggled.connect(self.persist_settings)
        layout.addWidget(self._build_toggle_block(
            frame,
            self.scoreboard_show_best_label_check,
            "Show or hide Today's Best / All-Time Best above the streak record number.",
        ))

        self.scoreboard_text_size_spin = ScrollSafeSpinBox(frame)
        layout.addWidget(self._build_setting_row(
            frame, "Streak record text size", "Scale all numbers and labels together. Default: 100%.",
            self._build_text_size_input(frame, self.scoreboard_text_size_spin), control_width=220,
        ))
        record_colors_button = ModernButton("Edit streak record colors", frame)
        record_colors_button.setProperty("class", "secondaryAction")
        record_colors_button.clicked.connect(
            lambda _checked=False: self.open_color_picker("streak_records")
        )
        layout.addWidget(
            self._build_setting_row(
                frame,
                "Record text colors",
                "Customize the record labels and streak numbers. Changes preview live in the side panel.",
                record_colors_button,
                control_width=260,
            )
        )

        self.scoreboard_celebration_check = QCheckBox("Celebrate a new record", frame)
        self.scoreboard_celebration_check.toggled.connect(self.persist_settings)
        layout.addWidget(
            self._build_toggle_block(
                frame,
                self.scoreboard_celebration_check,
                "Pop the record number and release colorful confetti when the live streak passes your saved best.",
            )
        )

        actions, actions_layout = self._build_button_group(frame)
        delete_best = ModernButton("Delete best streak", actions)
        delete_best.setProperty("class", "dangerAction")
        delete_best.clicked.connect(self.delete_best_run)
        reset_history = ModernButton("Reset streak records", actions)
        reset_history.setProperty("class", "dangerAction")
        reset_history.clicked.connect(self.reset_run_history)
        actions_layout.addWidget(delete_best, 0, 0)
        actions_layout.addWidget(reset_history, 0, 1)
        layout.addWidget(actions)

        self._sync_scoreboard_controls()
        return frame

    def _on_scoreboard_setting_changed(self, *_args: Any) -> None:
        self._sync_scoreboard_controls()
        if not self._syncing:
            self.persist_settings()

    def _sync_scoreboard_controls(self) -> None:
        layout_mode = (
            str(self.scoreboard_layout_combo.currentData() or SCOREBOARD_LAYOUT_BEST_ONLY)
            if self.scoreboard_layout_combo is not None
            else SCOREBOARD_LAYOUT_BEST_ONLY
        )
        self.scoreboard_list_row.setEnabled(layout_mode != SCOREBOARD_LAYOUT_OFF)
        self.scoreboard_order_row.setEnabled(layout_mode == SCOREBOARD_LAYOUT_LADDER)
        if self.scoreboard_list_mode_combo is None:
            return
        recent_index = self.scoreboard_list_mode_combo.findData(SCOREBOARD_LIST_RECENT)
        recent_available = layout_mode == SCOREBOARD_LAYOUT_LADDER
        if (
            not recent_available
            and self.scoreboard_list_mode_combo.currentData() == SCOREBOARD_LIST_RECENT
        ):
            best_index = self.scoreboard_list_mode_combo.findData(SCOREBOARD_LIST_BEST)
            self.scoreboard_list_mode_combo.blockSignals(True)
            try:
                self.scoreboard_list_mode_combo.setCurrentIndex(max(0, best_index))
            finally:
                self.scoreboard_list_mode_combo.blockSignals(False)
        if recent_index >= 0:
            view = self.scoreboard_list_mode_combo.view()
            set_row_hidden = getattr(view, "setRowHidden", None)
            if callable(set_row_hidden):
                set_row_hidden(recent_index, not recent_available)
            model_item = getattr(self.scoreboard_list_mode_combo.model(), "item", lambda _index: None)(
                recent_index
            )
            if model_item is not None:
                model_item.setEnabled(recent_available)

    def _build_timers_section(self, parent: QWidget) -> QWidget:
        frame = QWidget(parent)
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)
        self.timers_section = frame
        general_panel, general_layout = self._build_feedback_panel(frame, "General Timers", expanded=False)
        self.question_spin = ScrollSafeDoubleSpinBox(frame)
        self._configure_seconds_input(self.question_spin, minimum=1.0)
        self.question_spin.valueChanged.connect(self.persist_settings)
        self.answer_spin = ScrollSafeDoubleSpinBox(frame)
        self._configure_seconds_input(self.answer_spin, minimum=1.0)
        self.answer_spin.valueChanged.connect(self.persist_settings)

        general_layout.addWidget(
            self._build_setting_row(
                frame,
                "Question time",
                "How long you give yourself before a question is treated as too slow.",
                self._build_seconds_input(frame, self.question_spin),
                control_width=230,
            )
        )
        general_layout.addWidget(
            self._build_setting_row(
                frame,
                "Answer time",
                "How long the answer side stays on its timer once the card is revealed.",
                self._build_seconds_input(frame, self.answer_spin),
                control_width=230,
            )
        )
        self.free_first_card_on_review_entry_check = QCheckBox(
            "Free first card when entering Review",
            frame,
        )
        self.free_first_card_on_review_entry_check.toggled.connect(self.persist_settings)
        general_layout.addWidget(
            self._build_toggle_block(
                frame,
                self.free_first_card_on_review_entry_check,
                "Makes both sides of the first card untimed.",
            )
        )
        self.answer_timeout_breaks_streak_check = QCheckBox(
            "Answer timer can end streak",
            frame,
        )
        self.answer_timeout_breaks_streak_check.toggled.connect(self.persist_settings)
        general_layout.addWidget(
            self._build_toggle_block(
                frame,
                self.answer_timeout_breaks_streak_check,
                "When off, answer timeout still alerts you but preserves the streak.",
            )
        )
        self._review_option(frame, general_layout, "exit_reset", "Finish the run when leaving review",
                            "Save the run even when leaving a deck early. Returning starts a fresh streak.")
        self._review_option(frame, general_layout, "deck_finish", "Bank the streak on deck completion",
                            "Save the run when Anki runs out of cards. Leaving early follows the option above.")
        self.resume_run_after_restart_check = QCheckBox("Resume run after restarting Anki", frame)
        self.resume_run_after_restart_check.toggled.connect(self.persist_settings)
        general_layout.addWidget(
            self._build_toggle_block(
                frame,
                self.resume_run_after_restart_check,
                "Default: Off. Restores the active Speed Streak run, streak, score, and timer state after closing and reopening Anki.",
            )
        )
        build_answer_pause(self, frame, general_layout)
        layout.addWidget(general_panel)
        layout.addWidget(
            self._build_lazy_settings_panel(
                frame,
                "Special Timers",
                self._build_absolute_special_timers,
                self._sync_special_timer_rule_controls,
            )
        )

        sprint_section, sprint_layout = self._build_feedback_panel(frame, "Sprint Timer", expanded=False)
        self.sprint_timer_section = sprint_section
        layout.addWidget(sprint_section)
        sprint_content = sprint_layout.parentWidget()
        sprint_description = QLabel(
            "Track uninterrupted reviewing time and choose what appears in the compact side-panel display.",
            sprint_content,
        )
        sprint_description.setWordWrap(True)
        sprint_description.setProperty("class", "sectionCopy")
        sprint_layout.addWidget(sprint_description)
        self.sprint_time_enabled_check = QCheckBox("Show Sprint Time", sprint_content)
        self.sprint_time_enabled_check.toggled.connect(self.persist_settings)
        sprint_layout.addWidget(self._build_toggle_block(
            sprint_content,
            self.sprint_time_enabled_check,
            "Pauses, timeouts, Review departures, and opening Settings end the current sprint.",
        ))
        self.sprint_show_prior_check = QCheckBox("Show previous sprint time", sprint_content)
        self.sprint_show_prior_check.toggled.connect(self.persist_settings)
        sprint_layout.addWidget(self._build_toggle_block(
            sprint_content, self.sprint_show_prior_check,
            "Show the last completed sprint in blue between the live time and the record.",
        ))
        self.sprint_show_record_check = QCheckBox("Show comparison record", sprint_content)
        self.sprint_show_record_check.toggled.connect(self.persist_settings)
        sprint_layout.addWidget(self._build_toggle_block(
            sprint_content, self.sprint_show_record_check,
            "Show or hide the best sprint value beneath the live time.",
        ))
        self.sprint_record_mode_combo = ScrollSafeComboBox(sprint_content)
        self.sprint_record_mode_combo.addItem("Today's best", "today")
        self.sprint_record_mode_combo.addItem("All-time best", "all_time")
        self.sprint_record_mode_combo.currentIndexChanged.connect(self.persist_settings)
        sprint_layout.addWidget(self._build_setting_row(
            sprint_content, "Sprint record", "Choose the comparison value shown beneath the timer.",
            self.sprint_record_mode_combo, control_width=220,
        ))
        self.sprint_undo_rule_combo = ScrollSafeComboBox(sprint_content)
        self.sprint_undo_rule_combo.addItem("Undo allowed", True)
        self.sprint_undo_rule_combo.addItem("Undo resets sprint", False)
        self.sprint_undo_rule_combo.currentIndexChanged.connect(self.persist_settings)
        sprint_layout.addWidget(self._build_setting_row(
            sprint_content, "Undo rule", "The selected rule is stored with each sprint record.",
            self.sprint_undo_rule_combo, control_width=220,
        ))
        self.sprint_show_title_check = QCheckBox("Show Sprint Time title", sprint_content)
        self.sprint_show_title_check.toggled.connect(self.persist_settings)
        sprint_layout.addWidget(self._build_toggle_block(
            sprint_content, self.sprint_show_title_check, "Show or hide the label above the live time.",
        ))
        self.sprint_show_record_label_check = QCheckBox("Show record title", sprint_content)
        self.sprint_show_record_label_check.toggled.connect(self.persist_settings)
        sprint_layout.addWidget(self._build_toggle_block(
            sprint_content, self.sprint_show_record_label_check, "Show or hide the Today's Best / All-Time Best label.",
        ))
        self.sprint_text_size_spin = ScrollSafeSpinBox(sprint_content)
        sprint_layout.addWidget(self._build_setting_row(
            sprint_content, "Sprint Time text size", "Scale all numbers and labels together. Default: 100%.",
            self._build_text_size_input(sprint_content, self.sprint_text_size_spin), control_width=220,
        ))
        sprint_stats_button = ModernButton("View Sprint Stats", sprint_content)
        sprint_stats_button.setProperty("class", "secondaryAction")
        sprint_stats_button.clicked.connect(self.controller.open_sprint_stats_from_dialog)
        sprint_layout.addWidget(sprint_stats_button)
        build_timer_visuals_link(self, frame, layout)
        return frame

    def _build_gameplay_panel(self, parent: QWidget) -> QWidget:
        panel, layout = self._build_section_card(parent, "Boost Rules", "timers", expanded=False,
            description="Choose how you earn Boosts and how much time each one adds.")
        self.gameplay_panel = panel
        self.gameplay_mode_combo = ScrollSafeComboBox(panel)
        self.gameplay_mode_combo.addItem("Time Boost", GAMEPLAY_MODE_TIME_BOOST)
        self.gameplay_mode_combo.addItem("Classic Points", GAMEPLAY_MODE_LEGACY)
        self.gameplay_mode_combo.currentIndexChanged.connect(self._on_gameplay_mode_changed)
        self._mode_row = self._build_setting_row(
            panel, "Scoring", "Classic Points awards points and a streak multiplier. "
            "Time Boost earns extra seconds you can use before a timer expires.",
            self.gameplay_mode_combo, control_width=190)
        self._boost_layout = layout
        self._place_gameplay_choice()

        self.boost_seconds_spin = ScrollSafeDoubleSpinBox(panel)
        self._configure_seconds_input(self.boost_seconds_spin, minimum=0.5)
        self.boost_seconds_spin.setMaximum(120.0)
        self.boost_seconds_spin.valueChanged.connect(self.persist_settings)
        boost_time_row = self._build_setting_row(
            panel,
            "Time added per Boost",
            "Each press adds this much real time to the active question or answer timer.",
            self._build_seconds_input(panel, self.boost_seconds_spin),
            control_width=230,
        )
        layout.addWidget(boost_time_row)

        self.max_boost_charges_spin = ScrollSafeSpinBox(panel)
        self.max_boost_charges_spin.setRange(1, 20)
        self.max_boost_charges_spin.setSuffix(" Boosts")
        self.max_boost_charges_spin.valueChanged.connect(self.persist_settings)
        max_row = self._build_setting_row(
            panel,
            "Boost bank capacity",
            "Prevents unlimited stockpiling and keeps boosts as a deliberate resource.",
            self.max_boost_charges_spin,
        )
        layout.addWidget(max_row)

        self.starting_boost_charges_spin = ScrollSafeSpinBox(panel)
        self.starting_boost_charges_spin.setRange(0, 20)
        self.starting_boost_charges_spin.setSuffix(" Boosts")
        self.starting_boost_charges_spin.valueChanged.connect(self.persist_settings)
        starting_row = self._build_setting_row(
            panel,
            "Starting Boosts",
            "A new or manually reset run begins with this many Boosts, capped by the bank capacity.",
            self.starting_boost_charges_spin,
        )
        layout.addWidget(starting_row)

        self.cards_per_boost_charge_spin = ScrollSafeSpinBox(panel)
        self.cards_per_boost_charge_spin.setRange(1, 100)
        self.cards_per_boost_charge_spin.setSuffix(" cards")
        self.cards_per_boost_charge_spin.valueChanged.connect(self.persist_settings)
        earn_row = self._build_setting_row(
            panel,
            "Cards required to earn a Boost",
            "Selected ratings advance this meter; progress waits while the bank is full.",
            self.cards_per_boost_charge_spin,
        )
        layout.addWidget(earn_row)

        ratings_row = build_boost_ratings(self, panel, layout)
        self.time_boost_setting_rows = [boost_time_row, max_row, starting_row, earn_row, ratings_row]
        self._sync_gameplay_mode_controls()
        return panel

    def _build_focus_section(self, parent: QWidget) -> QWidget:
        focus_panel, focus_layout = self._build_section_card(parent, "Focus Rules", "timers", expanded=False,
            description="Choose restrictions for a focused review session.")
        self.no_pause_mode_check = QCheckBox("No Pause mode", focus_panel)
        self.no_pause_mode_check.toggled.connect(self.persist_settings)
        focus_layout.addWidget(
            self._build_toggle_block(
                focus_panel,
                self.no_pause_mode_check,
                "Blocks deliberate pause shortcuts during review. Safety pauses still protect the timer when Anki leaves Review or opens Settings.",
            )
        )

        self.no_undo_mode_check = QCheckBox("No Undo mode", focus_panel)
        self.no_undo_mode_check.toggled.connect(self.persist_settings)
        focus_layout.addWidget(
            self._build_toggle_block(
                focus_panel,
                self.no_undo_mode_check,
                "Clears Anki's undo history while reviewing so completed cards cannot be taken back. Turn this on only when you want a committed run.",
            )
        )

        self.show_focus_mode_toggles_check = QCheckBox("Show focus-mode toggles when off", focus_panel)
        self.show_focus_mode_toggles_check.toggled.connect(self.persist_settings)
        focus_layout.addWidget(
            self._build_toggle_block(
                focus_panel,
                self.show_focus_mode_toggles_check,
                "Includes inactive No Pause and No Undo controls in the row that expands below the Boost progress. Active controls are always included.",
            )
        )

        return focus_panel

    def _place_gameplay_choice(self):
        previous = self.controller.lab.active("previous_mode_layout")
        destination = self._boost_layout if previous else self._mode_layout
        if destination.indexOf(self._mode_row) < 0:
            destination.insertWidget(0, self._mode_row)
        self._mode_section.setVisible(not previous)

    def _on_gameplay_mode_changed(self, *_args: Any) -> None:
        self._sync_gameplay_mode_controls()
        if not self._syncing:
            self.persist_settings()

    def _current_gameplay_mode(self) -> str:
        if self.gameplay_mode_combo is None:
            return GAMEPLAY_MODE_TIME_BOOST
        value = str(self.gameplay_mode_combo.currentData() or GAMEPLAY_MODE_TIME_BOOST)
        return GAMEPLAY_MODE_TIME_BOOST if value == GAMEPLAY_MODE_TIME_BOOST else GAMEPLAY_MODE_LEGACY

    def _sync_gameplay_mode_controls(self) -> None:
        enabled = self._current_gameplay_mode() == GAMEPLAY_MODE_TIME_BOOST
        for row in self.time_boost_setting_rows:
            row.setEnabled(enabled)

    def _build_special_timing_controls(
        self,
        parent: QWidget,
        *,
        default_question_seconds: float,
        default_answer_seconds: float,
    ) -> tuple[QWidget, ScrollSafeComboBox, ScrollSafeDoubleSpinBox, ScrollSafeDoubleSpinBox]:
        mode_combo = ScrollSafeComboBox(parent)
        for value, label in SPECIAL_TIMING_MODE_OPTIONS:
            mode_combo.addItem(label, value)
        mode_combo.currentIndexChanged.connect(self.persist_settings)

        question_spin = ScrollSafeDoubleSpinBox(parent)
        self._configure_seconds_input(question_spin, minimum=0.0)
        question_spin.setSpecialValueText("None")
        question_spin.setValue(default_question_seconds)
        question_spin.valueChanged.connect(self.persist_settings)

        answer_spin = ScrollSafeDoubleSpinBox(parent)
        self._configure_seconds_input(answer_spin, minimum=0.0)
        answer_spin.setSpecialValueText("None")
        answer_spin.setValue(default_answer_seconds)
        answer_spin.valueChanged.connect(self.persist_settings)

        mode_combo.currentIndexChanged.connect(
            lambda _index=0, combo=mode_combo, question=question_spin, answer=answer_spin: self._sync_special_timing_mode_controls(
                combo,
                question,
                answer,
            )
        )
        controls = self._build_inline_controls(parent, mode_combo)
        return controls, mode_combo, question_spin, answer_spin

    def _sync_special_timing_mode_controls(
        self,
        mode_combo: ScrollSafeComboBox,
        question_spin: ScrollSafeDoubleSpinBox,
        answer_spin: ScrollSafeDoubleSpinBox,
    ) -> None:
        extra_time_enabled = str(mode_combo.currentData() or TIMER_POLICY_NORMAL) == TIMER_POLICY_EXTRA_TIME
        question_spin.setEnabled(extra_time_enabled)
        answer_spin.setEnabled(extra_time_enabled)

    def _build_special_timing_card_panel(
        self,
        parent: QWidget,
        layout: QVBoxLayout,
        *,
        card_type: str,
        help_text: str,
        default_question_seconds: float,
        default_answer_seconds: float,
    ) -> None:
        controls, mode_combo, question_spin, answer_spin = self._build_special_timing_controls(
            parent,
            default_question_seconds=default_question_seconds,
            default_answer_seconds=default_answer_seconds,
        )
        if card_type == "anking":
            self.special_timing_anking_mode_combo = mode_combo
            self.special_timing_anking_question_spin = question_spin
            self.special_timing_anking_answer_spin = answer_spin
        elif card_type == "typed":
            self.special_timing_typed_mode_combo = mode_combo
            self.special_timing_typed_question_spin = question_spin
            self.special_timing_typed_answer_spin = answer_spin
        else:
            self.special_timing_tag_input = QLineEdit(parent)
            self.special_timing_tag_input.setPlaceholderText("speedstreak::extended_time")
            self.special_timing_tag_input.editingFinished.connect(self.persist_settings)
            self.special_timing_tag_mode_combo = mode_combo
            self.special_timing_tag_question_spin = question_spin
            self.special_timing_tag_answer_spin = answer_spin
            layout.addWidget(
                self._build_setting_row(
                    parent,
                    "Exact tag",
                    "Only cards carrying this exact Anki tag use this timing rule.",
                    self.special_timing_tag_input,
                    control_width=300,
                )
            )

        layout.addWidget(
            self._build_setting_row(
                parent,
                "Timing behavior",
                help_text,
                controls,
                control_width=230,
            )
        )
        layout.addWidget(
            self._build_setting_row(
                parent,
                "Extra question time",
                "Additional time before revealing the answer. None means no extra time is added to this phase.",
                question_spin,
                control_width=148,
            )
        )
        layout.addWidget(
            self._build_setting_row(
                parent,
                "Extra answer time",
                "Additional time after revealing the answer. None means no extra time is added to this phase.",
                answer_spin,
                control_width=148,
            )
        )
        self._sync_special_timing_mode_controls(mode_combo, question_spin, answer_spin)

    def _build_special_timing_section(self, parent: QWidget) -> QWidget:
        frame, layout = self._build_section_card(parent, "Special Card Timing", "timers")
        intro = QLabel(
            "Optional per-card timing exceptions. Off keeps the normal Speed Streak timer; Extra time adds seconds to the detected card; No timeout leaves the detected card untimed.",
            frame,
        )
        intro.setWordWrap(True)
        intro.setProperty("class", "helpText")
        layout.addWidget(intro)

        layout.addWidget(
            self._build_lazy_settings_panel(
                frame,
                "AnKing one-by-one",
                lambda panel, panel_layout: self._build_special_timing_card_panel(
                    panel,
                    panel_layout,
                    card_type="anking",
                    help_text="Detects cards only when the 'One by one' field has content. Extra answer time is usually the useful choice.",
                    default_question_seconds=0,
                    default_answer_seconds=15,
                ),
            )
        )
        layout.addWidget(
            self._build_lazy_settings_panel(
                frame,
                "Typed-answer cards",
                lambda panel, panel_layout: self._build_special_timing_card_panel(
                    panel,
                    panel_layout,
                    card_type="typed",
                    help_text="Detects standard Anki templates containing {{type:...}}. Extra question time is usually the useful choice.",
                    default_question_seconds=15,
                    default_answer_seconds=0,
                ),
            )
        )
        layout.addWidget(
            self._build_lazy_settings_panel(
                frame,
                "Custom tag",
                lambda panel, panel_layout: self._build_special_timing_card_panel(
                    panel,
                    panel_layout,
                    card_type="tag",
                    help_text="Use this for custom card types Speed Streak cannot safely auto-detect. Both phases receive 15 seconds by default.",
                    default_question_seconds=15,
                    default_answer_seconds=15,
                ),
            )
        )
        return frame

    def _build_absolute_special_timers(self, parent: QWidget, layout: QVBoxLayout) -> None:
        intro = QLabel(
            "Set exact timers for recognized card types. When several rules match, the longest time wins for each phase; Untimed overrides a timed value for that phase.",
            parent,
        )
        intro.setWordWrap(True)
        intro.setProperty("class", "helpText")
        layout.addWidget(intro)
        layout.addWidget(
            self._build_absolute_timer_rule_panel(
                parent,
                "anking_one_by_one",
                "AnKing one-by-one cards",
                "Matches only cards whose 'One by one' field contains content.",
            )
        )
        layout.addWidget(
            self._build_absolute_timer_rule_panel(
                parent,
                "typed_answer",
                "Typed-answer cards",
                "Matches standard Anki card templates containing {{type:...}}.",
            )
        )
        layout.addWidget(
            self._build_absolute_timer_rule_panel(
                parent,
                "time_drain_flag",
                "Time Drain flag timer",
                "Uses exact timers instead of the normal Time Drain warning and review-last behavior for cards carrying the selected Time Drain flag.",
            )
        )

        # The toggle block already provides the visual grouping. Keeping this
        # parent transparent avoids a redundant second rectangle around it.
        note_types_panel = QWidget(parent)
        note_types_panel.setAutoFillBackground(False)
        note_types_panel_layout = QVBoxLayout(note_types_panel)
        note_types_panel_layout.setContentsMargins(0, 0, 0, 0)
        note_types_panel_layout.setSpacing(8)
        self.special_timer_note_types_enabled_check = QCheckBox("Enable Note Type-Specific Timers", note_types_panel)
        note_types_panel_layout.addWidget(
            self._build_toggle_block(
                note_types_panel,
                self.special_timer_note_types_enabled_check,
                "Apply exact question and answer timers to selected Anki note types. Each rule can include multiple note types.",
            )
        )
        note_types_content = QWidget(note_types_panel)
        note_types_layout = QVBoxLayout(note_types_content)
        note_types_layout.setContentsMargins(24, 0, 0, 0)
        note_types_layout.setSpacing(8)
        note_types_panel_layout.addWidget(note_types_content)
        self.special_timer_note_types_content = note_types_content
        self.special_timer_note_types_layout = note_types_layout
        add_note_type_button = ModernButton("Add Note Type Rule", note_types_panel)
        add_note_type_button.setProperty("class", "primaryAction")
        add_note_type_button.clicked.connect(self._add_special_timer_note_type_rule)
        note_types_layout.addWidget(add_note_type_button)
        self.special_timer_note_types_enabled_check.toggled.connect(
            lambda checked, content=note_types_content: self._set_widget_visible_atomic(content, checked)
        )
        self.special_timer_note_types_enabled_check.toggled.connect(self.persist_settings)
        note_types_content.setVisible(False)
        layout.addWidget(note_types_panel)

        self.deck_timer_editor = DeckTimerEditor(self, parent)
        layout.addWidget(self.deck_timer_editor)

        tags_panel = QWidget(parent)
        tags_panel.setAutoFillBackground(False)
        tags_panel_layout = QVBoxLayout(tags_panel)
        tags_panel_layout.setContentsMargins(0, 0, 0, 0)
        tags_panel_layout.setSpacing(8)
        self.special_timer_tags_enabled_check = QCheckBox("Enable Tag-Specific Timers", tags_panel)
        tags_panel_layout.addWidget(
            self._build_toggle_block(
                tags_panel,
                self.special_timer_tags_enabled_check,
                "Apply exact question and answer timers to cards carrying configured Anki tags.",
            )
        )
        tags_content = QWidget(tags_panel)
        tags_layout = QVBoxLayout(tags_content)
        tags_layout.setContentsMargins(24, 0, 0, 0)
        tags_layout.setSpacing(8)
        tags_panel_layout.addWidget(tags_content)
        self.special_timer_tags_content = tags_content
        self.special_timer_tags_layout = tags_layout
        add_button = ModernButton("Add Tag Rule", tags_panel)
        add_button.setProperty("class", "primaryAction")
        add_button.clicked.connect(self._add_special_timer_tag_rule)
        tags_layout.addWidget(add_button)
        self.special_timer_tags_enabled_check.toggled.connect(
            lambda checked, content=tags_content: self._set_widget_visible_atomic(content, checked)
        )
        self.special_timer_tags_enabled_check.toggled.connect(self.persist_settings)
        tags_content.setVisible(False)
        layout.addWidget(tags_panel)

    def _build_absolute_timer_rule_panel(
        self,
        parent: QWidget,
        rule_key: str,
        title: str,
        help_text: str,
        *,
        tag: str = "",
        note_types: list[str] | None = None,
    ) -> QWidget:
        # Each rule begins with a painted toggle block, so the rule container
        # itself stays transparent instead of drawing a larger duplicate box.
        panel = QWidget(parent)
        panel.setAutoFillBackground(False)
        panel_layout = QVBoxLayout(panel)
        panel_layout.setContentsMargins(0, 0, 0, 0)
        panel_layout.setSpacing(8)

        enabled = QCheckBox(f"Enable {title}", panel)
        panel_layout.addWidget(self._build_toggle_block(panel, enabled, help_text))

        controls: dict[str, Any] = {"enabled": enabled}
        if rule_key == "tag":
            tag_input = QLineEdit(panel)
            tag_input.setPlaceholderText("speedstreak::long-card")
            tag_input.setText(tag)
            save_tag_button = ModernButton("Save Tag", panel)
            save_tag_button.setProperty("class", "secondaryAction")
            save_tag_button.setAutoDefault(False)
            tag_status = QLabel("Saved", panel)
            tag_status.setProperty("class", "helpText")
            tag_editor = QWidget(panel)
            tag_editor_layout = QHBoxLayout(tag_editor)
            tag_editor_layout.setContentsMargins(0, 0, 0, 0)
            tag_editor_layout.setSpacing(8)
            tag_editor_layout.addWidget(tag_input, 1)
            tag_editor_layout.addWidget(save_tag_button, 0)
            tag_editor_layout.addWidget(tag_status, 0)
            controls["tag"] = tag_input
            controls["saved_tag"] = str(tag or "").strip()
            controls["tag_status"] = tag_status
            save_tag_button.clicked.connect(lambda _=False, item=controls: self._save_special_timer_tag_rule(item))
            tag_input.returnPressed.connect(lambda item=controls: self._save_special_timer_tag_rule(item))
            tag_input.textChanged.connect(lambda _text, item=controls: self._mark_special_timer_tag_dirty(item))
            panel_layout.addWidget(
                self._build_setting_row(
                    panel,
                    "Exact tag",
                    "Matches this complete Anki tag only. Edit freely, then save once to apply the change.",
                    tag_editor,
                    control_width=430,
                )
            )
        elif rule_key == "note_type":
            controls["note_types"] = list(note_types or [])
            selection_summary = QLabel("", panel)
            selection_summary.setWordWrap(True)
            selection_summary.setProperty("class", "helpText")
            choose_button = ModernButton("Choose Note Types...", panel)
            choose_button.setProperty("class", "secondaryAction")
            choose_button.setAutoDefault(False)
            controls["note_types_summary"] = selection_summary
            choose_button.clicked.connect(lambda _=False, item=controls: self._choose_note_types_for_rule(item))
            selector = QWidget(panel)
            selector_layout = QVBoxLayout(selector)
            selector_layout.setContentsMargins(0, 0, 0, 0)
            selector_layout.setSpacing(6)
            selector_layout.addWidget(choose_button, 0, Qt.AlignmentFlag.AlignLeft)
            selector_layout.addWidget(selection_summary)
            panel_layout.addWidget(
                self._build_setting_row(
                    panel,
                    "Note types",
                    "Search and select one or more note types that should share this rule.",
                    selector,
                    control_width=430,
                )
            )
            self._update_note_type_rule_summary(controls)

        question_spin = ScrollSafeDoubleSpinBox(panel)
        self._configure_seconds_input(question_spin, minimum=0.1)
        question_spin.valueChanged.connect(self.persist_settings)
        question_untimed = QCheckBox("Question untimed", panel)
        question_untimed.toggled.connect(
            lambda checked, spin=question_spin: self._on_special_phase_untimed_toggled(spin, checked)
        )
        question_untimed.toggled.connect(self.persist_settings)
        phase_controls = QWidget(panel)
        phase_layout = QVBoxLayout(phase_controls)
        phase_layout.setContentsMargins(24, 0, 0, 0)
        phase_layout.setSpacing(8)
        question_label = "Question time"
        question_help = "Exact timer for the question phase."
        answer_label = "Answer time"
        answer_help = "Exact timer for the answer phase."
        question_untimed_label = "Question untimed"
        answer_untimed_label = "Answer untimed"
        if rule_key == "anking_one_by_one":
            notice = ModernSurface("notice", phase_controls)
            notice.setProperty("class", "timerNotice")
            notice_layout = QVBoxLayout(notice)
            notice_layout.setContentsMargins(12, 10, 12, 10)
            notice_layout.setSpacing(4)
            notice_title = QLabel("Some AnKing templates skip the first phase", notice)
            notice_title.setProperty("class", "timerNoticeTitle")
            notice_body = QLabel(
                "If the card automatically opens one-by-one mode, you may only notice the 'While revealing items' timer. Other AnKing templates wait on the first phase, so both settings remain available.",
                notice,
            )
            notice_body.setWordWrap(True)
            notice_body.setProperty("class", "timerNoticeBody")
            notice_layout.addWidget(notice_title)
            notice_layout.addWidget(notice_body)
            phase_layout.addWidget(notice)
            question_label = "Before one-by-one starts"
            question_help = "Time available before the card enters its one-by-one revealing view."
            answer_label = "While revealing items"
            answer_help = "Time available while revealing the hidden clozes one at a time."
            question_untimed_label = "Before one-by-one is untimed"
            answer_untimed_label = "Revealing items is untimed"
            question_untimed.setText(question_untimed_label)
        phase_layout.addWidget(
            self._build_setting_row(
                phase_controls,
                question_label,
                question_help,
                self._build_seconds_input(phase_controls, question_spin, question_untimed),
                control_width=400,
            )
        )

        answer_spin = ScrollSafeDoubleSpinBox(panel)
        self._configure_seconds_input(answer_spin, minimum=0.1)
        answer_spin.valueChanged.connect(self.persist_settings)
        answer_untimed = QCheckBox("Answer untimed", panel)
        answer_untimed.toggled.connect(
            lambda checked, spin=answer_spin: self._on_special_phase_untimed_toggled(spin, checked)
        )
        answer_untimed.toggled.connect(self.persist_settings)
        answer_untimed.setText(answer_untimed_label)
        phase_layout.addWidget(
            self._build_setting_row(
                phase_controls,
                answer_label,
                answer_help,
                self._build_seconds_input(phase_controls, answer_spin, answer_untimed),
                control_width=400,
            )
        )
        panel_layout.addWidget(phase_controls)
        controls.update({
            "question_spin": question_spin,
            "question_untimed": question_untimed,
            "answer_spin": answer_spin,
            "answer_untimed": answer_untimed,
            "phase_controls": phase_controls,
            "panel": panel,
        })
        enabled.toggled.connect(
            lambda checked, content=phase_controls: self._set_widget_visible_atomic(content, checked)
        )
        if rule_key == "time_drain_flag":
            enabled.toggled.connect(self._sync_time_drain_override_dependencies)
        enabled.toggled.connect(self.persist_settings)
        phase_controls.setVisible(False)
        if rule_key in {"tag", "note_type"}:
            remove_label = "Remove Tag Rule" if rule_key == "tag" else "Remove Note Type Rule"
            remove_button = ModernButton("Remove Tag Rule", panel)
            remove_button.setText(remove_label)
            remove_button.setProperty("class", "dangerAction")
            if rule_key == "tag":
                remove_button.clicked.connect(lambda _=False, item=controls: self._remove_special_timer_tag_rule(item))
            else:
                remove_button.clicked.connect(lambda _=False, item=controls: self._remove_special_timer_note_type_rule(item))
            panel_layout.addWidget(remove_button)
            if rule_key == "tag":
                self.special_timer_tag_controls.append(controls)
            else:
                self.special_timer_note_type_controls.append(controls)
        else:
            self.special_timer_rule_controls[rule_key] = controls
        return panel

    def _on_special_phase_untimed_toggled(self, spin: ScrollSafeDoubleSpinBox, checked: bool) -> None:
        spin.setEnabled(not checked)
        unit = getattr(spin, "_seconds_unit_label", None)
        if isinstance(unit, QLabel):
            unit.setEnabled(not checked)

    def _available_note_type_names(self, selected_names: list[str] | None = None) -> list[str]:
        names: list[str] = []
        models = getattr(getattr(mw, "col", None), "models", None)
        if models is not None:
            try:
                names.extend(str(name or "").strip() for name in models.all_names())
            except Exception:
                try:
                    for item in models.all_names_and_ids():
                        if isinstance(item, dict):
                            name = item.get("name", "")
                        elif isinstance(item, (tuple, list)) and item:
                            name = item[0]
                        else:
                            name = getattr(item, "name", "")
                        names.append(str(name or "").strip())
                except Exception:
                    pass
        names.extend(str(name or "").strip() for name in (selected_names or []))
        unique: dict[str, str] = {}
        for name in names:
            if name:
                unique.setdefault(name.casefold(), name)
        return sorted(unique.values(), key=str.casefold)

    def _choose_note_types_for_rule(self, controls: dict[str, Any]) -> None:
        selected = [str(name) for name in controls.get("note_types", []) if str(name).strip()]
        picker = NoteTypePickerDialog(
            self,
            self._available_note_type_names(selected),
            selected,
        )
        if picker.exec() != QDialog.DialogCode.Accepted:
            return
        controls["note_types"] = picker.selected_names()
        self._update_note_type_rule_summary(controls)
        self.persist_settings()

    def _update_note_type_rule_summary(self, controls: dict[str, Any]) -> None:
        summary = controls.get("note_types_summary")
        if not isinstance(summary, QLabel):
            return
        names = [str(name).strip() for name in controls.get("note_types", []) if str(name).strip()]
        if not names:
            summary.setText("No note types selected yet.")
        elif len(names) <= 3:
            summary.setText(", ".join(names))
        else:
            summary.setText(f"{', '.join(names[:3])}, and {len(names) - 3} more")

    def _mark_special_timer_tag_dirty(self, controls: dict[str, Any]) -> None:
        tag_input = controls.get("tag")
        status = controls.get("tag_status")
        if not isinstance(tag_input, QLineEdit) or not isinstance(status, QLabel):
            return
        saved_tag = str(controls.get("saved_tag", "") or "").strip()
        status.setText("Saved" if tag_input.text().strip() == saved_tag else "Unsaved")

    def _save_special_timer_tag_rule(self, controls: dict[str, Any]) -> None:
        tag_input = controls.get("tag")
        if not isinstance(tag_input, QLineEdit):
            return
        controls["saved_tag"] = tag_input.text().strip()
        self._mark_special_timer_tag_dirty(controls)
        self.persist_settings()

    def _add_special_timer_note_type_rule(self) -> None:
        if self.special_timer_note_types_layout is None:
            return
        panel = self._build_absolute_timer_rule_panel(
            self.special_timer_note_types_layout.parentWidget(),
            "note_type",
            "note type rule",
            "Applies an exact timer to cards created from any selected note type.",
        )
        self.special_timer_note_types_layout.insertWidget(
            max(0, self.special_timer_note_types_layout.count() - 1),
            panel,
        )
        controls = self.special_timer_note_type_controls[-1]
        self._sync_single_special_timer_controls(
            controls,
            {
                "enabled": True,
                "question_seconds": float(self.question_spin.value()),
                "answer_seconds": float(self.answer_spin.value()),
                "question_untimed": False,
                "answer_untimed": False,
                "note_types": [],
            },
        )
        self._choose_note_types_for_rule(controls)

    def _remove_special_timer_note_type_rule(self, controls: dict[str, Any]) -> None:
        if controls in self.special_timer_note_type_controls:
            self.special_timer_note_type_controls.remove(controls)
        panel = controls.get("panel")
        if panel is not None:
            panel.deleteLater()
        self.persist_settings()

    def _add_special_timer_tag_rule(self) -> None:
        if self.special_timer_tags_layout is None:
            return
        panel = self._build_absolute_timer_rule_panel(
            self.special_timer_tags_layout.parentWidget(),
            "tag",
            "tag rule",
            "Applies an exact timer to cards carrying this tag.",
        )
        self.special_timer_tags_layout.insertWidget(max(0, self.special_timer_tags_layout.count() - 1), panel)
        self._sync_single_special_timer_controls(
            self.special_timer_tag_controls[-1],
            {
                "enabled": True,
                "question_seconds": float(self.question_spin.value()),
                "answer_seconds": float(self.answer_spin.value()),
                "question_untimed": False,
                "answer_untimed": False,
            },
        )
        self.persist_settings()

    def _remove_special_timer_tag_rule(self, controls: dict[str, Any]) -> None:
        if controls in self.special_timer_tag_controls:
            self.special_timer_tag_controls.remove(controls)
        panel = controls.get("panel")
        if panel is not None:
            panel.deleteLater()
        self.persist_settings()

    def _build_flags_section(self, parent: QWidget) -> QWidget:
        frame, layout = self._build_section_card(parent, "Card Workflows", "flags", collapsible=True, expanded=False)
        self.time_drain_combo = ScrollSafeComboBox(frame)
        self.time_drain_combo.setObjectName("speedStreakTimeDrainCombo")
        self.time_drain_combo.currentIndexChanged.connect(self._on_flag_combo_changed)
        self.review_later_combo = ScrollSafeComboBox(frame)
        self.review_later_combo.setObjectName("speedStreakReviewLaterCombo")
        self.review_later_combo.currentIndexChanged.connect(self._on_flag_combo_changed)

        layout.addWidget(
            self._build_setting_row(
                frame,
                "Time Drain flag",
                "Used for cards you want to bury quickly and deal with outside the speed-focused session.",
                self.time_drain_combo,
                control_width=210,
            )
        )
        self.time_drain_review_last_check = QCheckBox("Review time-drain cards last", frame)
        self.time_drain_review_last_check.toggled.connect(self.persist_settings)
        self.time_drain_review_last_block = self._build_toggle_block(
            frame,
            self.time_drain_review_last_check,
            "Default: Off. Keeps flagged time-drain cards in today's queue, but reviews them only after every non-time-drain card. Disabled when the Time Drain flag timer override is enabled.",
        )
        layout.addWidget(self.time_drain_review_last_block)
        layout.addWidget(
            self._build_setting_row(
                frame,
                "Review Later flag",
                "Used for cards you want to revisit more carefully after you finish the main review flow.",
                self.review_later_combo,
                control_width=210,
            )
        )
        self._sync_time_drain_override_dependencies()
        return frame

    def _build_display_style_section(self, parent: QWidget) -> QWidget:
        frame, layout = self._build_section_card(parent, "Window & Placement", "display_style", collapsible=True, expanded=False)
        self.side_panel_enabled_check = QCheckBox("Side Panel", frame)
        self.side_panel_enabled_check.toggled.connect(self._on_side_panel_toggled)
        layout.addWidget(
            self._build_toggle_block(
                frame,
                self.side_panel_enabled_check,
                "Default: On. Turn off to keep the top card timer and haptics without reserving the inline left Speed Streak panel. Display mode choices apply only when the side panel is on.",
            )
        )

        self.display_mode_combo = ScrollSafeComboBox(frame)
        for value, label in DISPLAY_MODE_OPTIONS:
            self.display_mode_combo.addItem(label, value)
        self.display_mode_combo.currentIndexChanged.connect(self.persist_settings)
        self.display_mode_row = self._build_setting_row(
            frame,
            "Display mode",
            "Available when Side Panel is on. Inline Left Pane keeps the dedicated Speed Streak column. Try Compatibility Window with AnkiHub or AMBOSS if the inline pane affects card scale or tooltips. Minimize it to keep reviewing out of sight.",
            self.display_mode_combo,
            control_width=240,
        )
        layout.addWidget(self.display_mode_row)

        return frame

    def _build_timer_appearance_section(self, parent: QWidget) -> QWidget:
        frame, layout = self._build_section_card(parent, "Timer Appearance", "display_style", expanded=False,
            description="Control how the countdown looks and where the card timer appears.")
        self.timer_appearance_section = frame
        build_timer_appearance(self, frame, layout)
        self.balance_style = ScrollSafeComboBox(frame)
        self.balance_style.addItems(["Standard countdown", "Session Pace", "Shared Time Bank"])
        self.balance_style.currentIndexChanged.connect(self._set_balance_style)
        layout.addWidget(self._build_setting_row(frame, "Top bar mode",
            "Session Pace shows signed time saved this visit. Shared Time Bank starts at 2 minutes, adds 12s per timed card and ends your streak at zero. Both show the top bar while selected.",
            self.balance_style, control_width=214))
        self._review_option(frame, layout, "quiet", "Hourglass",
                            "Use a quiet side timer and a slim line for the standard countdown.")
        self.show_side_panel_timer_check = QCheckBox("Side Panel Timer", frame)
        self.show_side_panel_timer_check.toggled.connect(self.persist_settings)
        layout.addWidget(self._build_toggle_block(frame, self.show_side_panel_timer_check,
            "Show the circular timer in the side panel. Timing and streak rules continue when hidden."))
        self.show_card_timer_check = QCheckBox("Top Card Timer", frame)
        self.show_card_timer_check.toggled.connect(self.persist_settings)
        layout.addWidget(self._build_toggle_block(frame, self.show_card_timer_check, "Show a horizontal timer bar above the review card."))
        return frame

    def _build_feedback_section(self, parent: QWidget) -> QWidget:
        frame = QWidget(parent)
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)

        audio_group, audio_layout = self._build_feedback_panel(frame, "Audio", expanded=False)
        self.countdown_audio_group = audio_group
        audio_title = QLabel("Audio Feedback", audio_group)
        audio_title.setProperty("class", "fieldLabel")
        audio_copy = QLabel(
            "Audio feedback stays off by default. Each review event can use its own clip, and uploaded files are copied into this Anki profile's Speed Streak data folder so they stay available after reinstalling.",
            audio_group,
        )
        audio_copy.setWordWrap(True)
        audio_copy.setProperty("class", "helpText")
        audio_layout.addWidget(audio_title)
        audio_layout.addWidget(audio_copy)

        self.audio_enabled_switch = SidebarSwitch(audio_group)
        self.audio_enabled_switch.toggled.connect(self._on_audio_enabled_toggled)
        audio_layout.addWidget(
            self._build_setting_row(
                audio_group,
                "Audio feedback",
                "Default: Off.",
                self.audio_enabled_switch,
                control_width=0,
            )
        )

        countdown_group = ModernSurface("row", audio_group)
        countdown_group.setProperty("class", "buttonRowGroup")
        countdown_layout = QVBoxLayout(countdown_group)
        countdown_layout.setContentsMargins(12, 12, 12, 12)
        countdown_layout.setSpacing(8)
        self._build_countdown_audio_settings(countdown_group, countdown_layout)
        audio_layout.addWidget(countdown_group)

        audio_layout.addWidget(
            self._build_lazy_settings_panel(
                audio_group,
                "Event Sounds",
                self._build_audio_event_settings,
                lambda: self._populate_audio_event_buttons(self.audio_event_files),
            )
        )
        audio_check_button = ModernButton("Audio Check…", audio_group)
        audio_check_button.setProperty("class", "secondaryAction")
        audio_check_button.clicked.connect(self._open_audio_diagnostics)
        audio_layout.addWidget(
            self._build_setting_row(
                audio_group,
                "Troubleshooting",
                "Compare low-latency and compatibility playback, then copy a privacy-safe diagnostic report.",
                audio_check_button,
                control_width=160,
            )
        )
        layout.addWidget(audio_group)

        haptics_group, haptics_layout = self._build_feedback_panel(frame, "Haptics", expanded=False)
        haptics_title = QLabel("Haptic Feedback", haptics_group)
        haptics_title.setProperty("class", "fieldLabel")
        haptics_copy = QLabel(
            "Haptics stay on by default. Each event below shows when it fires and what the original default pattern was.",
            haptics_group,
        )
        haptics_copy.setWordWrap(True)
        haptics_copy.setProperty("class", "helpText")
        haptics_layout.addWidget(haptics_title)
        haptics_layout.addWidget(haptics_copy)
        haptics_status = QLabel(self.controller.haptics_diagnostics_summary(), haptics_group)
        haptics_status.setWordWrap(True)
        haptics_status.setProperty("class", "helpText")
        haptics_status.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        haptics_layout.addWidget(haptics_status)

        self.haptics_enabled_switch = SidebarSwitch(haptics_group)
        self.haptics_enabled_switch.toggled.connect(self._on_vibration_enabled_toggled)
        haptics_layout.addWidget(
            self._build_setting_row(
                haptics_group,
                "Haptic feedback",
                "Default: On.",
                self.haptics_enabled_switch,
                control_width=0,
            )
        )

        self.haptic_profile_combo = ScrollSafeComboBox(haptics_group)
        for profile_key, label in HAPTIC_CONTROLLER_PROFILE_OPTIONS:
            self.haptic_profile_combo.addItem(label, profile_key)
        self.haptic_profile_combo.currentIndexChanged.connect(self._on_haptic_profile_changed)
        haptics_layout.addWidget(
            self._build_setting_row(
                haptics_group,
                "Controller type",
                "Choose the controller family you are tuning. This saves for future sessions and keeps all patterns available for testing.",
                self.haptic_profile_combo,
                control_width=300,
            )
        )

        self.feedback_mode_group = ModernSurface("row", haptics_group)
        self.feedback_mode_group.setProperty("class", "buttonRowGroup")
        feedback_layout = QVBoxLayout(self.feedback_mode_group)
        feedback_layout.setContentsMargins(12, 12, 12, 12)
        feedback_layout.setSpacing(8)
        self.feedback_mode_buttons = QButtonGroup(self.feedback_mode_group)
        self.feedback_mode_buttons.setExclusive(True)
        self.display_and_vibration_radio = QRadioButton("Display + Haptics", self.feedback_mode_group)
        self.feedback_mode_buttons.addButton(self.display_and_vibration_radio)
        self.display_and_vibration_radio.toggled.connect(self._on_feedback_mode_changed)
        feedback_layout.addWidget(
            self._build_toggle_block(
                self.feedback_mode_group,
                self.display_and_vibration_radio,
                "Keep the visual display on and use haptics alongside it.",
            )
        )
        self.vibration_only_radio = QRadioButton("Haptics Only", self.feedback_mode_group)
        self.feedback_mode_buttons.addButton(self.vibration_only_radio)
        self.vibration_only_radio.toggled.connect(self._on_feedback_mode_changed)
        feedback_layout.addWidget(
            self._build_toggle_block(
                self.feedback_mode_group,
                self.vibration_only_radio,
                "Turn off streak and timer visuals, disable appearance editing, and keep only haptics.",
            )
        )
        haptics_layout.addWidget(self.feedback_mode_group)

        haptics_layout.addWidget(
            self._build_lazy_settings_panel(
                haptics_group,
                "Event Patterns",
                self._build_haptic_event_settings,
                lambda: self._populate_haptic_event_combos(self.haptic_event_patterns),
            )
        )
        haptics_layout.addWidget(
            self._build_lazy_settings_panel(
                haptics_group,
                "Preview and Testing",
                self._build_haptics_lab,
            )
        )
        layout.addWidget(haptics_group)

        return frame

    def _build_countdown_audio_settings(self, parent: QWidget, layout: QVBoxLayout) -> None:
        title = QLabel("Countdown Cue", parent)
        title.setProperty("class", "fieldLabel")
        layout.addWidget(title)

        self.countdown_audio_enabled_switch = SidebarSwitch(parent)
        self.countdown_audio_enabled_switch.toggled.connect(self._on_countdown_audio_changed)
        layout.addWidget(
            self._build_setting_row(
                parent,
                "Countdown Cue",
                "Play the selected cue at each whole-second mark during the warning countdown.",
                self.countdown_audio_enabled_switch,
                control_width=0,
            )
        )

        self.countdown_warning_spin = ScrollSafeSpinBox(parent)
        self.countdown_warning_spin.setRange(1, MAX_COUNTDOWN_WARNING_SECONDS)
        self.countdown_warning_spin.setSuffix(" s left")
        self.countdown_warning_spin.setAlignment(Qt.AlignmentFlag.AlignRight)
        self.countdown_warning_spin.valueChanged.connect(self._on_countdown_audio_changed)
        layout.addWidget(
            self._build_setting_row(
                parent,
                "Warning starts",
                "This same threshold turns the timer text red, whether or not the countdown sound is enabled.",
                self.countdown_warning_spin,
                control_width=150,
            )
        )

        event_key = "countdown"
        sound_button = ModernToolButton(parent)
        sound_button.setProperty("class", "secondaryAction")
        sound_button.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextOnly)
        sound_button.clicked.connect(lambda _=False: self._show_audio_picker_menu(event_key))
        self.audio_event_buttons[event_key] = sound_button
        upload_button = ModernButton("Upload", parent)
        upload_button.setProperty("class", "secondaryAction")
        upload_button.clicked.connect(lambda _=False: self._upload_audio_feedback(event_key))
        self.audio_upload_buttons[event_key] = upload_button
        preview_button = ModernButton("Play", parent)
        preview_button.setProperty("class", "secondaryAction")
        preview_button.clicked.connect(lambda _=False: self._preview_audio_feedback(event_key))
        self.audio_preview_buttons[event_key] = preview_button
        layout.addWidget(
            self._build_setting_row(
                parent,
                "Cue sound",
                "Choose a packaged cue or upload your own file. The dedicated player preloads it for tighter timing on Windows and macOS.",
                self._build_audio_controls(parent, event_key, sound_button, upload_button, preview_button),
                control_width=430,
            )
        )

        # Keep the existing persisted numeric control as the single source of
        # truth, but move editing into the waveform/timer preview where the
        # offset has useful audible and visual context.
        self.countdown_alignment_slider = None
        self.countdown_alignment_spin = ScrollSafeSpinBox(parent)
        self.countdown_alignment_spin.setRange(0, MAX_COUNTDOWN_AUDIO_ALIGNMENT_MS)
        self.countdown_alignment_spin.setSingleStep(5)
        self.countdown_alignment_spin.valueChanged.connect(self._on_countdown_alignment_spin_changed)
        self.countdown_alignment_spin.hide()
        self.countdown_alignment_summary = QLabel("", parent)
        self.countdown_alignment_summary.setProperty("class", "helpText")
        self.countdown_alignment_summary.setWordWrap(True)
        self.countdown_alignment_preview_button = ModernButton("Adjust Sync Point…", parent)
        self.countdown_alignment_preview_button.setProperty("class", "secondaryAction")
        self.countdown_alignment_preview_button.setToolTip(
            "Open a waveform and replay the cue against a matching countdown timer."
        )
        self.countdown_alignment_preview_button.clicked.connect(self._open_countdown_sync_editor)
        timing_controls = QWidget(parent)
        timing_layout = QVBoxLayout(timing_controls)
        timing_layout.setContentsMargins(0, 0, 0, 0)
        timing_layout.setSpacing(6)
        timing_layout.addWidget(self.countdown_alignment_summary)
        timing_layout.addWidget(
            self.countdown_alignment_preview_button,
            0,
            Qt.AlignmentFlag.AlignLeft,
        )
        layout.addWidget(
            self._build_setting_row(
                parent,
                "Cue sync point",
                "Choose the exact sound moment that lands on each whole-second mark. The complete clip starts early; it is not trimmed.",
                timing_controls,
                control_width=430,
            )
        )
        self._update_countdown_alignment_summary()

    def _build_audio_event_settings(self, parent: QWidget, layout: QVBoxLayout) -> None:
        for item in HAPTIC_EVENT_OPTIONS:
            event_key = item["event"]
            button = ModernToolButton(parent)
            button.setProperty("class", "secondaryAction")
            button.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextOnly)
            button.clicked.connect(lambda _=False, key=event_key: self._show_audio_picker_menu(key))
            self.audio_event_buttons[event_key] = button

            upload_button = ModernButton("Upload", parent)
            upload_button.setProperty("class", "secondaryAction")
            upload_button.clicked.connect(lambda _=False, key=event_key: self._upload_audio_feedback(key))
            self.audio_upload_buttons[event_key] = upload_button

            preview_button = ModernButton("Play", parent)
            preview_button.setProperty("class", "secondaryAction")
            preview_button.clicked.connect(lambda _=False, key=event_key: self._preview_audio_feedback(key))
            self.audio_preview_buttons[event_key] = preview_button

            controls = self._build_audio_controls(parent, event_key, button, upload_button, preview_button)
            layout.addWidget(
                self._build_setting_row(
                    parent,
                    item["label"],
                    f"{item['description']} Audio choices load when you open this picker, and uploaded clips stay grouped at the top in the order you added them.",
                    controls,
                    control_width=430,
                )
            )
        note = QLabel(
            "Audio previews work even while audio feedback is turned off. Accepted uploads include OGG, MP3, WAV, FLAC, M4A, AAC, and OPUS.",
            parent,
        )
        note.setWordWrap(True)
        note.setProperty("class", "helpText")
        layout.addWidget(note)

    def _build_haptic_event_settings(self, parent: QWidget, layout: QVBoxLayout) -> None:
        for item in HAPTIC_EVENT_OPTIONS:
            event_key = item["event"]
            combo = ScrollSafeComboBox(parent)
            for pattern_key, label in HAPTIC_PATTERN_OPTIONS:
                combo.addItem(label, pattern_key)
            combo.currentIndexChanged.connect(lambda _index=0, key=event_key: self._on_haptic_pattern_changed(key))
            self.haptic_event_combos[event_key] = combo

            preview_button = ModernButton("Test", parent)
            preview_button.setProperty("class", "secondaryAction")
            preview_button.clicked.connect(lambda _=False, key=event_key: self._preview_haptic_feedback(key))
            self.haptic_preview_buttons[event_key] = preview_button

            controls = self._build_inline_controls(parent, combo, preview_button)
            default_label = haptic_pattern_label(item["default_pattern"])
            layout.addWidget(
                self._build_setting_row(
                    parent,
                    item["label"],
                    f"{item['description']} Default: {default_label}.",
                    controls,
                    control_width=340,
                )
            )
        note = QLabel(
            "Haptic previews use the currently selected pattern for that event. Native Windows or validated native macOS output is preferred; the embedded-browser gamepad API remains the fallback.",
            parent,
        )
        note.setWordWrap(True)
        note.setProperty("class", "helpText")
        layout.addWidget(note)

    def _build_haptics_lab(self, parent: QWidget, layout: QVBoxLayout) -> None:
        copy = QLabel(
            "Use these one-off tests to feel patterns before assigning them to review events.",
            parent,
        )
        copy.setWordWrap(True)
        copy.setProperty("class", "helpText")
        layout.addWidget(copy)
        for group_name, pattern_keys in HAPTIC_LAB_GROUPS:
            group_label = QLabel(group_name, parent)
            group_label.setProperty("class", "fieldLabel")
            layout.addWidget(group_label)
            grid = QGridLayout()
            grid.setContentsMargins(0, 0, 0, 0)
            grid.setHorizontalSpacing(8)
            grid.setVerticalSpacing(8)
            for index, pattern_key in enumerate(pattern_keys):
                meta = HAPTIC_PATTERN_LIBRARY.get(pattern_key, {})
                label = str(meta.get("label", pattern_key))
                button = ModernButton(label, parent)
                button.setProperty("class", "secondaryAction")
                button.setToolTip(str(meta.get("description", "")))
                button.clicked.connect(lambda _=False, key=pattern_key: self._preview_haptic_pattern_key(key))
                self.haptic_lab_buttons[pattern_key] = button
                row, column = divmod(index, 2)
                grid.addWidget(button, row, column)
            layout.addLayout(grid)

    def _build_performance_section(self, parent: QWidget) -> QWidget:
        frame, layout = self._build_section_card(parent, "Visual & Performance", "performance", collapsible=True, expanded=False)
        self.visual_mode_combo = ScrollSafeComboBox(frame)
        for value, label in VISUAL_MODE_OPTIONS:
            self.visual_mode_combo.addItem(label, value)
        self.visual_mode_combo.currentIndexChanged.connect(self._on_visual_mode_changed)
        layout.addWidget(
            self._build_setting_row(
                frame,
                "Visual mode",
                "Choose Pulse Rings, Satellites, Singularity, Crystal Reactor, Brick Layout, or a separate number-only display.",
                self.visual_mode_combo,
                control_width=250,
            )
        )

        self.sphere_settings_group = ModernSurface("row", frame)
        self.sphere_settings_group.setProperty("class", "settingRow")
        sphere_layout = QVBoxLayout(self.sphere_settings_group)
        sphere_layout.setContentsMargins(12, 12, 12, 12)
        sphere_layout.setSpacing(8)
        sphere_title = QLabel("Sphere/Satellites Settings", self.sphere_settings_group)
        sphere_title.setProperty("class", "fieldLabel")
        sphere_copy = QLabel(
            "Choose whether satellites remain in the original orbit or fuse into milestone rings every 50 cards.",
            self.sphere_settings_group,
        )
        sphere_copy.setWordWrap(True)
        sphere_copy.setProperty("class", "helpText")
        sphere_layout.addWidget(sphere_title)
        sphere_layout.addWidget(sphere_copy)
        self.sphere_mode_combo = ScrollSafeComboBox(frame)
        for value, label in SPHERE_MODE_OPTIONS:
            self.sphere_mode_combo.addItem(label, value)
        self.sphere_mode_combo.currentIndexChanged.connect(self.persist_settings)
        sphere_layout.addWidget(
            self._build_setting_row(
                self.sphere_settings_group,
                "Satellite mode",
                "Fusion Rings is the default and fuses each group of 50 into a permanent rating-color ring. Classic Orbit preserves the original Speed Streak satellite layout and keeps every satellite independently visible.",
                self.sphere_mode_combo,
                control_width=230,
            )
        )
        # Retained as a hidden persistence bridge for older saved settings.
        # Number-only is now a first-class visual choice.
        self.orbit_animation_check = QCheckBox("Orb Animation", frame)
        self.orbit_animation_check.setVisible(False)
        layout.addWidget(self.sphere_settings_group)
        self.crystal_mode_note = QLabel(
            "Crystal Reactor starts with only the streak number, then adds one iridescent component per streak card in the original golden-angle rosette. The preferred early-streak appearance remains exact through 50; after that, each set of 50 grows into a spacious concentric era so late streaks become an expanding crystal mandala instead of one packed mass. Click the star in the side pane to choose rotating or still mode.",
            frame,
        )
        self.crystal_mode_note.setWordWrap(True)
        self.crystal_mode_note.setProperty("class", "helpText")
        layout.addWidget(self.crystal_mode_note)
        self.prism_gate_note = QLabel(
            "Pulse Rings: earn a lasting segment each answer, with neighboring rings rotating in opposite directions. Every ten cards completes a glowing coil and starts the next ring. Choose Still, Smooth (60 FPS), or Rich (60 FPS, extra detail) using its side-pane icon. Paused and hidden scenes stop drawing.", self)
        self.prism_gate_note.setWordWrap(True)
        self.prism_gate_note.setProperty("class", "helpText")
        layout.addWidget(self.prism_gate_note)
        self.singularity_mode_note = QLabel(
            "Singularity begins as a quiet gravity seed, then adds structured energy every 10 cards, major phase changes every 50, and apex transformations every 100. Click its gravity-well icon in the side pane to choose Efficient, Balanced, or Full rendering.",
            frame,
        )
        self.singularity_mode_note.setWordWrap(True)
        self.singularity_mode_note.setProperty("class", "helpText")
        layout.addWidget(self.singularity_mode_note)
        self.brick_mode_note = QLabel(
            "Brick layout is already the built-in ultra-low-resource mode, so there are no extra brick display sub-settings here.",
            frame,
        )
        self.brick_mode_note.setWordWrap(True)
        self.brick_mode_note.setProperty("class", "helpText")
        layout.addWidget(self.brick_mode_note)
        self._sync_feedback_controls()
        self._sync_visual_mode_controls()
        return frame

    def _build_appearance_section(self, parent: QWidget) -> QWidget:
        frame, layout = self._build_section_card(parent, "Theme & Colors", "appearance", collapsible=True, expanded=False)
        self.appearance_section = frame
        self.appearance_value = QLabel("", frame)
        self.appearance_value.setProperty("class", "fieldLabel")
        self.appearance_value.setWordWrap(True)
        layout.addWidget(self.appearance_value)
        # Retain the legacy attribute for integrations that introspect the
        # dialog, but do not render the former diagnostic status dump.
        self.color_value: QLabel | None = None
        self.crystal_color_mode_combo = ScrollSafeComboBox(frame)
        for value, label in CRYSTAL_COLOR_MODE_OPTIONS:
            self.crystal_color_mode_combo.addItem(label, value)
        self.crystal_color_mode_combo.currentIndexChanged.connect(self.persist_settings)
        # This combo is only a persistence bridge for the dedicated color
        # editor. An unlaid-out child widget otherwise appears at (0, 0) and
        # can paint over the section heading when its parent is shown.
        self.crystal_color_mode_combo.hide()
        # Color choices now belong to each visual independently. The former
        # summary preview implied a shared palette and duplicated the editor.
        self.preview_swatches: dict[str, QWidget] = {}
        button_group, button_layout = self._build_button_group(frame)
        appearance_button = ModernButton("Choose Theme", frame)
        appearance_button.setProperty("class", "primaryAction")
        appearance_button.clicked.connect(self.open_theme_picker)
        color_button = ModernButton("Edit Colors", frame)
        color_button.setProperty("class", "secondaryAction")
        color_button.clicked.connect(self.open_color_picker)
        button_layout.addWidget(appearance_button, 0, 0)
        button_layout.addWidget(color_button, 1, 0)
        layout.addWidget(button_group)
        return frame

    def _build_actions_section(self, parent: QWidget) -> QWidget:
        frame = QWidget(parent)
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)
        button_group, grid = self._build_button_group(frame)

        review_later_button = ModernButton("Review Later Manager", frame)
        review_later_button.setProperty("class", "reviewLaterAction")
        review_later_button.clicked.connect(self.open_review_later_manager)

        stats_button = ModernButton("Show Stats (Work in Progress)", frame)
        stats_button.setProperty("class", "secondaryAction")
        stats_button.clicked.connect(self.open_stats)

        default_button = ModernButton("Default Settings", frame)
        default_button.setProperty("class", "secondaryAction")
        default_button.clicked.connect(self.reset_defaults)

        reset_button = ModernButton("Reset Game", frame)
        reset_button.setProperty("class", "dangerAction")
        reset_button.clicked.connect(self.reset_game)

        grid.addWidget(review_later_button, 0, 0, 1, 2)
        grid.addWidget(stats_button, 1, 0, 1, 2)
        grid.addWidget(default_button, 2, 0)
        grid.addWidget(reset_button, 2, 1)
        layout.addWidget(button_group)
        return frame

    def _shortcut_default(self, shortcut_key: str) -> str:
        return SHORTCUT_DEFAULTS.get(shortcut_key, "P")

    def _build_shortcuts_section(self, parent: QWidget) -> QWidget:
        frame = QWidget(parent)
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)
        self.shortcuts_section = frame
        self.pause_shortcut_mode_combo = ScrollSafeComboBox(frame)
        self.pause_shortcut_mode_combo.addItem("Combined pause/unpause", PAUSE_SHORTCUT_MODE_COMBINED)
        self.pause_shortcut_mode_combo.addItem("Separate pause and unpause", PAUSE_SHORTCUT_MODE_SPLIT)
        self.pause_shortcut_mode_combo.currentIndexChanged.connect(self._on_pause_shortcut_mode_changed)
        layout.addWidget(
            self._build_setting_row(
                frame,
                "Pause Shortcut Mode",
                "Choose whether one shortcut toggles pause/unpause or separate shortcuts pause and resume.",
                self.pause_shortcut_mode_combo,
                control_width=220,
            )
        )
        self.block_answer_keys_while_paused_check = QCheckBox("Lock answering while paused", frame)
        self.block_answer_keys_while_paused_check.toggled.connect(self.persist_settings)
        layout.addWidget(
            self._build_setting_row(
                frame,
                "Pause Safety Lock",
                "Prevents keyboard shortcuts and Show Answer or ease-button clicks from showing or answering cards while Speed Streak is paused.",
                self.block_answer_keys_while_paused_check,
                control_width=260,
            )
        )
        for item in SHORTCUT_OPTIONS:
            shortcut_key = str(item["key"])
            field = QLineEdit(frame)
            field.setMaxLength(1)
            field.setAlignment(Qt.AlignmentFlag.AlignCenter)
            field.setPlaceholderText(self._shortcut_default(shortcut_key))
            field.textEdited.connect(
                lambda _text, key=shortcut_key: self._on_shortcut_text_edited(key)
            )
            field.editingFinished.connect(lambda key=shortcut_key: self._on_shortcut_edit_finished(key))
            self.shortcut_inputs[shortcut_key] = field
            layout.addWidget(
                self._build_setting_row(
                    frame,
                    str(item["label"]),
                    f"{item['description']} Default: {self._shortcut_default(shortcut_key)}.",
                    field,
                    control_width=88,
                )
            )
        return frame

    def _on_pause_shortcut_mode_changed(self, *_args: Any) -> None:
        self._sync_shortcut_mode_controls()
        if self._syncing:
            return
        self.persist_settings()

    def _current_pause_shortcut_mode(self) -> str:
        if self.pause_shortcut_mode_combo is None:
            return PAUSE_SHORTCUT_MODE_COMBINED
        return normalize_pause_shortcut_mode(self.pause_shortcut_mode_combo.currentData())

    def _sync_shortcut_mode_controls(self) -> None:
        split_enabled = self._current_pause_shortcut_mode() == PAUSE_SHORTCUT_MODE_SPLIT
        unpause_input = self.shortcut_inputs.get("unpause")
        if unpause_input is not None:
            unpause_input.setEnabled(split_enabled)

    def _on_shortcut_edit_finished(self, shortcut_key: str) -> None:
        field = self.shortcut_inputs.get(shortcut_key)
        if field is None:
            return
        normalized = normalize_shortcut_value(field.text(), self._shortcut_default(shortcut_key))
        previous = self.shortcut_bindings.get(shortcut_key, self._shortcut_default(shortcut_key))
        conflict_action = anki_review_shortcut_action(normalized, self._anki_answer_key_actions())
        if conflict_action:
            field.blockSignals(True)
            try:
                field.setText(previous)
            finally:
                field.blockSignals(False)
            QMessageBox.warning(
                self,
                "Shortcut Already Used by Anki",
                f"{normalized} is already used by Anki during review for {conflict_action}. Choose a different shortcut.",
            )
            return
        if field.text() != normalized:
            field.blockSignals(True)
            try:
                field.setText(normalized)
            finally:
                field.blockSignals(False)
        self.shortcut_bindings[shortcut_key] = normalized
        if self._syncing:
            return
        self.persist_settings()

    def _anki_answer_key_actions(self) -> dict[str, str]:
        """Include profile-customized answer keys in shortcut conflict checks."""
        profile_manager = getattr(mw, "pm", None)
        get_answer_key = getattr(profile_manager, "get_answer_key", None)
        answer_keys = getattr(profile_manager, "default_answer_keys", ())
        if not callable(get_answer_key):
            return {}
        labels = {1: "Answer Again", 2: "Answer Hard", 3: "Answer Good", 4: "Answer Easy"}
        actions: dict[str, str] = {}
        for ease in answer_keys:
            try:
                value = str(get_answer_key(ease) or "")
                if value:
                    key = value[0]
                    actions[key.casefold() if key.isalpha() else key] = labels.get(int(ease), "Rate the current card")
            except (TypeError, ValueError):
                continue
        return actions

    def _on_shortcut_text_edited(self, shortcut_key: str) -> None:
        field = self.shortcut_inputs.get(shortcut_key)
        if field is None or self._syncing or not field.text():
            return
        self._on_shortcut_edit_finished(shortcut_key)

    def focus_shortcut_setting(self, shortcut_key: str) -> None:
        field = self.shortcut_inputs.get(str(shortcut_key or ""))
        section = self.shortcuts_section
        if field is None or section is None:
            return
        self._select_settings_page("shortcuts")
        self._expand_settings_section(section)

        def focus_field() -> None:
            if self.settings_scroll is not None:
                self.settings_scroll.ensureWidgetVisible(field, 32, 80)
            field.setFocus(Qt.FocusReason.ShortcutFocusReason)
            field.selectAll()

        focus_field()
        QTimer.singleShot(0, focus_field)

    def _expand_settings_section(self, section: QWidget) -> None:
        toggle: ModernSectionToggle | None = None
        layout = section.layout()
        if layout is not None and layout.count() > 0:
            first_widget = layout.itemAt(0).widget()
            if isinstance(first_widget, ModernSectionToggle):
                toggle = first_widget
        if toggle is None:
            toggle = section.findChild(ModernSectionToggle)
        if toggle is not None and not toggle.isChecked():
            toggle.setChecked(True)

    def focus_time_boost_settings(self, setting: str = "capacity") -> None:
        field = (
            self.cards_per_boost_charge_spin
            if str(setting or "").strip().lower() == "cards"
            else self.max_boost_charges_spin
        )
        if field is None or self.gameplay_panel is None:
            return
        self._select_settings_page("gameplay")
        for section in (self.gameplay_panel,):
            self._expand_settings_section(section)

        def focus_field() -> None:
            if self.settings_scroll is not None:
                self.settings_scroll.ensureWidgetVisible(field, 32, 80)
            field.setFocus(Qt.FocusReason.ShortcutFocusReason)
            field.selectAll()

        focus_field()
        QTimer.singleShot(0, focus_field)

    def focus_scoreboard_settings(self) -> None:
        field = self.scoreboard_layout_combo
        section = self.scoreboard_section
        if field is None or section is None:
            return
        self._select_settings_page("gameplay")

        def focus_section() -> None:
            if self.settings_scroll is not None:
                self.settings_scroll.ensureWidgetVisible(section, 32, 24)
            field.setFocus(Qt.FocusReason.ShortcutFocusReason)

        focus_section()
        QTimer.singleShot(0, focus_section)

    def focus_sprint_timer_settings(self) -> None:
        field = self.sprint_time_enabled_check
        section = self.sprint_timer_section
        if field is None or section is None:
            return
        self._select_settings_page("timers")
        self._expand_settings_section(section)

        def focus_field() -> None:
            if self.settings_scroll is not None:
                self.settings_scroll.ensureWidgetVisible(field, 32, 80)
            field.setFocus(Qt.FocusReason.ShortcutFocusReason)

        focus_field()
        QTimer.singleShot(0, focus_field)

    def focus_countdown_audio_settings(self) -> None:
        field = self.countdown_audio_enabled_switch
        section = self.countdown_audio_group
        if field is None or section is None:
            return
        self._select_settings_page("feedback")
        self._expand_settings_section(section)

        def focus_section() -> None:
            if self.settings_scroll is not None:
                self.settings_scroll.ensureWidgetVisible(field, 32, 48)
            field.setFocus(Qt.FocusReason.ShortcutFocusReason)

        focus_section()
        QTimer.singleShot(0, focus_section)

    def _toggle_developer_preferences(self) -> None:
        enabled = not bool(getattr(self.controller, "developer_mode_enabled", False))
        self._set_developer_preferences(enabled)

    def _set_developer_preferences(self, enabled: bool) -> None:
        currently_enabled = bool(getattr(self.controller, "developer_mode_enabled", False))
        if enabled and not currently_enabled:
            self.controller.enable_developer_mode()
        elif not enabled and currently_enabled:
            self.controller.disable_developer_mode()
        self.sync_from_state()
        self._select_settings_page("gameplay")
        if enabled and self.developer_testing_section is not None:
            def reveal_developer_section() -> None:
                if self.settings_scroll is not None and self.developer_testing_section is not None:
                    self.settings_scroll.ensureWidgetVisible(self.developer_testing_section, 32, 24)

            reveal_developer_section()
            QTimer.singleShot(0, reveal_developer_section)
        self._show_developer_status(enabled)

    def _show_developer_status(self, enabled: bool) -> None:
        self.developer_status_label.setText(
            f"Developer preferences {'on' if enabled else 'off'}"
        )
        self.developer_status_label.show()
        if self.developer_status_timer is None:
            self.developer_status_timer = QTimer(self)
            self.developer_status_timer.setSingleShot(True)
            self.developer_status_timer.timeout.connect(self.developer_status_label.hide)
        self.developer_status_timer.start(2200)

    def _review_option(self, frame, layout, key, title, help_text):
        if not hasattr(self, "_review_options"):
            self._review_options = {}
        box = QCheckBox(title, frame)
        self._review_options[key] = box
        box.toggled.connect(lambda value: self._set_review_option(key, value))
        layout.addWidget(self._build_toggle_block(frame, box, help_text))

    def _set_review_option(self, key, value):
        if self._syncing:
            return
        self.controller.lab.configure(key, value)
        self.controller.apply_suggestion_trials()
        self._sync_review_options()

    def _set_balance_style(self, index):
        if self._syncing:
            return
        lab = self.controller.lab
        if index == 0:
            for key in ("bank", "saved", "race"):
                if lab.active(key):
                    lab.configure(key, False)
        else:
            lab.configure("saved" if index == 1 else "bank", True)
        self.controller.apply_suggestion_trials()
        self._sync_review_options()

    def _pick_single_color(self):
        lab = self.controller.lab
        color = QColorDialog.getColor(QColor(lab.options.get("color", "#397fc1")), self, "Single rating color")
        if color.isValid():
            self._set_review_option("color", color.name())

    def _sync_review_options(self):
        lab = self.controller.lab
        for key, box in self._review_options.items():
            old = box.blockSignals(True)
            box.setChecked(lab.active(key))
            box.blockSignals(old)
        old = self.balance_style.blockSignals(True)
        self.balance_style.setCurrentIndex(2 if lab.active("bank") else 1 if lab.active("saved") else 0)
        self.balance_style.blockSignals(old)
        color = lab.options.get("color", "#397fc1")
        sample = QPixmap(18, 18)
        sample.fill(QColor(color))
        self.single_color_button.setIcon(QIcon(sample))
        self.single_color_button.setText("Choose color   " + color.upper())
        self.single_color_button.setEnabled(lab.active("single_color"))

    def sync_from_state(self) -> None:
        self._sync_review_options()
        state = self.controller.engine.state
        self._syncing = True
        try:
            sync_request_controls(self, state)
            self.flag_palette = get_anki_flag_palette()
            if self.developer_testing_section is not None:
                self.developer_testing_section.setVisible(
                    bool(getattr(self.controller, "developer_mode_enabled", False))
                )
            if self.test_streak_spin is not None:
                self.test_streak_spin.setValue(max(0, min(5000, int(getattr(state, "streak", 0) or 0))))
            self.question_spin.setValue(state.question_limit_ms / 1000)
            self.answer_spin.setValue(state.review_limit_ms / 1000)
            if self.free_first_card_on_review_entry_check is not None:
                self.free_first_card_on_review_entry_check.setChecked(
                    bool(getattr(state, "free_first_card_on_review_entry", True))
                )
            if self.answer_timeout_breaks_streak_check is not None:
                self.answer_timeout_breaks_streak_check.setChecked(
                    bool(getattr(state, "answer_timeout_breaks_streak", True))
                )
            if self.gameplay_mode_combo is not None:
                self._place_gameplay_choice()
                mode_index = self.gameplay_mode_combo.findData(
                    str(getattr(state, "gameplay_mode", GAMEPLAY_MODE_TIME_BOOST))
                )
                self.gameplay_mode_combo.setCurrentIndex(max(0, mode_index))
            if self.scoreboard_layout_combo is not None:
                self.scoreboard_layout_combo.setCurrentIndex(
                    max(
                        0,
                        self.scoreboard_layout_combo.findData(
                            getattr(self.controller, "scoreboard_layout", SCOREBOARD_LAYOUT_BEST_ONLY)
                        ),
                    )
                )
            if self.scoreboard_list_mode_combo is not None:
                self.scoreboard_list_mode_combo.setCurrentIndex(
                    max(
                        0,
                        self.scoreboard_list_mode_combo.findData(
                            getattr(self.controller, "scoreboard_list_mode", SCOREBOARD_LIST_BEST)
                        ),
                    )
                )
            if self.scoreboard_order_combo is not None:
                self.scoreboard_order_combo.setCurrentIndex(
                    max(
                        0,
                        self.scoreboard_order_combo.findData(
                            getattr(self.controller, "scoreboard_order", SCOREBOARD_ORDER_RANKED)
                        ),
                    )
                )
            if self.scoreboard_purity_combo is not None:
                self.scoreboard_purity_combo.setCurrentIndex(
                    max(
                        0,
                        self.scoreboard_purity_combo.findData(
                            getattr(self.controller, "scoreboard_purity", SCOREBOARD_PURITY_ALL)
                        ),
                    )
                )
            if self.scoreboard_celebration_check is not None:
                self.scoreboard_celebration_check.setChecked(
                    bool(getattr(self.controller, "scoreboard_celebration_enabled", True))
                )
            if self.scoreboard_show_best_label_check is not None:
                self.scoreboard_show_best_label_check.setChecked(
                    bool(getattr(self.controller, "scoreboard_show_best_label", True))
                )
            if self.sprint_time_enabled_check is not None:
                self.sprint_time_enabled_check.setChecked(bool(getattr(self.controller, "sprint_enabled", False)))
            if self.sprint_show_prior_check is not None:
                self.sprint_show_prior_check.setChecked(bool(getattr(self.controller, "sprint_show_prior", False)))
            if self.sprint_show_record_check is not None:
                self.sprint_show_record_check.setChecked(bool(getattr(self.controller, "sprint_show_record", True)))
            if self.sprint_record_mode_combo is not None:
                self.sprint_record_mode_combo.setCurrentIndex(max(0, self.sprint_record_mode_combo.findData(getattr(self.controller, "sprint_record_mode", "today"))))
            if self.sprint_undo_rule_combo is not None:
                self.sprint_undo_rule_combo.setCurrentIndex(max(0, self.sprint_undo_rule_combo.findData(bool(self.controller.sprint_tracker.undo_allowed))))
            if self.sprint_show_title_check is not None:
                self.sprint_show_title_check.setChecked(bool(getattr(self.controller, "sprint_show_title", False)))
            if self.sprint_show_record_label_check is not None:
                self.sprint_show_record_label_check.setChecked(bool(getattr(self.controller, "sprint_show_record_label", False)))
            if self.scoreboard_text_size_spin is not None:
                self.scoreboard_text_size_spin.setValue(int(getattr(self.controller, "scoreboard_text_size", 100)))
            if self.sprint_text_size_spin is not None:
                self.sprint_text_size_spin.setValue(int(getattr(self.controller, "sprint_text_size", 100)))
            self._sync_scoreboard_controls()
            if self.no_pause_mode_check is not None:
                self.no_pause_mode_check.setChecked(bool(getattr(state, "no_pause_mode", False)))
            if self.no_undo_mode_check is not None:
                self.no_undo_mode_check.setChecked(bool(getattr(state, "no_undo_mode", False)))
            if self.show_focus_mode_toggles_check is not None:
                self.show_focus_mode_toggles_check.setChecked(
                    bool(getattr(state, "show_focus_mode_toggles", True))
                )
            if self.boost_seconds_spin is not None:
                self.boost_seconds_spin.setValue(float(getattr(state, "boost_seconds", 10.0)))
            if self.max_boost_charges_spin is not None:
                self.max_boost_charges_spin.setValue(int(getattr(state, "max_boost_charges", 5)))
            if self.starting_boost_charges_spin is not None:
                self.starting_boost_charges_spin.setValue(int(getattr(state, "starting_boost_charges", 3)))
            if self.cards_per_boost_charge_spin is not None:
                self.cards_per_boost_charge_spin.setValue(int(getattr(state, "cards_per_boost_charge", 10)))
            self._sync_gameplay_mode_controls()
            self._sync_special_timing_controls()
            self._sync_special_timer_rule_controls()
            self._populate_flag_combos(state.time_drain_flag, state.review_later_flag)
            if self.resume_run_after_restart_check is not None:
                self.resume_run_after_restart_check.setChecked(
                    bool(getattr(self.controller, "resume_run_after_restart_enabled", False))
                )
            self.display_mode_combo.setCurrentIndex(
                max(0, self.display_mode_combo.findData(getattr(self.controller, "display_mode", DISPLAY_MODE_INLINE)))
            )
            if self.side_panel_enabled_check is not None:
                self.side_panel_enabled_check.setChecked(bool(getattr(self.controller, "side_panel_enabled", True)))
            self._sync_side_panel_controls()
            if self.block_answer_keys_while_paused_check is not None:
                self.block_answer_keys_while_paused_check.setChecked(
                    bool(getattr(self.controller, "block_answer_keys_while_paused", False))
                )
            self.visual_mode_combo.setCurrentIndex(
                max(0, self.visual_mode_combo.findData(getattr(self.controller, "visual_mode", VISUAL_MODE_SPHERE)))
            )
            if self.crystal_color_mode_combo is not None:
                self.crystal_color_mode_combo.setCurrentIndex(
                    max(
                        0,
                        self.crystal_color_mode_combo.findData(
                            getattr(self.controller, "crystal_color_mode", CRYSTAL_COLOR_MODE_CORE)
                        ),
                    )
                )
            self.sphere_mode_combo.setCurrentIndex(
                max(0, self.sphere_mode_combo.findData(getattr(self.controller, "sphere_mode", SPHERE_MODE_DEFAULT)))
            )
            # Render mode is selected by the side-panel visual/resource
            # chooser, not by a second Settings control.
            self.show_card_timer_check.setChecked(bool(state.show_card_timer))
            self.show_side_panel_timer_check.setChecked(bool(state.show_side_panel_timer))
            self.time_drain_review_last_check.setChecked(bool(getattr(state, "time_drain_review_last", False)))
            self.orbit_animation_check.setChecked(bool(getattr(state, "orbit_animation_enabled", True)))
            self.audio_enabled_switch.setChecked(bool(getattr(state, "audio_enabled", DEFAULT_AUDIO_ENABLED)))
            self.audio_event_files = dict(getattr(state, "audio_event_files", default_audio_event_files()) or {})
            self.audio_event_volumes = normalize_audio_event_volumes(
                getattr(state, "audio_event_volumes", default_audio_event_volumes())
            )
            if self.countdown_audio_enabled_switch is not None:
                self.countdown_audio_enabled_switch.setChecked(
                    bool(getattr(state, "countdown_audio_enabled", DEFAULT_COUNTDOWN_AUDIO_ENABLED))
                )
            self.countdown_audio_file = str(
                getattr(state, "countdown_audio_file", DEFAULT_COUNTDOWN_AUDIO_FILE)
                or DEFAULT_COUNTDOWN_AUDIO_FILE
            )
            self.countdown_audio_volume = normalize_audio_volume_percent(
                getattr(state, "countdown_audio_volume", DEFAULT_AUDIO_VOLUME_PERCENT)
            )
            if self.countdown_warning_spin is not None:
                self.countdown_warning_spin.setValue(
                    int(getattr(state, "countdown_warning_seconds", DEFAULT_COUNTDOWN_WARNING_SECONDS))
                )
            alignment_ms = int(
                getattr(state, "countdown_audio_alignment_ms", DEFAULT_COUNTDOWN_AUDIO_ALIGNMENT_MS)
            )
            if self.countdown_alignment_slider is not None:
                self.countdown_alignment_slider.setValue(alignment_ms)
            if self.countdown_alignment_spin is not None:
                self.countdown_alignment_spin.setValue(alignment_ms)
            self._update_countdown_alignment_summary()
            self._populate_audio_event_buttons(self.audio_event_files)
            self._populate_audio_volume_controls()
            self.haptics_enabled_switch.setChecked(bool(getattr(state, "haptics_enabled", True)))
            self.haptic_controller_profile = str(getattr(state, "haptic_controller_profile", "standard") or "standard")
            if self.haptic_profile_combo is not None:
                profile_index = self.haptic_profile_combo.findData(self.haptic_controller_profile)
                self.haptic_profile_combo.setCurrentIndex(max(0, profile_index))
            self.haptic_event_patterns = dict(getattr(state, "haptic_event_patterns", default_haptic_event_patterns()) or {})
            self._populate_haptic_event_combos(self.haptic_event_patterns)
            self.shortcut_bindings = self.controller.current_shortcut_bindings()
            for shortcut_key, field in self.shortcut_inputs.items():
                field.setText(self.shortcut_bindings.get(shortcut_key, self._shortcut_default(shortcut_key)))
            if self.pause_shortcut_mode_combo is not None:
                mode_index = self.pause_shortcut_mode_combo.findData(
                    normalize_pause_shortcut_mode(getattr(self.controller, "pause_shortcut_mode", PAUSE_SHORTCUT_MODE_COMBINED))
                )
                self.pause_shortcut_mode_combo.setCurrentIndex(max(0, mode_index))
            self._sync_shortcut_mode_controls()
            if bool(getattr(state, "haptics_enabled", True)) and not bool(state.visuals_enabled):
                self.vibration_only_radio.setChecked(True)
            else:
                self.display_and_vibration_radio.setChecked(True)
            self.current_theme_key = str(state.appearance_mode or "midnight")
            self.custom_colors = normalize_custom_colors(getattr(state, "custom_colors", {}) or {})
            self.visual_color_palettes = normalize_visual_color_palettes(
                getattr(self.controller, "visual_color_palettes", {}),
                legacy_colors=self.custom_colors,
            )
            self.scoreboard_colors = normalize_scoreboard_colors(
                getattr(self.controller, "scoreboard_colors", {})
            )
            self.use_custom_timer_colors = bool(getattr(state, "custom_timer_colors", False))
            self.timer_color_level = float(getattr(state, "custom_timer_color_level", 0.0) or 0.0)
            self._sync_feedback_controls()
            self._sync_visual_mode_controls()
            self._sync_theme_label()
            self.error_label.setText("")
        finally:
            self._syncing = False

    def _populate_audio_event_buttons(self, audio_event_files: dict[str, str]) -> None:
        defaults = default_audio_event_files()
        for item in HAPTIC_EVENT_OPTIONS:
            event_key = item["event"]
            normalized = self.controller.normalize_audio_feedback_file(
                str(audio_event_files.get(event_key, defaults.get(event_key, DEFAULT_AUDIO_FILE)) or "")
            )
            self.audio_event_files[event_key] = normalized
            self._refresh_audio_event_button(event_key)
        if "countdown" in self.audio_event_buttons:
            self.countdown_audio_file = self.controller.normalize_audio_feedback_file(
                self.countdown_audio_file or DEFAULT_COUNTDOWN_AUDIO_FILE
            )
            self._refresh_audio_event_button("countdown")

    def _apply_audio_menu_style(self, menu: QMenu) -> None:
        menu.setStyleSheet(
            """
            QMenu {
              background: #111a25;
              color: #edf2f8;
              border: 1px solid #35445a;
              padding: 6px;
            }
            QMenu::item {
              padding: 6px 14px;
              border-radius: 8px;
            }
            QMenu::item:selected {
              background: #356dcc;
              color: #ffffff;
            }
            QMenu::item:disabled {
              color: #6f7c8e;
              background: transparent;
            }
            QMenu::separator {
              height: 1px;
              margin: 5px 8px;
              background: #35445a;
            }
            """
        )
        palette = menu.palette()
        palette.setColor(QPalette.ColorRole.Window, QColor("#11161f"))
        palette.setColor(QPalette.ColorRole.WindowText, QColor("#edf1fb"))
        palette.setColor(QPalette.ColorRole.Base, QColor("#11161f"))
        palette.setColor(QPalette.ColorRole.Text, QColor("#edf1fb"))
        palette.setColor(QPalette.ColorRole.ButtonText, QColor("#edf1fb"))
        palette.setColor(QPalette.ColorRole.Highlight, QColor("#4a76cf"))
        palette.setColor(QPalette.ColorRole.HighlightedText, QColor("#f7f9ff"))
        palette.setColor(QPalette.ColorGroup.Disabled, QPalette.ColorRole.Text, QColor("#687387"))
        palette.setColor(QPalette.ColorGroup.Disabled, QPalette.ColorRole.WindowText, QColor("#687387"))
        menu.setPalette(palette)

    def _build_audio_picker_menu(self, event_key: str, selected_key: str) -> QMenu:
        button = self.audio_event_buttons.get(event_key)
        menu = QMenu(button)
        self._apply_audio_menu_style(menu)
        groups = list(self.controller.available_audio_feedback_groups())
        if not groups:
            empty_action = menu.addAction("No audio files available")
            empty_action.setEnabled(False)
            return menu
        for category, options in groups:
            if not options:
                continue
            category_menu = menu.addMenu(category)
            self._apply_audio_menu_style(category_menu)
            for label, file_key in options:
                action = category_menu.addAction(label)
                action.setCheckable(True)
                action.setChecked(file_key == selected_key)
                action.triggered.connect(
                    lambda _checked=False, key=event_key, selected_file=file_key: self._set_audio_event_file(key, selected_file)
                )
        return menu

    def _show_audio_picker_menu(self, event_key: str) -> None:
        button = self.audio_event_buttons.get(event_key)
        if button is None or not button.isEnabled():
            return
        menu = self._build_audio_picker_menu(event_key, self._current_audio_file_for_event(event_key))
        menu.exec(button.mapToGlobal(button.rect().bottomLeft()))

    def _current_audio_file_for_event(self, event_key: str) -> str:
        if event_key == "countdown":
            return self.controller.normalize_audio_feedback_file(
                self.countdown_audio_file or DEFAULT_COUNTDOWN_AUDIO_FILE
            )
        defaults = default_audio_event_files()
        selected = str(self.audio_event_files.get(event_key, defaults.get(event_key, DEFAULT_AUDIO_FILE)) or "")
        return self.controller.normalize_audio_feedback_file(selected)

    def _current_audio_volume_for_event(self, event_key: str) -> int:
        if event_key == "countdown":
            return normalize_audio_volume_percent(self.countdown_audio_volume)
        return normalize_audio_volume_percent(
            self.audio_event_volumes.get(event_key, DEFAULT_AUDIO_VOLUME_PERCENT)
        )

    def _populate_audio_volume_controls(self) -> None:
        for event_key, slider in self.audio_volume_sliders.items():
            slider.blockSignals(True)
            try:
                slider.setValue(self._current_audio_volume_for_event(event_key))
            finally:
                slider.blockSignals(False)
            self._refresh_audio_volume_label(event_key)

    def _refresh_audio_volume_label(self, event_key: str) -> None:
        label = self.audio_volume_labels.get(event_key)
        if label is not None:
            label.setText(f"{self._current_audio_volume_for_event(event_key)}%")

    def _on_audio_volume_changed(self, event_key: str, value: int) -> None:
        normalized = normalize_audio_volume_percent(value)
        if event_key == "countdown":
            self.countdown_audio_volume = normalized
        else:
            self.audio_event_volumes[event_key] = normalized
        self._refresh_audio_volume_label(event_key)
        if not self._syncing:
            self.audio_volume_persist_timer.start()

    def _flush_audio_volume_persist(self) -> None:
        if self._syncing or not self.audio_volume_persist_timer.isActive():
            return
        self.audio_volume_persist_timer.stop()
        self.persist_settings()

    def _audio_button_text(self, file_name: str) -> str:
        normalized = str(file_name or "").replace("\\", "/").strip()
        if normalized.startswith("audio_uploads/"):
            label = f"Uploaded / {normalized.rsplit('/', 1)[-1]}"
        elif "/" in normalized:
            parts = normalized.split("/")
            label = f"{parts[0]} / {parts[-1]}"
        else:
            label = normalized or "Choose audio clip"
        if len(label) <= 44:
            return label
        return f"{label[:41].rstrip()}..."

    def _refresh_audio_event_button(self, event_key: str) -> None:
        button = self.audio_event_buttons.get(event_key)
        if button is None:
            return
        file_name = self._current_audio_file_for_event(event_key)
        has_audio = bool(file_name)
        if has_audio:
            button.setText(self._audio_button_text(file_name))
            button.setToolTip(file_name)
        else:
            button.setText("No audio files available")
            button.setToolTip("")
        button.setEnabled(has_audio)
        if event_key == "countdown" and self.countdown_alignment_preview_button is not None:
            self.countdown_alignment_preview_button.setEnabled(has_audio)
        self._update_audio_preview_button(event_key)

    def _set_audio_event_file(self, event_key: str, file_name: str) -> None:
        normalized = self.controller.normalize_audio_feedback_file(file_name)
        if not normalized:
            return
        if event_key == "countdown":
            self.countdown_audio_file = normalized
        else:
            self.audio_event_files[event_key] = normalized
        self._refresh_audio_event_button(event_key)
        if self._syncing:
            return
        self.persist_settings()

    def _populate_haptic_event_combos(self, patterns: dict[str, str]) -> None:
        for item in HAPTIC_EVENT_OPTIONS:
            event_key = item["event"]
            combo = self.haptic_event_combos.get(event_key)
            if combo is None:
                continue
            combo.blockSignals(True)
            try:
                selected = str(patterns.get(event_key, item["default_pattern"]) or item["default_pattern"])
                index = combo.findData(selected)
                if index < 0:
                    index = combo.findData(item["default_pattern"])
                combo.setCurrentIndex(max(0, index))
            finally:
                combo.blockSignals(False)
            self._update_haptic_preview_button(event_key)

    def _populate_flag_combos(self, time_drain_flag: int, review_later_flag: int) -> None:
        self.time_drain_combo.blockSignals(True)
        self.review_later_combo.blockSignals(True)
        try:
            self.time_drain_combo.clear()
            self.review_later_combo.clear()
            for value, label in FLAG_OPTIONS:
                self.time_drain_combo.addItem(label, value)
                self.review_later_combo.addItem(label, value)
            self._apply_flag_combo_items(self.time_drain_combo)
            self._apply_flag_combo_items(self.review_later_combo)
            self.time_drain_combo.setCurrentIndex(max(0, self.time_drain_combo.findData(time_drain_flag)))
            self.review_later_combo.setCurrentIndex(max(0, self.review_later_combo.findData(review_later_flag)))
            self._update_flag_combo_style(self.time_drain_combo)
            self._update_flag_combo_style(self.review_later_combo)
        finally:
            self.time_drain_combo.blockSignals(False)
            self.review_later_combo.blockSignals(False)

    def _set_combo_data(self, combo: ScrollSafeComboBox | None, value: object) -> None:
        if combo is None:
            return
        index = combo.findData(value)
        combo.setCurrentIndex(max(0, index))

    def _sync_special_timing_controls(self) -> None:
        self._set_combo_data(
            self.special_timing_anking_mode_combo,
            getattr(self.controller, "special_timing_anking_mode", TIMER_POLICY_NORMAL),
        )
        if self.special_timing_anking_question_spin is not None:
            self.special_timing_anking_question_spin.setValue(
                max(0.0, float(getattr(self.controller, "special_timing_anking_question_extra_ms", 0)) / 1000)
            )
        if self.special_timing_anking_answer_spin is not None:
            self.special_timing_anking_answer_spin.setValue(
                max(0.0, float(getattr(self.controller, "special_timing_anking_answer_extra_ms", 15000)) / 1000)
            )

        self._set_combo_data(
            self.special_timing_typed_mode_combo,
            getattr(self.controller, "special_timing_typed_mode", TIMER_POLICY_NORMAL),
        )
        if self.special_timing_typed_question_spin is not None:
            self.special_timing_typed_question_spin.setValue(
                max(0.0, float(getattr(self.controller, "special_timing_typed_question_extra_ms", 15000)) / 1000)
            )
        if self.special_timing_typed_answer_spin is not None:
            self.special_timing_typed_answer_spin.setValue(
                max(0.0, float(getattr(self.controller, "special_timing_typed_answer_extra_ms", 0)) / 1000)
            )

        if self.special_timing_tag_input is not None:
            self.special_timing_tag_input.setText(str(getattr(self.controller, "special_timing_tag", "") or ""))
        self._set_combo_data(
            self.special_timing_tag_mode_combo,
            getattr(self.controller, "special_timing_tag_mode", TIMER_POLICY_NORMAL),
        )
        if self.special_timing_tag_question_spin is not None:
            self.special_timing_tag_question_spin.setValue(
                max(0.0, float(getattr(self.controller, "special_timing_tag_question_extra_ms", 15000)) / 1000)
            )
        if self.special_timing_tag_answer_spin is not None:
            self.special_timing_tag_answer_spin.setValue(
                max(0.0, float(getattr(self.controller, "special_timing_tag_answer_extra_ms", 15000)) / 1000)
            )

    def _sync_single_special_timer_controls(
        self,
        controls: dict[str, Any],
        rule: dict[str, Any],
    ) -> None:
        enabled = controls.get("enabled")
        question_spin = controls.get("question_spin")
        answer_spin = controls.get("answer_spin")
        question_untimed = controls.get("question_untimed")
        answer_untimed = controls.get("answer_untimed")
        tag_input = controls.get("tag")
        phase_controls = controls.get("phase_controls")
        if isinstance(enabled, QCheckBox):
            enabled.setChecked(bool(rule.get("enabled", False)))
        if isinstance(phase_controls, QWidget):
            phase_controls.setVisible(bool(rule.get("enabled", False)))
        if isinstance(question_spin, QDoubleSpinBox):
            question_spin.setValue(max(0.1, float(rule.get("question_seconds", self.question_spin.value()) or self.question_spin.value())))
        if isinstance(answer_spin, QDoubleSpinBox):
            answer_spin.setValue(max(0.1, float(rule.get("answer_seconds", self.answer_spin.value()) or self.answer_spin.value())))
        if isinstance(question_untimed, QCheckBox):
            question_untimed.setChecked(bool(rule.get("question_untimed", False)))
        if isinstance(answer_untimed, QCheckBox):
            answer_untimed.setChecked(bool(rule.get("answer_untimed", False)))
        if isinstance(question_spin, QDoubleSpinBox):
            self._on_special_phase_untimed_toggled(
                question_spin,
                bool(rule.get("question_untimed", False)),
            )
        if isinstance(answer_spin, QDoubleSpinBox):
            self._on_special_phase_untimed_toggled(
                answer_spin,
                bool(rule.get("answer_untimed", False)),
            )
        if isinstance(tag_input, QLineEdit):
            saved_tag = str(rule.get("tag", "") or "").strip()
            controls["saved_tag"] = saved_tag
            tag_input.setText(saved_tag)
            self._mark_special_timer_tag_dirty(controls)
        if "note_types" in controls:
            controls["note_types"] = [
                str(name).strip()
                for name in rule.get("note_types", [])
                if str(name).strip()
            ]
            self._update_note_type_rule_summary(controls)

    def _sync_special_timer_rule_controls(self) -> None:
        rules = dict(getattr(self.controller, "special_timer_rules", {}) or {})
        for key, controls in self.special_timer_rule_controls.items():
            self._sync_single_special_timer_controls(controls, dict(rules.get(key, {}) or {}))
        if self.special_timer_tags_enabled_check is not None:
            tags_enabled = bool(rules.get("tags_enabled", bool(rules.get("tags", []))))
            self.special_timer_tags_enabled_check.setChecked(tags_enabled)
            if self.special_timer_tags_content is not None:
                self.special_timer_tags_content.setVisible(tags_enabled)
        if self.special_timer_note_types_enabled_check is not None:
            note_types_enabled = bool(rules.get("note_types_enabled", bool(rules.get("note_types", []))))
            self.special_timer_note_types_enabled_check.setChecked(note_types_enabled)
            if self.special_timer_note_types_content is not None:
                self.special_timer_note_types_content.setVisible(note_types_enabled)
        if self.special_timer_note_types_layout is not None:
            for controls in list(self.special_timer_note_type_controls):
                panel = controls.get("panel")
                if panel is not None:
                    panel.deleteLater()
            self.special_timer_note_type_controls.clear()
            note_type_rules = rules.get("note_types", []) if isinstance(rules.get("note_types"), list) else []
            for rule in note_type_rules:
                if not isinstance(rule, dict):
                    continue
                panel = self._build_absolute_timer_rule_panel(
                    self.special_timer_note_types_layout.parentWidget(),
                    "note_type",
                    "note type rule",
                    "Applies an exact timer to cards created from any selected note type.",
                    note_types=[str(name) for name in rule.get("note_types", [])],
                )
                self.special_timer_note_types_layout.insertWidget(
                    max(0, self.special_timer_note_types_layout.count() - 1),
                    panel,
                )
                self._sync_single_special_timer_controls(self.special_timer_note_type_controls[-1], dict(rule))
        self._sync_time_drain_override_dependencies()
        if self.special_timer_tags_layout is None:
            return
        for controls in list(self.special_timer_tag_controls):
            panel = controls.get("panel")
            if panel is not None:
                panel.deleteLater()
        self.special_timer_tag_controls.clear()
        for rule in rules.get("tags", []) if isinstance(rules.get("tags"), list) else []:
            panel = self._build_absolute_timer_rule_panel(
                self.special_timer_tags_layout.parentWidget(),
                "tag",
                "tag rule",
                "Applies an exact timer to cards carrying this tag.",
                tag=str(rule.get("tag", "") or ""),
            )
            self.special_timer_tags_layout.insertWidget(max(0, self.special_timer_tags_layout.count() - 1), panel)
            self._sync_single_special_timer_controls(self.special_timer_tag_controls[-1], dict(rule))

    def _special_timer_rule_from_controls(self, controls: dict[str, Any]) -> dict[str, Any]:
        enabled = controls.get("enabled")
        question_spin = controls.get("question_spin")
        answer_spin = controls.get("answer_spin")
        question_untimed = controls.get("question_untimed")
        answer_untimed = controls.get("answer_untimed")
        result: dict[str, Any] = {
            "enabled": bool(isinstance(enabled, QCheckBox) and enabled.isChecked()),
            "question_seconds": float(question_spin.value()) if isinstance(question_spin, QDoubleSpinBox) else float(self.question_spin.value()),
            "answer_seconds": float(answer_spin.value()) if isinstance(answer_spin, QDoubleSpinBox) else float(self.answer_spin.value()),
            "question_untimed": bool(isinstance(question_untimed, QCheckBox) and question_untimed.isChecked()),
            "answer_untimed": bool(isinstance(answer_untimed, QCheckBox) and answer_untimed.isChecked()),
        }
        tag_input = controls.get("tag")
        if isinstance(tag_input, QLineEdit):
            result["tag"] = str(controls.get("saved_tag", "") or "").strip()
        if "note_types" in controls:
            result["note_types"] = list(controls.get("note_types", []))
        return result

    def _current_special_timer_rules(self) -> dict[str, Any]:
        existing = dict(getattr(self.controller, "special_timer_rules", {}) or {})
        result = {
            "anking_one_by_one": dict(existing.get("anking_one_by_one", {}) or {}),
            "typed_answer": dict(existing.get("typed_answer", {}) or {}),
            "time_drain_flag": dict(existing.get("time_drain_flag", {}) or {}),
            "note_types_enabled": bool(existing.get("note_types_enabled", bool(existing.get("note_types", [])))),
            "note_types": list(existing.get("note_types", []) or []),
            "tags_enabled": bool(existing.get("tags_enabled", bool(existing.get("tags", [])))),
            "tags": list(existing.get("tags", []) or []),
            **(self.deck_timer_editor.values() if getattr(self, "deck_timer_editor", None) is not None else {"decks_enabled": bool(existing.get("decks_enabled", False)), "decks": list(existing.get("decks", []))}),
        }
        for key, controls in self.special_timer_rule_controls.items():
            result[key] = self._special_timer_rule_from_controls(controls)
        if self.special_timer_tags_layout is not None:
            result["tags_enabled"] = bool(
                self.special_timer_tags_enabled_check is not None
                and self.special_timer_tags_enabled_check.isChecked()
            )
            result["tags"] = [
                rule
                for controls in self.special_timer_tag_controls
                if (rule := self._special_timer_rule_from_controls(controls)).get("tag")
            ]
        if self.special_timer_note_types_layout is not None:
            result["note_types_enabled"] = bool(
                self.special_timer_note_types_enabled_check is not None
                and self.special_timer_note_types_enabled_check.isChecked()
            )
            result["note_types"] = [
                rule
                for controls in self.special_timer_note_type_controls
                if (rule := self._special_timer_rule_from_controls(controls)).get("note_types")
            ]
        return result

    def _sync_time_drain_override_dependencies(self, _checked: bool | None = None) -> None:
        controls = self.special_timer_rule_controls.get("time_drain_flag", {})
        enabled_control = controls.get("enabled")
        if isinstance(enabled_control, QCheckBox):
            override_enabled = enabled_control.isChecked()
        else:
            rules = dict(getattr(self.controller, "special_timer_rules", {}) or {})
            override_enabled = bool(
                dict(rules.get("time_drain_flag", {}) or {}).get("enabled", False)
            )
        if hasattr(self, "time_drain_review_last_check"):
            self.time_drain_review_last_check.setEnabled(not override_enabled)
        if hasattr(self, "time_drain_review_last_block"):
            self.time_drain_review_last_block.setEnabled(not override_enabled)

    def _flag_option_color(self, value: int) -> str:
        return self.flag_palette.get(int(value), self.flag_palette[0])

    def _flag_icon(self, color_hex: str) -> QIcon:
        pixmap = QPixmap(14, 14)
        pixmap.fill(Qt.GlobalColor.transparent)
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setPen(QPen(QColor(255, 255, 255, 80), 1))
        painter.setBrush(QColor(color_hex))
        painter.drawEllipse(1, 1, 12, 12)
        painter.end()
        return QIcon(pixmap)

    def _apply_flag_combo_items(self, combo: QComboBox) -> None:
        for index in range(combo.count()):
            value = int(combo.itemData(index) or 0)
            color_hex = self._flag_option_color(value)
            combo.setItemData(index, color_hex, Qt.ItemDataRole.UserRole + 1)
            combo.setItemData(index, self._flag_icon(color_hex), Qt.ItemDataRole.DecorationRole)
            combo.setItemData(index, QBrush(QColor(color_hex)), Qt.ItemDataRole.ForegroundRole)
            background = QColor(color_hex)
            background.setAlpha(34 if value > 0 else 18)
            combo.setItemData(index, QBrush(background), Qt.ItemDataRole.BackgroundRole)

    def _flag_combo_stylesheet(self, color_hex: str) -> str:
        border = QColor(color_hex)
        if not border.isValid():
            border = QColor("#526178")
        border_str = border.name()
        return f"""
            QComboBox#{'{name}'} {{
              min-height: 34px;
              padding: 3px 9px;
              border-radius: 8px;
              border: 1px solid {border_str};
              background: #0d151f;
              color: #edf2f8;
              font-size: 12px;
              font-weight: 600;
            }}
            QComboBox#{'{name}'}:hover {{
              border-color: {border_str};
            }}
            QComboBox#{'{name}'}:focus {{
              border-color: {border_str};
            }}
            QComboBox#{'{name}'}::drop-down {{
              border: none;
              width: 22px;
              background: transparent;
            }}
        """

    def _update_flag_combo_style(self, combo: QComboBox) -> None:
        color_hex = str(combo.currentData(Qt.ItemDataRole.UserRole + 1) or self._flag_option_color(0))
        combo.setStyleSheet(self._flag_combo_stylesheet(color_hex).replace("{name}", combo.objectName()))

    def _on_flag_combo_changed(self) -> None:
        sender = self.sender()
        if isinstance(sender, QComboBox):
            self._update_flag_combo_style(sender)
        self.persist_settings()

    def _on_audio_enabled_toggled(self, checked: bool) -> None:
        if self._syncing:
            return
        self._sync_theme_label()
        self.persist_settings()

    def _on_countdown_audio_changed(self, _value: Any = None) -> None:
        if not self._syncing:
            self.persist_settings()

    def _on_countdown_alignment_slider_changed(self, value: int) -> None:
        if self.countdown_alignment_spin is not None and self.countdown_alignment_spin.value() != int(value):
            self.countdown_alignment_spin.blockSignals(True)
            try:
                self.countdown_alignment_spin.setValue(int(value))
            finally:
                self.countdown_alignment_spin.blockSignals(False)
        self._on_countdown_audio_changed()

    def _on_countdown_alignment_spin_changed(self, value: int) -> None:
        if self.countdown_alignment_slider is not None and self.countdown_alignment_slider.value() != int(value):
            self.countdown_alignment_slider.blockSignals(True)
            try:
                self.countdown_alignment_slider.setValue(int(value))
            finally:
                self.countdown_alignment_slider.blockSignals(False)
        self._update_countdown_alignment_summary()
        self._on_countdown_audio_changed()

    def _update_countdown_alignment_summary(self) -> None:
        if self.countdown_alignment_summary is None:
            return
        alignment_ms = int(
            self.countdown_alignment_spin.value()
            if self.countdown_alignment_spin is not None
            else DEFAULT_COUNTDOWN_AUDIO_ALIGNMENT_MS
        )
        if alignment_ms <= 0:
            self.countdown_alignment_summary.setText(
                "The clip begins on each whole-second mark (0 ms sync point)."
            )
            return
        self.countdown_alignment_summary.setText(
            f"The clip begins {alignment_ms} ms early so its {alignment_ms} ms point lands on each whole-second mark."
        )

    def _update_audio_preview_button(self, event_key: str) -> None:
        button = self.audio_preview_buttons.get(event_key)
        if button is None:
            return
        button.setEnabled(bool(self._current_audio_file_for_event(event_key)))

    def _upload_audio_feedback(self, event_key: str) -> None:
        self.error_label.setText("")
        source_path, _selected_filter = QFileDialog.getOpenFileName(
            self,
            "Import Audio Feedback",
            "",
            "Audio Files (*.aac *.flac *.m4a *.mp3 *.oga *.ogg *.opus *.wav)",
        )
        if not source_path:
            return
        try:
            imported_key = self.controller.import_audio_feedback_file(source_path)
        except Exception as exc:
            self.error_label.setText(str(exc) or "Audio import failed.")
            return

        if event_key == "countdown":
            self.countdown_audio_file = imported_key
        else:
            self.audio_event_files[event_key] = imported_key
        self._populate_audio_event_buttons(self.audio_event_files)
        self.persist_settings()

    def _preview_audio_feedback(self, event_key: str) -> None:
        self.error_label.setText("")
        file_name = self._current_audio_file_for_event(event_key)
        if not file_name:
            self.error_label.setText("Choose an audio file first.")
            return
        volume_percent = self._current_audio_volume_for_event(event_key)
        if event_key == "countdown":
            played = self.controller.preview_countdown_audio(file_name, volume_percent)
        else:
            played = self.controller.preview_audio_feedback(file_name, volume_percent)
        if not played:
            self.error_label.setText("Audio preview could not be played from the settings screen.")

    def _open_audio_diagnostics(self, _checked: bool = False) -> None:
        self._flush_audio_volume_persist()
        AudioDiagnosticsDialog(self).exec()

    def _open_countdown_sync_editor(self, _checked: bool = False) -> None:
        self.error_label.setText("")
        file_name = self._current_audio_file_for_event("countdown")
        if not file_name:
            self.error_label.setText("Choose a countdown cue first.")
            return
        audio_path = self.controller.audio_feedback_path(file_name)
        if not audio_path:
            self.error_label.setText("The selected countdown cue could not be found.")
            return
        volume_percent = self._current_audio_volume_for_event("countdown")
        self.controller.prepare_countdown_audio_preview(file_name, volume_percent)
        palette = {
            **theme_default_colors(self.current_theme_key),
            **normalize_custom_colors(self.custom_colors),
        }
        warning_color = (
            adjust_hex_toward_endpoint(palette["red"], self.timer_color_level)
            if self.use_custom_timer_colors
            else "#ff6f96"
        )
        dialog = CountdownSyncPointDialog(
            self.controller,
            audio_key=file_name,
            audio_label=self.controller.audio_feedback_label(file_name),
            audio_path=audio_path,
            warning_seconds=(
                self.countdown_warning_spin.value()
                if self.countdown_warning_spin is not None
                else DEFAULT_COUNTDOWN_WARNING_SECONDS
            ),
            alignment_ms=(
                self.countdown_alignment_spin.value()
                if self.countdown_alignment_spin is not None
                else DEFAULT_COUNTDOWN_AUDIO_ALIGNMENT_MS
            ),
            volume_percent=volume_percent,
            timer_colors={"red": warning_color},
            parent=self,
        )
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return
        if self.countdown_alignment_spin is not None:
            self.countdown_alignment_spin.setValue(dialog.accepted_alignment_ms)
        self._update_countdown_alignment_summary()
        self.persist_settings()

    def _is_vibration_only_selected(self) -> bool:
        return bool(getattr(self, "haptics_enabled_switch", None) and self.haptics_enabled_switch.isChecked() and self.vibration_only_radio.isChecked())

    def _update_haptic_preview_button(self, event_key: str) -> None:
        combo = self.haptic_event_combos.get(event_key)
        button = self.haptic_preview_buttons.get(event_key)
        if combo is None or button is None:
            return
        button.setEnabled(str(combo.currentData() or "") != HAPTIC_PATTERN_OFF)

    def _sync_feedback_controls(self) -> None:
        haptics_enabled = bool(getattr(self, "haptics_enabled_switch", None) and self.haptics_enabled_switch.isChecked())
        if getattr(self, "feedback_mode_group", None) is not None:
            self.feedback_mode_group.setEnabled(haptics_enabled)
        if getattr(self, "appearance_section", None) is not None:
            self.appearance_section.setEnabled(not self._is_vibration_only_selected())

    def _on_vibration_enabled_toggled(self, checked: bool) -> None:
        if self._syncing:
            return
        if not checked and self.vibration_only_radio.isChecked():
            self._syncing = True
            try:
                self.display_and_vibration_radio.setChecked(True)
            finally:
                self._syncing = False
        self._sync_feedback_controls()
        self._sync_theme_label()
        self.persist_settings()

    def _on_feedback_mode_changed(self, checked: bool) -> None:
        if self._syncing or not checked:
            return
        self._sync_feedback_controls()
        self._sync_theme_label()
        self.persist_settings()

    def _on_haptic_profile_changed(self) -> None:
        if self.haptic_profile_combo is not None:
            self.haptic_controller_profile = str(self.haptic_profile_combo.currentData() or "standard")
        if self._syncing:
            return
        self.haptic_event_patterns = default_haptic_event_patterns_for_profile(self.haptic_controller_profile)
        self._populate_haptic_event_combos(self.haptic_event_patterns)
        self.persist_settings()

    def _on_haptic_pattern_changed(self, event_key: str) -> None:
        self._update_haptic_preview_button(event_key)
        if self._syncing:
            return
        self.persist_settings()

    def _preview_haptic_feedback(self, event_key: str) -> None:
        self.error_label.setText("")
        combo = self.haptic_event_combos.get(event_key)
        if combo is None:
            return
        pattern_key = str(combo.currentData() or "")
        self._preview_haptic_pattern_key(pattern_key)

    def _preview_haptic_pattern_key(self, pattern_key: str) -> None:
        self.error_label.setText("")
        if not pattern_key or pattern_key == HAPTIC_PATTERN_OFF:
            self.error_label.setText("This pattern is set to Off, so there is nothing to preview.")
            return
        if not self.controller.preview_haptic_pattern(pattern_key):
            self.error_label.setText(
                "No haptics-capable controller is available. For browser rumble, open Settings while a Speed Streak review panel is active."
            )

    def persist_settings(self) -> None:
        if self._syncing:
            return
        time_drain_flag = int(self.time_drain_combo.currentData() or 0)
        review_later_flag = int(self.review_later_combo.currentData() or 0)
        if time_drain_flag > 0 and review_later_flag > 0 and time_drain_flag == review_later_flag:
            self.error_label.setText("Time Drain and Review Later cannot use the same flag.")
            return
        self.error_label.setText("")
        audio_enabled = bool(self.audio_enabled_switch.isChecked())
        audio_event_files = dict(self.audio_event_files)
        audio_event_volumes = normalize_audio_event_volumes(self.audio_event_volumes)
        for item in HAPTIC_EVENT_OPTIONS:
            event_key = item["event"]
            if event_key in self.audio_event_buttons:
                audio_event_files[event_key] = self._current_audio_file_for_event(event_key)
        self.audio_event_files = audio_event_files
        self.audio_event_volumes = audio_event_volumes
        selected_audio_file = next((file_name for file_name in audio_event_files.values() if file_name), DEFAULT_AUDIO_FILE)
        countdown_audio_enabled = bool(
            self.countdown_audio_enabled_switch.isChecked()
            if self.countdown_audio_enabled_switch is not None
            else DEFAULT_COUNTDOWN_AUDIO_ENABLED
        )
        countdown_audio_file = self._current_audio_file_for_event("countdown")
        countdown_audio_volume = self._current_audio_volume_for_event("countdown")
        countdown_warning_seconds = int(
            self.countdown_warning_spin.value()
            if self.countdown_warning_spin is not None
            else DEFAULT_COUNTDOWN_WARNING_SECONDS
        )
        countdown_audio_alignment_ms = int(
            self.countdown_alignment_spin.value()
            if self.countdown_alignment_spin is not None
            else DEFAULT_COUNTDOWN_AUDIO_ALIGNMENT_MS
        )
        haptics_enabled = bool(self.haptics_enabled_switch.isChecked())
        haptic_controller_profile = str(self.haptic_profile_combo.currentData() or "standard") if self.haptic_profile_combo is not None else "standard"
        self.haptic_controller_profile = haptic_controller_profile
        haptic_event_patterns = dict(self.haptic_event_patterns)
        for item in HAPTIC_EVENT_OPTIONS:
            event_key = item["event"]
            if event_key in self.haptic_event_combos:
                haptic_event_patterns[event_key] = str(
                    self.haptic_event_combos[event_key].currentData() or item["default_pattern"]
                )
        self.haptic_event_patterns = haptic_event_patterns
        shortcut_bindings = {
            item["key"]: normalize_shortcut_value(
                self.shortcut_inputs[item["key"]].text() if item["key"] in self.shortcut_inputs else "",
                self._shortcut_default(str(item["key"])),
            )
            for item in SHORTCUT_OPTIONS
        }
        self.shortcut_bindings = shortcut_bindings
        visuals_enabled = not (haptics_enabled and self.vibration_only_radio.isChecked())
        visual_mode = str(self.visual_mode_combo.currentData() or VISUAL_MODE_SPHERE)
        # Preserve the side-panel resource choice when unrelated Settings are
        # changed. Visual modes with a fixed renderer still normalize below.
        render_mode = str(getattr(self.controller, "render_mode", RENDER_MODE_WEBGL) or RENDER_MODE_WEBGL)
        if visual_mode == VISUAL_MODE_LIGHTWEIGHT_ROWS:
            render_mode = RENDER_MODE_ULTRA_LOW_RESOURCE
        elif visual_mode == VISUAL_MODE_NUMBER_ONLY:
            render_mode = RENDER_MODE_ULTRA_LOW_RESOURCE
        elif visual_mode == VISUAL_MODE_CRYSTAL_REACTOR:
            render_mode = RENDER_MODE_WEBGL
        self.controller.apply_settings_from_dialog(
            timer_number_mode_value=str(self.timer_number_mode_combo.currentData() or "decimal"),
            card_timer_number_mode_value=str(self.card_timer_number_mode_combo.currentData() or "decimal"),
            pause_answer_timer=self.pause_answer_timer_check.isChecked(),
            boost_earning_ratings=[rating for rating, check in self.boost_rating_checks.items() if check.isChecked()],
            question_seconds=float(self.question_spin.value()),
            answer_seconds=float(self.answer_spin.value()),
            free_first_card_on_review_entry=bool(
                self.free_first_card_on_review_entry_check.isChecked()
                if self.free_first_card_on_review_entry_check is not None
                else True
            ),
            answer_timeout_breaks_streak=bool(
                self.answer_timeout_breaks_streak_check.isChecked()
                if self.answer_timeout_breaks_streak_check is not None
                else True
            ),
            gameplay_mode=self._current_gameplay_mode(),
            no_pause_mode=bool(
                self.no_pause_mode_check.isChecked() if self.no_pause_mode_check is not None else False
            ),
            no_undo_mode=bool(
                self.no_undo_mode_check.isChecked() if self.no_undo_mode_check is not None else False
            ),
            show_focus_mode_toggles=bool(
                self.show_focus_mode_toggles_check.isChecked()
                if self.show_focus_mode_toggles_check is not None
                else True
            ),
            boost_seconds=float(
                self.boost_seconds_spin.value() if self.boost_seconds_spin is not None else 10.0
            ),
            max_boost_charges=int(
                self.max_boost_charges_spin.value() if self.max_boost_charges_spin is not None else 5
            ),
            starting_boost_charges=int(
                self.starting_boost_charges_spin.value() if self.starting_boost_charges_spin is not None else 3
            ),
            cards_per_boost_charge=int(
                self.cards_per_boost_charge_spin.value() if self.cards_per_boost_charge_spin is not None else 10
            ),
            time_drain_flag=time_drain_flag,
            time_drain_review_last=bool(self.time_drain_review_last_check.isChecked()),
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
            show_card_timer=bool(self.show_card_timer_check.isChecked()),
            show_side_panel_timer=bool(self.show_side_panel_timer_check.isChecked()),
            side_panel_enabled=bool(
                self.side_panel_enabled_check.isChecked()
                if self.side_panel_enabled_check is not None
                else False
            ),
            resume_run_after_restart=bool(
                self.resume_run_after_restart_check.isChecked()
                if self.resume_run_after_restart_check is not None
                else False
            ),
            scoreboard_layout=str(
                self.scoreboard_layout_combo.currentData()
                if self.scoreboard_layout_combo is not None
                else SCOREBOARD_LAYOUT_BEST_ONLY
            ),
            scoreboard_list_mode=scoreboard_list_mode_for_layout(
                str(
                    self.scoreboard_layout_combo.currentData()
                    if self.scoreboard_layout_combo is not None
                    else SCOREBOARD_LAYOUT_BEST_ONLY
                ),
                str(
                    self.scoreboard_list_mode_combo.currentData()
                    if self.scoreboard_list_mode_combo is not None
                    else SCOREBOARD_LIST_BEST
                ),
            ),
            scoreboard_order=str(
                self.scoreboard_order_combo.currentData()
                if self.scoreboard_order_combo is not None
                else SCOREBOARD_ORDER_RANKED
            ),
            scoreboard_purity=str(
                self.scoreboard_purity_combo.currentData()
                if self.scoreboard_purity_combo is not None
                else SCOREBOARD_PURITY_ALL
            ),
            scoreboard_celebration_enabled=bool(
                self.scoreboard_celebration_check.isChecked()
                if self.scoreboard_celebration_check is not None
                else True
            ),
            scoreboard_show_best_label=bool(
                self.scoreboard_show_best_label_check.isChecked()
                if self.scoreboard_show_best_label_check is not None
                else True
            ),
            scoreboard_text_size=int(self.scoreboard_text_size_spin.value() if self.scoreboard_text_size_spin is not None else 100),
            sprint_text_size=int(self.sprint_text_size_spin.value() if self.sprint_text_size_spin is not None else 100),
            sprint_time_enabled=bool(self.sprint_time_enabled_check.isChecked() if self.sprint_time_enabled_check is not None else False),
            sprint_show_prior=bool(self.sprint_show_prior_check.isChecked() if self.sprint_show_prior_check is not None else False),
            sprint_show_record=bool(self.sprint_show_record_check.isChecked() if self.sprint_show_record_check is not None else True),
            sprint_record_mode=str(self.sprint_record_mode_combo.currentData() if self.sprint_record_mode_combo is not None else "today"),
            sprint_undo_allowed=bool(self.sprint_undo_rule_combo.currentData() if self.sprint_undo_rule_combo is not None else True),
            sprint_show_title=bool(self.sprint_show_title_check.isChecked() if self.sprint_show_title_check is not None else False),
            sprint_show_record_label=bool(self.sprint_show_record_label_check.isChecked() if self.sprint_show_record_label_check is not None else False),
            display_mode=str(self.display_mode_combo.currentData() or DISPLAY_MODE_INLINE),
            visual_mode=visual_mode,
            sphere_mode=str(self.sphere_mode_combo.currentData() or SPHERE_MODE_DEFAULT),
            render_mode=render_mode,
            crystal_color_mode=str(
                self.crystal_color_mode_combo.currentData()
                if self.crystal_color_mode_combo is not None
                else getattr(self.controller, "crystal_color_mode", CRYSTAL_COLOR_MODE_CORE)
            ),
            orbit_animation_enabled=(visual_mode != VISUAL_MODE_NUMBER_ONLY),
            reduced_motion_enabled=(visual_mode in {VISUAL_MODE_LIGHTWEIGHT_ROWS, VISUAL_MODE_NUMBER_ONLY}),
            visuals_enabled=visuals_enabled,
            custom_timer_colors=bool(self.use_custom_timer_colors),
            custom_timer_color_level=float(self.timer_color_level),
            appearance_mode=self.current_theme_key,
            custom_colors=dict(self.custom_colors),
            visual_color_palettes={
                visual: dict(palette)
                for visual, palette in self.visual_color_palettes.items()
            },
            shortcut_bindings=shortcut_bindings,
            pause_shortcut_mode=self._current_pause_shortcut_mode(),
            special_timing_anking_mode=str(
                self.special_timing_anking_mode_combo.currentData()
                if self.special_timing_anking_mode_combo is not None
                else getattr(self.controller, "special_timing_anking_mode", TIMER_POLICY_NORMAL)
            ),
            special_timing_anking_question_extra_seconds=float(
                self.special_timing_anking_question_spin.value()
                if self.special_timing_anking_question_spin is not None
                else float(getattr(self.controller, "special_timing_anking_question_extra_ms", 0)) / 1000
            ),
            special_timing_anking_answer_extra_seconds=float(
                self.special_timing_anking_answer_spin.value()
                if self.special_timing_anking_answer_spin is not None
                else float(getattr(self.controller, "special_timing_anking_answer_extra_ms", 15000)) / 1000
            ),
            special_timing_typed_mode=str(
                self.special_timing_typed_mode_combo.currentData()
                if self.special_timing_typed_mode_combo is not None
                else getattr(self.controller, "special_timing_typed_mode", TIMER_POLICY_NORMAL)
            ),
            special_timing_typed_question_extra_seconds=float(
                self.special_timing_typed_question_spin.value()
                if self.special_timing_typed_question_spin is not None
                else float(getattr(self.controller, "special_timing_typed_question_extra_ms", 15000)) / 1000
            ),
            special_timing_typed_answer_extra_seconds=float(
                self.special_timing_typed_answer_spin.value()
                if self.special_timing_typed_answer_spin is not None
                else float(getattr(self.controller, "special_timing_typed_answer_extra_ms", 0)) / 1000
            ),
            special_timing_tag=str(
                self.special_timing_tag_input.text()
                if self.special_timing_tag_input is not None
                else str(getattr(self.controller, "special_timing_tag", "") or "")
            ),
            special_timing_tag_mode=str(
                self.special_timing_tag_mode_combo.currentData()
                if self.special_timing_tag_mode_combo is not None
                else getattr(self.controller, "special_timing_tag_mode", TIMER_POLICY_NORMAL)
            ),
            special_timing_tag_question_extra_seconds=float(
                self.special_timing_tag_question_spin.value()
                if self.special_timing_tag_question_spin is not None
                else float(getattr(self.controller, "special_timing_tag_question_extra_ms", 15000)) / 1000
            ),
            special_timing_tag_answer_extra_seconds=float(
                self.special_timing_tag_answer_spin.value()
                if self.special_timing_tag_answer_spin is not None
                else float(getattr(self.controller, "special_timing_tag_answer_extra_ms", 15000)) / 1000
            ),
            special_timer_rules=self._current_special_timer_rules(),
            block_answer_keys_while_paused=bool(
                self.block_answer_keys_while_paused_check.isChecked()
                if self.block_answer_keys_while_paused_check is not None
                else False
            ),
        )
        self._sync_theme_label()

    def _sync_theme_label(self) -> None:
        theme = next(((key, theme_label, top, bottom) for key, theme_label, top, bottom in THEMES if key == self.current_theme_key), None)
        label = theme[1] if theme else "Midnight"
        self.appearance_value.setText(f"Theme: {label}")
        visual_mode = str(
            getattr(self.visual_mode_combo, "currentData", lambda: VISUAL_MODE_SPHERE)()
            or VISUAL_MODE_SPHERE
        )
        visual_palette = self.visual_color_palettes.get(visual_mode, {})
        resolved_colors = {
            **theme_default_colors(self.current_theme_key),
            **normalize_color_overrides(visual_palette),
        }
        if theme:
            for color_key, swatch in self.preview_swatches.items():
                if isinstance(swatch, OrbPreviewButton):
                    swatch.set_preview(resolved_colors[color_key])
                else:
                    swatch.setProperty("speedStreakColorSample", True)
                    swatch.setStyleSheet(f"background: {resolved_colors[color_key]};")

    def set_theme(self, theme_key: str) -> None:
        self.current_theme_key = str(theme_key or "midnight")
        self._sync_theme_label()
        self.persist_settings()

    def _on_visual_mode_changed(self) -> None:
        visual_mode = str(
            getattr(self.visual_mode_combo, "currentData", lambda: VISUAL_MODE_SPHERE)()
            or VISUAL_MODE_SPHERE
        )
        if (
            visual_mode in {VISUAL_MODE_SINGULARITY, VISUAL_MODE_PRISM_GATE}
            and getattr(self.controller, "visual_mode", VISUAL_MODE_SPHERE) != visual_mode
        ):
            self.controller.render_mode = RENDER_MODE_LOW_RESOURCE
        self._sync_visual_mode_controls()
        self.persist_settings()

    def _on_side_panel_toggled(self) -> None:
        self._sync_side_panel_controls()
        self.persist_settings()

    def _sync_side_panel_controls(self) -> None:
        side_panel_enabled = bool(
            self.side_panel_enabled_check.isChecked()
            if self.side_panel_enabled_check is not None
            else True
        )
        if self.display_mode_combo is not None:
            self.display_mode_combo.setEnabled(side_panel_enabled)
        if self.display_mode_row is not None:
            self.display_mode_row.setProperty("disabled", "false" if side_panel_enabled else "true")
            self.display_mode_row.setEnabled(side_panel_enabled)
            self.display_mode_row.style().unpolish(self.display_mode_row)
            self.display_mode_row.style().polish(self.display_mode_row)
            self.display_mode_row.update()

    def _sync_visual_mode_controls(self) -> None:
        visual_mode = str(getattr(self.visual_mode_combo, "currentData", lambda: VISUAL_MODE_SPHERE)() or VISUAL_MODE_SPHERE)
        sphere_selected = visual_mode == VISUAL_MODE_SPHERE
        self.prism_gate_note.setVisible(visual_mode == VISUAL_MODE_PRISM_GATE)
        singularity_selected = visual_mode == VISUAL_MODE_SINGULARITY
        crystal_selected = visual_mode == VISUAL_MODE_CRYSTAL_REACTOR
        rows_selected = visual_mode == VISUAL_MODE_LIGHTWEIGHT_ROWS
        if getattr(self, "sphere_settings_group", None) is not None:
            self.sphere_settings_group.setVisible(sphere_selected)
        if getattr(self, "brick_mode_note", None) is not None:
            self.brick_mode_note.setVisible(rows_selected)
        if getattr(self, "crystal_mode_note", None) is not None:
            self.crystal_mode_note.setVisible(crystal_selected)
        if getattr(self, "singularity_mode_note", None) is not None:
            self.singularity_mode_note.setVisible(singularity_selected)

    def open_theme_picker(self) -> None:
        if self._is_vibration_only_selected():
            return
        picker = ThemePickerDialog(self)
        picker.exec()

    def open_color_picker(self, focus_visual: str = "") -> None:
        if self._is_vibration_only_selected():
            return
        picker = VisualColorCustomizerDialog(self, focus_visual=focus_visual)
        picker.exec()

    def set_visual_color_palettes(
        self,
        palettes: dict[str, dict[str, str]],
        *,
        crystal_color_mode: str,
    ) -> None:
        self.visual_color_palettes = normalize_visual_color_palettes(palettes)
        if self.crystal_color_mode_combo is not None:
            normalized_mode = (
                CRYSTAL_COLOR_MODE_ANSWER
                if normalize_crystal_color_mode(crystal_color_mode) == CRYSTAL_COLOR_MODE_ANSWER
                else CRYSTAL_COLOR_MODE_CORE
            )
            index = self.crystal_color_mode_combo.findData(normalized_mode)
            self.crystal_color_mode_combo.blockSignals(True)
            try:
                self.crystal_color_mode_combo.setCurrentIndex(max(0, index))
            finally:
                self.crystal_color_mode_combo.blockSignals(False)
        self.persist_settings()

    def preview_scoreboard_colors(self, colors: dict[str, str]) -> None:
        self.controller.preview_scoreboard_colors(normalize_scoreboard_colors(colors))

    def set_scoreboard_colors(self, colors: dict[str, str]) -> None:
        self.scoreboard_colors = normalize_scoreboard_colors(colors)
        self.controller.save_scoreboard_colors(self.scoreboard_colors)

    def cancel_scoreboard_color_preview(self) -> None:
        self.controller.cancel_scoreboard_color_preview()

    def set_custom_colors(
        self,
        custom_colors: dict[str, str],
        use_custom_timer_colors: bool,
        timer_color_level: float,
        *,
        crystal_color_mode: str | None = None,
    ) -> None:
        self.custom_colors = normalize_custom_colors(custom_colors)
        self.use_custom_timer_colors = bool(use_custom_timer_colors)
        self.timer_color_level = max(-1.0, min(1.0, float(timer_color_level)))
        if crystal_color_mode is not None and self.crystal_color_mode_combo is not None:
            index = self.crystal_color_mode_combo.findData(
                normalize_crystal_color_mode(crystal_color_mode)
            )
            self.crystal_color_mode_combo.blockSignals(True)
            try:
                self.crystal_color_mode_combo.setCurrentIndex(max(0, index))
            finally:
                self.crystal_color_mode_combo.blockSignals(False)
        self._sync_theme_label()
        self.persist_settings()

    def open_review_later_manager(self) -> None:
        self.controller.open_review_later_manager_from_dialog()
        self.close()

    def open_stats(self) -> None:
        self.controller.open_stats_from_dialog()

    def reset_defaults(self) -> None:
        decision = QMessageBox.question(
            self,
            "Confirm Default Settings",
            "Reset all Speed Streak settings, including feedback choices and saved orb colors, back to their defaults?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if decision != QMessageBox.StandardButton.Yes:
            return
        self.controller.reset_defaults_from_dialog()
        self.sync_from_state()

    def reset_game(self) -> None:
        decision = QMessageBox.question(
            self,
            "Confirm Reset Game",
            "Reset the current Speed Streak game state and progress?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if decision != QMessageBox.StandardButton.Yes:
            return
        self.controller.reset_game_from_dialog()
        self.sync_from_state()

    def delete_best_run(self) -> None:
        best = int(self.controller.stats_store.best_speed_streak() or 0)
        if best <= 0:
            QMessageBox.information(self, "Streak Records", "There is no completed best streak to delete.")
            return
        decision = QMessageBox.question(
            self,
            "Delete Best Streak",
            f"Delete the completed {best}-card best streak? The next-best remaining streak will become the record.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if decision != QMessageBox.StandardButton.Yes:
            return
        self.controller.delete_best_run_from_dialog()

    def reset_run_history(self) -> None:
        decision = QMessageBox.question(
            self,
            "Reset Streak Records",
            "Delete every completed streak record? The current live streak, review statistics, and persistence preference will not be changed.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if decision != QMessageBox.StandardButton.Yes:
            return
        deleted = int(self.controller.reset_run_history_from_dialog() or 0)
        QMessageBox.information(
            self,
            "Streak Records Reset",
            f"Deleted {deleted} completed streak record{'s' if deleted != 1 else ''}.",
        )

    def apply_test_streak(self) -> None:
        if self.test_streak_spin is None:
            return
        self.controller.set_test_streak_from_dialog(int(self.test_streak_spin.value()))
        self.sync_from_state()

    def apply_test_streak_value(self, streak: int) -> None:
        if self.test_streak_spin is None:
            return
        self.test_streak_spin.setValue(int(streak))
        self.apply_test_streak()

def settings_dialog_is_visible() -> bool:
    return _dialog is not None and _dialog.isVisible()


def open_settings_dialog(
    controller: Any,
    *,
    shortcut_key: str = "",
    time_boost_setting: str = "",
    run_scores: bool = False,
    countdown_audio: bool = False,
    settings_page: str = "",
    color_visual: str = "",
    sprint_timer: bool = False,
) -> None:
    global _dialog
    if _dialog is not None:
        try:
            _dialog.controller = controller
            _dialog.sync_from_state()
            _dialog.show()
            _dialog.raise_()
            _dialog.activateWindow()
            if settings_page:
                _dialog._select_settings_page(settings_page)
            if shortcut_key:
                _dialog.focus_shortcut_setting(shortcut_key)
            elif time_boost_setting:
                _dialog.focus_time_boost_settings(time_boost_setting)
            elif run_scores:
                _dialog.focus_scoreboard_settings()
            elif countdown_audio:
                _dialog.focus_countdown_audio_settings()
            elif color_visual:
                _dialog.open_color_picker(color_visual)
            elif sprint_timer:
                _dialog.focus_sprint_timer_settings()
            return
        except Exception:
            try:
                _dialog.close()
            except Exception:
                pass
            _dialog = None
    _dialog = SettingsDialog(controller)
    _dialog.show()
    _dialog.raise_()
    _dialog.activateWindow()
    if settings_page:
        _dialog._select_settings_page(settings_page)
    if shortcut_key:
        _dialog.focus_shortcut_setting(shortcut_key)
    elif time_boost_setting:
        _dialog.focus_time_boost_settings(time_boost_setting)
    elif run_scores:
        _dialog.focus_scoreboard_settings()
    elif countdown_audio:
        _dialog.focus_countdown_audio_settings()
    elif color_visual:
        _dialog.open_color_picker(color_visual)
    elif sprint_timer:
        _dialog.focus_sprint_timer_settings()


def cleanup_settings_dialog() -> None:
    """Release the cached Settings window before Anki tears down Qt widgets."""
    global _dialog
    dialog = _dialog
    _dialog = None
    if dialog is None:
        return
    try:
        dialog.prepare_for_shutdown()
    except RuntimeError:
        return
    try:
        dialog.close()
    except RuntimeError:
        return
    try:
        dialog.deleteLater()
    except RuntimeError:
        pass
