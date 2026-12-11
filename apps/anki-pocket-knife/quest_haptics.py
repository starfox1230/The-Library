"""Use the installed Speed Streak haptics during Anki Quest reviews."""

import importlib
import json
import logging
import re
import sys
from functools import cache
from importlib.machinery import ModuleSpec
from importlib.util import module_from_spec
from pathlib import Path

from aqt import gui_hooks, mw
from aqt.reviewer import Reviewer


QUEST_MODULES = ("229374813", "anki_quest")
SPEED_STREAK_FOLDER = re.compile(r"speed_streak(?:_v(\d+(?:_\d+)*))?(?:[a-z]|_diagnostic)?")
RATING_EVENTS = {1: "again", 2: "hard", 3: "good", 4: "easy"}
TIMEOUT_MESSAGE = "anki_pocket_knife:quest_timeout"
_review_started = False
_log = logging.getLogger(__name__)


def _quest_owns_review():
    if not any(sys.modules.get(name) is not None for name in QUEST_MODULES):
        return False
    return not any(
        name == "1237336370" or SPEED_STREAK_FOLDER.fullmatch(name)
        for name in sys.modules.copy()
    )


def _speed_streak_source():
    addons = Path(mw.addonManager.addonsFolder())
    candidates = []
    for folder in addons.glob("speed_streak*"):
        match = SPEED_STREAK_FOLDER.fullmatch(folder.name)
        if match and (folder / "haptics.py").is_file() and (folder / "feedback_catalog.py").is_file():
            version = tuple(int(part) for part in (match[1] or "0").split("_"))
            candidates.append((version, not folder.name.endswith("_diagnostic"), folder))
    return max(candidates)[2] if candidates else None


@cache
def _backend():
    folder = _speed_streak_source()
    if folder is None:
        return None
    try:
        config = mw.addonManager.getConfig(folder.name) or {}
        if not config.get("haptics_enabled", True):
            return None

        # Give the haptics modules a private package for their relative imports.
        # Importing the real package would run Speed Streak's reviewer setup.
        namespace = f"{__package__}._speed_streak_haptics"
        spec = ModuleSpec(namespace, loader=None, is_package=True)
        spec.submodule_search_locations = [str(folder)]
        sys.modules[namespace] = module_from_spec(spec)
        catalog = importlib.import_module(f"{namespace}.feedback_catalog")
        haptics = importlib.import_module(f"{namespace}.haptics")

        patterns = catalog.default_haptic_event_patterns_for_profile(config.get("haptic_controller_profile"))
        saved = config.get("haptic_event_patterns")
        if isinstance(saved, dict):
            for event in patterns:
                selected = catalog.normalize_haptic_pattern_key(saved.get(event))
                if selected:
                    patterns[event] = selected
        return haptics.HapticsController(), patterns, catalog.haptic_pattern_sequences()
    except Exception:
        _log.exception("Could not load Speed Streak haptics for Anki Quest")
        return None


def _play(reviewer, event):
    if not _quest_owns_review():
        return
    backend = _backend()
    if backend is None:
        return
    controller, patterns, sequences = backend
    pattern = patterns.get(event)
    sequence = sequences.get(pattern)
    if not sequence:
        return
    if controller.available:
        controller.play_pattern(pattern)
    else:
        reviewer.web.eval(f"window.pocketKnifeQuestRumble?.({json.dumps(sequence)});")


@cache
def _review_script():
    return Path(__file__).with_suffix(".js").read_text(encoding="utf-8")


def _add_reviewer_script(content, context):
    if isinstance(context, Reviewer) and _quest_owns_review():
        content.head += f"<script>{_review_script()}</script>"


def _on_question(_card):
    global _review_started
    if not _review_started:
        _review_started = True
        _play(mw.reviewer, "sync")


def _on_answer(_card):
    _play(mw.reviewer, "reveal")


def _on_rating(reviewer, _card, ease):
    if ease in RATING_EVENTS:
        _play(reviewer, RATING_EVENTS[ease])


def _on_state_change(new_state, _old_state):
    global _review_started
    if new_state != "review":
        _review_started = False


def _on_message(handled, message, context):
    if handled[0] or message != TIMEOUT_MESSAGE or not isinstance(context, Reviewer) or context is not mw.reviewer:
        return handled
    if mw.state == "review" and context.state == "question":
        _play(context, "timeout")
    return (True, None)


def install():
    gui_hooks.webview_will_set_content.append(_add_reviewer_script)
    gui_hooks.webview_did_receive_js_message.append(_on_message)
    gui_hooks.reviewer_did_show_question.append(_on_question)
    gui_hooks.reviewer_did_show_answer.append(_on_answer)
    gui_hooks.reviewer_did_answer_card.append(_on_rating)
    gui_hooks.state_did_change.append(_on_state_change)
