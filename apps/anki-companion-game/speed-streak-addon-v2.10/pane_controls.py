"""A narrow Qt divider outside both webviews. Never intercept card scrolling."""
from aqt.qt import QHBoxLayout, QLabel, QPushButton, Qt, QTimer, QWidget


class PaneDivider(QWidget):
    def __init__(self, host, owner):
        super().__init__(host)
        self.owner = owner
        self.drag = None
        self.setFixedWidth(6)
        self.setCursor(Qt.CursorShape.SizeHorCursor)
        self.setToolTip("Drag to resize · Double-click to reset · Ctrl + wheel to zoom the pane")
        self.setObjectName("speedStreakDivider")
        self.setStyleSheet("#speedStreakDivider:hover { background:#548dd0; border-radius:3px }")
        self.popup = QWidget(host)
        self.popup.setObjectName("paneAdjustments")
        row = QHBoxLayout(self.popup)
        row.setContentsMargins(6, 5, 6, 5)
        row.setSpacing(4)
        self.amount = QLabel()
        row.addWidget(self.amount)
        for label, fn in (("−", lambda: self.zoom(-1)), ("+", lambda: self.zoom(1)), ("Reset", self.reset)):
            button = QPushButton(label)
            button.setFocusPolicy(Qt.FocusPolicy.NoFocus)
            button.clicked.connect(fn)
            row.addWidget(button)
        self.dismiss = QTimer(self)
        self.dismiss.setSingleShot(True)
        self.dismiss.timeout.connect(self.hide_if_idle)
        self.popup.hide()

    def hide_if_idle(self):
        if self.popup.underMouse() or self.drag:
            self.dismiss.start(900)
        else:
            self.popup.hide()

    def show_options(self):
        web = self.owner._sidebar_web
        light = self.owner.lab.active("light") or self.owner.engine.state.appearance_mode == "light"
        paper, ink, button = ("#f5f9fc", "#193654", "#deebf7") if light else ("#142338", "#f0f7ff", "#293d57")
        self.popup.setStyleSheet(
            f"#paneAdjustments {{background:{paper}; border:1px solid #7b91ab; border-radius:10px}}"
            f"QLabel {{color:{ink};font-size:12px}} QPushButton {{color:{ink};background:{button};"
            "min-width:22px; padding:5px; border:none; border-radius:6px} QPushButton:hover {border:1px solid #4486c8}")
        self.amount.setText(f"{web.width()} px · {round(web.zoomFactor()*100)}%")
        self.popup.adjustSize()
        x = web.x() + (web.width() - self.popup.width()) // 2
        self.popup.move(max(2, min(x, self.parentWidget().width() - self.popup.width() - 2)), 12)
        self.popup.show()
        self.popup.raise_()
        self.dismiss.start(4000)

    def change(self, width, zoom, persist=True):
        lab = self.owner.lab
        lab.options.update(width_px=max(206, min(480, width)), zoom=zoom)
        self.owner._apply_sidebar_width()
        if persist:
            lab.configure("width_px", lab.options["width_px"])
        self.show_options()

    def reset(self):
        self.change(316, 1.0)

    def zoom(self, direction):
        web = self.owner._sidebar_web
        self.change(web.width(), max(.55, min(web.width()/288, 1.4, web.zoomFactor() + direction * .05)))

    def wheelEvent(self, event):
        if event.modifiers() & Qt.KeyboardModifier.ControlModifier:
            self.zoom(1 if event.angleDelta().y() > 0 else -1)
            event.accept()
        else:
            event.ignore()

    def mouseDoubleClickEvent(self, event):
        self.drag = None
        self.reset()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.drag = (event.globalPosition().x(), self.owner._sidebar_web.width())
            self.show_options()

    def mouseMoveEvent(self, event):
        if self.drag:
            x, width = self.drag
            sign = -1 if self.owner.inline_side == "right" else 1
            self.change(round(width + sign * (event.globalPosition().x() - x)), 1.0, False)

    def mouseReleaseEvent(self, event):
        if self.drag:
            self.drag = None
            self.owner.lab.configure("width_px", self.owner._sidebar_web.width())
            self.show_options()
