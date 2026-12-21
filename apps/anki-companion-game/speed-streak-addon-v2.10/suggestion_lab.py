"""Profile-local decisions for the owner-enabled suggestion lab."""
from __future__ import annotations

from dataclasses import dataclass
import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile


@dataclass(frozen=True)
class Suggestion:
    key: str
    title: str
    source: str
    current: str
    behavior: str
    test: str
    live: bool = True


IDEAS = (
    Suggestion("light", "Light theme", "AnkiWeb · Dec 5 and Apr 19",
        "Light is available in Visuals → Theme & Colors. Card Match remains a separate option.",
        "Preview Light across Speed Streak. Switching the trial off returns to your selected theme.",
        "Try all six visuals at 1, 10 and 50 cards. Rate, pause, let a timer expire, then open Records and Settings. Compare the same run with the trial off."),
    Suggestion("previous_mode_layout", "Put the scoring choice first", "AnkiWeb · Dec 5",
        "Gameplay opens with a choice between Classic Points and Time Boost. Both use the existing scoring rules.",
        "For comparison, this trial puts the same choice back inside Boost Rules. Switch it off to see the new layout.",
        "Open Gameplay with the trial off, then on. Find Classic Points both ways. Keep or skip the new top-level placement."),
    Suggestion("single_color", "One color for every rating", "Reddit · Nov 17",
        "Crystal has a uniform option. Other layouts have individual rating swatches.",
        "Pick one independent color for earned pieces across layouts. Your palette stays saved.",
        "Rate Again, Hard and Easy. Switch between Pulse Rings and Brick Layout. Turn the trial off to see the original rating colors return."),
    Suggestion("exit_reset", "Finish the run when leaving review", "Reddit · Oct 17",
        "Resume after restart controls reopening Anki. Normally you can leave the reviewer and continue the same card streak.",
        "Save the active run and start a fresh one whenever you return to a deck overview or the deck list.",
        "Rate three cards, leave with cards still due, then re-enter. Check the saved run in Records and the fresh streak on your next answer."),
    Suggestion("shuffle", "Shuffle rating sounds", "Reddit · Oct 19",
        "Audio settings let you assign one sound to each event.",
        "Each rating draws from its own pool of clips. With two different clips it avoids immediate repeats. Countdown and reveal keep their timing.",
        "Turn Audio Feedback on. Choose Good below, select a few clips, then rate Good three times. Turn off the trial to hear the original assignment."),
    Suggestion("deck_finish", "Bank the streak on deck completion", "AnkiWeb · Nov 5",
        "A continuing streak can appear as a live best before it has a saved row.",
        "Finish and save one run when Anki runs out of cards. Leaving a deck early still allows continuation unless the exit trial is also on.",
        "Turn off Finish on leaving. Finish a two-card practice deck, open Records, undo the final review and answer again. Check for one completed run."),
    Suggestion("touch", "Touch buttons for pause and flags", "AnkiWeb · Nov 1",
        "Pause has a keyboard shortcut. Review Later and Time Drain already have configurable flag colors.",
        "Add finger-sized pause/resume and flag buttons directly on the card. Each flag uses your configured color.",
        "Tap Pause, Resume, then one of the flags. Tap that flag again to remove it. Try a side-panel-free review and No Pause mode."),
    Suggestion("saved", "Session Pace", "AnkiWeb · Nov 10",
        "An optional top bar in Visuals. Resets when you leave review. It never changes scoring.",
        "Signed time saved across timed sides. The tick marks the balance before this side. Green gains time, red spends it. Free and untimed sides do not count.",
        "Set a 10s question. Reveal in 6s to bank 4s. Spend 16s on a 10s answer for −2s overall. Rate and undo. Compare with Shared Time Bank."),
    Suggestion("race", "Race your saved-time record", "AnkiWeb · Nov 10",
        "The records strip compares card counts.",
        "Legacy comparison. Compare this visit’s net time with the best previous race in this profile. A first run sets the target.",
        "Finish one run by leaving review, then review again and watch your snake grow toward the previous best. The saved-time run covers one visit to the reviewer. Race also shows the saved-time counter."),
    Suggestion("quiet", "Hourglass", "AnkiWeb · Sep 17",
        "Optional under Visuals. Regular timer settings stay saved.",
        "A large hourglass drains quietly. The standard top countdown becomes a thin line.",
        "Try a slow card in Light and Midnight. Pause and resume, then compare a free card."),
    Suggestion("bank", "Shared Time Bank", "AnkiWeb · Aug 27",
        "One 2-minute clock covers both sides across cards in this visit.",
        "Each completed timed card adds 12s. At zero the run ends. Finish this card untimed without points or a bonus. A fresh clock starts on the next timed card.",
        "After the free card, spend 5s per side and rate. Look for 2:02. Use Last 5s on a timed card to test expiry in a practice run."),
    Suggestion("hide_window", "Minimize the floating window", "AnkiWeb · Mar 25",
        "Native Minimize is always available in Compatibility Window. There is no special shortcut.",
        "Leave it minimized while the run continues. Restore from the taskbar to see the latest count.",
        "Minimize, flip and answer several cards, then restore it. Verify its location and review focus.", False),
    Suggestion("width", "Resize the inline pane", "AnkiWeb · Mar 23",
        "The expanded default is 316 px. Use either side.",
        "Drag the edge facing the card or the gap beside it. The pane fits its contents and offers temporary zoom and reset controls.",
        "Try a narrow and wide pane, switch sides and test Reset. Check all visuals and the card text."),
    Suggestion("move_flag", "Review Later deck moves", "AnkiWeb · Mar 24",
        "Practice collection only. Normal flagging does not move cards. Deck changes can affect which scheduling options apply.",
        "Choose a normal deck or create Review Later. Newly flagged reviewer cards move there. Unflag to return tracked cards unless you turn off return.",
        "Flag a practice card, verify its destination, then clear its flag in Browse or Review Later. Test Undo and a manual move. No automatic return on another device."),
    Suggestion("penalty", "Lose one point on timeout", "AnkiWeb · Mar 23",
        "A timeout normally breaks the streak. You can already forgive an answer-side timeout.",
        "In Classic Points, deduct one point down to zero and restart that side. The streak survives. Shared-bank expiry has priority.",
        "Choose Classic Points, earn points, then let a timed question expire twice. Expect one point lost each time and a fresh timer."),
    Suggestion("audio_check", "Rating sounds after a restart", "AnkiWeb · Sep 4",
        "Audio/Haptics already includes audio previews, uploaded clips and an Audio Check.",
        "Windows fixes are included. Verify playback across startup and rapid deck switches.", "Assign a WAV and an MP3 to different ratings. Restart Anki and test both in the reviewer and in Audio Check.", False),
    Suggestion("haptics", "Controller vibration and strength", "AnkiWeb · Aug 29, May 19 & Apr 19",
        "Per-event haptics and a master switch exist. The DualSense reviewer reported a fix.",
        "Verify support on each controller you use.", "On a Mac, try a rating with vibration on, switch the event pattern, then turn haptics off. The Speed Streak menu has macOS Haptics Diagnostics.", False),
    Suggestion("mac_audio", "Mac audio feedback", "AnkiWeb · May 5 & Mar 24",
        "Rating audio and browser playback are available.", "Check sound playback on macOS.",
        "Preview a packaged clip, then reveal and rate a real card using the same clip.", False),
    Suggestion("full_history", "Full history · 1,500-card check", "Vireep · long streaks",
        "With the trial off, review shows the newest ten groups plus the current group. The comparison uses the published AnkiWeb 2.05 visuals instead.",
        "Full history combines older ratings into a rotating layer and draws the newest group separately. Fusion, Classic and Crystal switch after ten groups.",
        "Drag the card count or type a number. Switch between AnkiWeb 2.05 and Full history, then try +1 card. Your review settings stay separate."),
    Suggestion("performance", "Long streaks and battery use", "AnkiWeb · Jul 15, Apr 1 & Mar 25",
        "Still motion and lightweight layouts are available. Pulse Rings limits its canvas size.",
        "Compare layouts at a high streak on the affected hardware.", "Set a streak above 130 in Developer Testing. Compare Still and Smooth, inspect CPU use and look for pieces going off screen.", False),
    Suggestion("flatpak", "Inline pane on Linux Flatpak", "AnkiWeb · Apr 21",
        "Inline Pane and Compatibility Window are both available.", "Check that the inline pane draws and updates on Flatpak.",
        "On Linux Flatpak select Inline Pane, reveal and rate a card, then switch sides. Compare the same card layout in Compatibility Window.", False),
    Suggestion("integrations", "Inline review with AnkiHub and AMBOSS", "AnkiWeb · Apr 1",
        "Inline and compatibility layouts are available.", "Check card scaling and overlays with the other add-ons installed.",
        "Open a card with an AMBOSS tooltip in Inline Pane, trigger the tooltip, rate the card and repeat in Compatibility Window.", False),
    Suggestion("typed", "Typed-answer timing", "AnkiWeb · May 26",
        "Special Timers can extend or untime the question side of a typed-answer card.",
        "Try the existing card-type rule. It applies for the whole side, including pauses between keystrokes.",
        "Set a short normal timer and a long typed-answer timer. Alternate a typed and a regular card and see whether you still want typing detection.", False),
    Suggestion("one_by_one", "One-by-one reveal timing", "AnkiWeb · Apr 23",
        "AnKing one-by-one cards have special timer rules.", "Give incremental reveals more reading time.",
        "Set a longer one-by-one answer time. Reveal several items and compare with an ordinary cloze card.", False),
    Suggestion("note_types", "Timers by note type", "AnkiWeb · Jul 17",
        "Special Timers supports note-type rules.", "Apply a different timer to one note type.",
        "Give two note types visibly different limits. Alternate between them in review.", False),
    Suggestion("shortcut", "Pause and boost shortcuts", "AnkiWeb · Sep 4, May 24 & Mar 24",
        "Settings → Shortcuts lets you rebind pause and boost.", "Verify the keys alongside your other add-ons.",
        "Choose an unused pause key, press it twice on a timed question, and use the configured boost key.", False),
    Suggestion("records", "Best score and five runs in review", "AnkiWeb · Aug 29 & Mar 24",
        "The records strip can show a best run or five runs.", "Compare the saved record displays.",
        "Choose Five Streaks, finish a run and switch to Best Only. Open its detail in Records.", False),
    Suggestion("resume", "Resume after restarting Anki", "AnkiWeb · Mar 24",
        "Resume run after restart already exists.", "Check your preferred restart behavior.",
        "Turn off the exit trial. Enable resume, close Anki mid-streak and reopen. Repeat with resume disabled.", False),
    Suggestion("bar_only", "Keep only the horizontal timer", "AnkiWeb · Jun 23",
        "The side panel can be switched off while the card timer stays visible.", "Compare the existing bar-only layout on a small screen.",
        "Turn off the side panel and keep Top Card Timer on. Check that the review card uses the reclaimed space.", False),
)
BY_KEY = {idea.key: idea for idea in IDEAS}
VERDICTS = ("Undecided", "Keep", "Skip")


# Settings that are also available outside the private Lab. Keep them
# per profile, separate from both votes and the old trial activation list.
OPTIONS = {"single_color", "exit_reset", "deck_finish", "touch", "saved", "quiet", "bank", "width"}
# The test build uses Session Pace as the default top bar. Private trials
# (especially moving cards between decks) still require explicit activation.
DEFAULT_ON = OPTIONS - {"bank"}
EXCLUSIVE = {"saved", "bank", "race"}

def _load(path):
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (ValueError, OSError):
        return {}

def _store(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as stream:
        json.dump(data, stream, ensure_ascii=False, indent=2)
    os.replace(stream.name, path)


class SuggestionLab:
    def __init__(self, root: Path, authorized: bool):
        self.path = root / "suggestion-lab-210.json"
        self.options_path = root / "review-options.json"
        self.options = _load(self.options_path)
        self.authorized = authorized
        self.data = _load(self.path) if authorized else {}
        # Do not carry forward a trial that could move real cards on upgrade.
        if authorized and not self.path.exists():
            old = _load(root / "suggestion-lab.json")
            self.data = {k: old[k] for k in ("decisions", "pools", "deck_id") if k in old}

    def active(self, key):
        if key not in OPTIONS:
            return self.authorized and key in self.data.get("trying", [])
        if key == "saved" and (self.active("bank") or self.active("race")):
            return False
        return bool(self.options.get(key, key in DEFAULT_ON))

    def reset_options(self):
        self.options.clear()
        self.data["trying"] = []
        _store(self.options_path, self.options)
        self.save()

    def configure(self, key, value):
        if key in EXCLUSIVE and value:
            for other in EXCLUSIVE - {key}:
                self._set(other, False)
        self._set(key, value)
        _store(self.options_path, self.options)
        self.save()

    def _set(self, key, value):
        if key in OPTIONS or key in ("color", "width_px", "zoom"):
            self.options[key] = value
        elif self.authorized:
            active = set(self.data.get("trying", []))
            active.add(key) if value else active.discard(key)
            self.data["trying"] = sorted(active)

    def verdict(self, key):
        value = self.data.get("decisions", {}).get(key)
        return value if value in VERDICTS else VERDICTS[0]

    def save(self):
        if not self.authorized:
            return
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with NamedTemporaryFile(mode="w", encoding="utf-8", dir=self.path.parent, delete=False) as stream:
            json.dump(self.data, stream, ensure_ascii=False, indent=2)
        try:
            os.replace(stream.name, self.path)
        finally:
            Path(stream.name).unlink(missing_ok=True)

    def summary(self):
        lines = ["Speed Streak 2.10 · next-build selections"]
        for verdict in VERDICTS[1:] + VERDICTS[:1]:
            lines.extend(["", verdict])
            lines.extend("• " + idea.title for idea in IDEAS if self.verdict(idea.key) == verdict)
        return "\n".join(lines)
