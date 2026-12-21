from __future__ import annotations

from aqt.qt import (QAbstractItemView, QApplication, QCheckBox, QComboBox, QDialog,
                    QDialogButtonBox, QHBoxLayout, QLabel, QListWidget, QListWidgetItem,
                    QPushButton, QSpinBox, Qt, QVBoxLayout, QWidget)
from .suggestion_lab import IDEAS, VERDICTS, OPTIONS


def show_history_check(parent, controller):
    # No reviewer bridge or collection access. The comparison only receives
    # the current and archived visual assets, a theme and synthetic data.
    from aqt.qt import QWebEngineView
    from .reviewer_overlay import _read_web_asset
    dialog = QDialog(parent)
    dialog.setWindowTitle("Speed Streak · 1,500-card check")
    dialog.resize(480, 744)
    dialog.setMinimumSize(392, 520)
    layout = QVBoxLayout(dialog)
    layout.setContentsMargins(0, 0, 0, 0)
    view = QWebEngineView(dialog)
    layout.addWidget(view)
    light = controller.lab.active("light") or controller.engine.state.appearance_mode == "light"
    page = _read_web_asset("web", "history_check.html")
    page = page.replace("/*__OVERLAY_CSS__*/", _read_web_asset("web", "overlay.css"))
    for ext in ("css", "js"):
        page = page.replace("/*__PUBLISHED_" + ext.upper() + "__*/", _read_web_asset("web", "ankiweb_205." + ext))
    script = "window.initialLight=" + ("true" if light else "false") + ";" + _read_web_asset("web", "overlay.js")
    view.setHtml(page.replace("/*__OVERLAY_JS__*/", script))
    try:
        dialog.exec()
    finally:
        dialog.deleteLater()


class SuggestionDialog(QDialog):
    def __init__(self, parent, controller, initial=None):
        super().__init__(parent)
        self.controller = controller
        self.lab = controller.lab
        self.setWindowTitle("Speed Streak · Suggestion Lab")
        self.setProperty("speedStreakDialog", True)
        self.resize(920, 620)
        outer = QVBoxLayout(self)
        outer.addWidget(QLabel("A dot means active. Settings and trials are separate from your Keep or Skip votes."))
        columns = QHBoxLayout()
        outer.addLayout(columns, 1)
        self.list = QListWidget()
        self.list.setMinimumWidth(250)
        columns.addWidget(self.list)
        right = QVBoxLayout()
        columns.addLayout(right, 1)
        self.source = QLabel()
        right.addWidget(self.source)
        self.title = QLabel()
        font = self.title.font()
        font.setBold(True)
        font.setPointSize(font.pointSize() + 3)
        self.title.setFont(font)
        right.addWidget(self.title)
        self.labels = []
        for heading in ("Already available", "What to try", "Quick test"):
            label = QLabel(heading)
            font = label.font()
            font.setBold(True)
            label.setFont(font)
            right.addWidget(label)
            label = QLabel()
            label.setWordWrap(True)
            right.addWidget(label)
            self.labels.append(label)
        self.options = QWidget()
        self.option_layout = QVBoxLayout(self.options)
        self.option_layout.setContentsMargins(0, 0, 0, 0)
        right.addWidget(self.options)
        self.try_box = QCheckBox("Try in reviewer")
        self.try_box.toggled.connect(self.toggle_trial)
        right.addWidget(self.try_box)
        verdict_row = QHBoxLayout()
        verdict_row.addWidget(QLabel("Next build"))
        self.verdict = QComboBox()
        self.verdict.addItems(VERDICTS)
        self.verdict.currentTextChanged.connect(self.set_verdict)
        verdict_row.addWidget(self.verdict, 1)
        right.addLayout(verdict_row)
        right.addStretch()
        footer = QHBoxLayout()
        copy = QPushButton("Copy build choices")
        copy.clicked.connect(self.copy_choices)
        footer.addWidget(copy)
        stop = QPushButton("Turn off trials and linked options")
        stop.clicked.connect(self.stop_trials)
        footer.addWidget(stop)
        footer.addStretch()
        close = QPushButton("Done")
        close.clicked.connect(self.accept)
        footer.addWidget(close)
        outer.addLayout(footer)
        self.list.addItems([idea.title for idea in IDEAS])
        self.list.currentRowChanged.connect(self.select)
        self.refresh_list()
        self.list.setCurrentRow(next((i for i, item in enumerate(IDEAS) if item.key == initial), 0))

    def refresh_list(self):
        for i, idea in enumerate(IDEAS):
            verdict = self.lab.verdict(idea.key)
            suffix = {"Keep": "  ✓", "Skip": "  ×"}.get(verdict, "")
            if self.lab.active(idea.key):
                suffix += "  ●"
            self.list.item(i).setText(idea.title + suffix)

    def select(self, row):
        idea = IDEAS[row]
        self.idea = idea
        self.source.setText(idea.source)
        self.title.setText(idea.title)
        for label, value in zip(self.labels, (idea.current, idea.behavior, idea.test)):
            label.setText(value)
        while self.option_layout.count():
            widget = self.option_layout.takeAt(0).widget()
            widget.hide()
            widget.deleteLater()
        can_try = True
        if idea.key == "full_history":
            compare = QPushButton("Compare at 1,500 cards…")
            compare.clicked.connect(lambda: show_history_check(self, self.controller))
            self.option_layout.addWidget(compare)
        elif idea.key == "single_color":
            from aqt.qt import QColorDialog, QColor
            color = QPushButton("Choose color   " + self.lab.options.get("color", "#397fc1").upper())
            def choose_color():
                new = QColorDialog.getColor(QColor(self.lab.options.get("color", "#397fc1")), self)
                if new.isValid():
                    self.lab.configure("color", new.name())
                    color.setText("Choose color   " + new.name().upper())
                    self.controller.apply_suggestion_trials()
            color.clicked.connect(choose_color)
            self.option_layout.addWidget(color)
        elif idea.key == "width":
            reset = QPushButton("Reset to 316 px and 100%")
            def restore():
                self.lab.options["zoom"] = 1.0
                self.lab.configure("width_px", 316)
                self.controller.apply_suggestion_trials()
            reset.clicked.connect(restore)
            self.option_layout.addWidget(reset)
        elif idea.key == "bank":
            last = QPushButton("Last 5s · Ends this run if time runs out")
            def near_end():
                from aqt import mw
                from aqt.utils import tooltip
                engine = self.controller.engine
                state = engine.state
                if not self.lab.active("bank") or mw.state != "review" or not state.phase_limit_ms or state.time_drain_auto_paused:
                    tooltip("Enable the bank and open a timed practice card first.", parent=self)
                    return
                from .game_state import now_epoch_ms
                state.lab_bank_ms = state.phase_limit_ms = state.phase_base_limit_ms = 5000
                state.phase_start_epoch_ms = now_epoch_ms()
                state.phase_boost_remaining_ms = 0
                state.timeout_phase_latch = ""
                if state.paused:
                    state.paused_remaining_ms = 5000
                self.accept()
            last.clicked.connect(near_end)
            self.option_layout.addWidget(last)
        elif idea.key == "move_flag":
            from aqt import mw
            picker = self.destination = QComboBox()
            default_id = 0
            if mw.col:
                for deck in mw.col.decks.all_names_and_ids():
                    record = mw.col.decks.get(deck.id, default=False)
                    if record and not record.get("dyn"):
                        picker.addItem(deck.name, int(deck.id))
                        if deck.name.casefold() == "review later":
                            default_id = int(deck.id)
                if not default_id and not mw.col.decks.id_for_name("Review Later"):
                    picker.insertItem(0, "Create Review Later when enabled", 0)
            selected = picker.findData(self.lab.data.get("deck_id") or default_id)
            picker.setCurrentIndex(selected if selected >= 0 else picker.findData(default_id))
            picker.setEnabled(not self.lab.active("move_flag"))
            can_try = picker.count() > 0
            self.option_layout.addWidget(picker)
            for key, label in (("return_on_clear", "Return to original deck when unflagged"),
                               ("confirm_move", "Show move confirmations")):
                box = QCheckBox(label)
                box.setChecked(self.lab.data.get(key, True))
                box.toggled.connect(lambda checked, key=key: self.option(key, checked))
                self.option_layout.addWidget(box)
        elif idea.key == "shuffle":
            rating = QComboBox()
            rating.addItems(["Again", "Hard", "Good", "Easy"])
            self.option_layout.addWidget(rating)
            sounds = QPushButton("Choose clips…")
            sounds.clicked.connect(lambda: self.choose_clips(rating.currentText().lower()))
            self.option_layout.addWidget(sounds)
        self.options.setVisible(bool(self.option_layout.count()))
        self.try_box.blockSignals(True)
        self.try_box.setText({"light": "Preview Light", "previous_mode_layout": "Compare previous placement"}.get(idea.key, "Enable in Settings" if idea.key in OPTIONS else "Try in reviewer"))
        self.try_box.setChecked(self.lab.active(idea.key))
        self.try_box.setVisible(idea.live)
        self.try_box.setEnabled(can_try)
        self.try_box.blockSignals(False)
        self.verdict.blockSignals(True)
        self.verdict.setCurrentText(self.lab.verdict(idea.key))
        self.verdict.blockSignals(False)

    def choose_clips(self, event):
        dlg = QDialog(self)
        dlg.setWindowTitle(f"Choose sounds for {event.title()}")
        dlg.resize(580, 440)
        layout = QVBoxLayout(dlg)
        layout.addWidget(QLabel("Select clips for this rating. An empty selection uses the suggested pool."))
        choices = QListWidget()
        layout.addWidget(choices)
        choices.setSelectionMode(QAbstractItemView.SelectionMode.MultiSelection)
        selected = self.controller.trial_sound_pool(event)
        for label, key in self.controller.available_audio_feedback_options():
            item = QListWidgetItem(label, choices)
            item.setData(Qt.ItemDataRole.UserRole, key)
            item.setSelected(key in selected)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(dlg.accept)
        buttons.rejected.connect(dlg.reject)
        layout.addWidget(buttons)
        if dlg.exec():
            pools = dict(self.lab.data.get("pools", {}))
            pools[event] = [item.data(Qt.ItemDataRole.UserRole) for item in choices.selectedItems()]
            self.option("pools", pools)

    def option(self, key, value):
        self.lab.data[key] = value
        self.lab.save()
        self.controller.apply_suggestion_trials()
        owner = self.parentWidget()
        if hasattr(owner, "_place_gameplay_choice"):
            owner._place_gameplay_choice()

    def toggle_trial(self, checked):
        key = self.idea.key
        if key == "move_flag":
            from aqt import mw
            from aqt.operations import on_op_finished
            from aqt.utils import tooltip
            if checked:
                try:
                    if not mw.col or self.destination.currentIndex() < 0:
                        raise ValueError("Choose a normal destination deck.")
                    deck_id = self.destination.currentData()
                    if not deck_id:
                        created = mw.col.decks.add_normal_deck_with_name("Review Later")
                        deck_id = int(created.id)
                        on_op_finished(mw, created, self)
                    deck = mw.col.decks.get(deck_id, default=False)
                    if not deck or deck.get("dyn"):
                        raise ValueError("Choose a normal destination deck.")
                    self.lab.data["deck_id"] = deck_id
                except Exception as exc:
                    tooltip(str(exc), parent=self)
                    self.select(self.list.currentRow())
                    return
        self.lab.configure(key, checked)
        self.controller.apply_suggestion_trials()
        if key == "move_flag":
            self.select(self.list.currentRow())
        self.refresh_list()
        if hasattr(self.parentWidget(), "_place_gameplay_choice"):
            self.parentWidget()._place_gameplay_choice()

    def set_verdict(self, text):
        self.lab.data.setdefault("decisions", {})[self.idea.key] = text
        self.lab.save()
        self.refresh_list()

    def stop_trials(self):
        for key in OPTIONS:
            if self.lab.active(key):
                self.lab.configure(key, False)
        self.option("trying", [])
        self.select(self.list.currentRow())
        self.refresh_list()

    def copy_choices(self):
        QApplication.clipboard().setText(self.lab.summary())
        from aqt.utils import tooltip
        tooltip("Build choices copied", parent=self)
