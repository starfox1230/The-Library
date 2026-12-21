"""Light surfaces for Speed Streak's native dialogs and generated reports."""
from __future__ import annotations

import colorsys
from functools import lru_cache
import re

_enabled = False
_filter = None
_COLOR = re.compile(r"#[0-9a-fA-F]{6}\b|rgba?\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)(\s*,\s*[.\d]+)?\s*\)")
_DIALOG_BASE = """
QDialog { background: #f8fbff; color: #233e62; }
QLabel, QCheckBox, QRadioButton, QGroupBox { color: #233e62; }
QLabel:disabled, QCheckBox:disabled, QRadioButton:disabled { color: #586b7d; }
QListWidget, QPlainTextEdit, QTextEdit, QComboBox, QSpinBox, QDoubleSpinBox, QLineEdit {
    background: #ffffff; color: #233e62;
    selection-background-color: #376ee4; selection-color: #ffffff;
}
QPushButton { background-color: #eef6ff; color: #233e62; }
"""
_STYLE = re.compile(r"(<style[^>]*>)(.*?)(</style>)", re.I | re.S)


def enabled():
    return _enabled


@lru_cache(maxsize=1024)
def light_color(color):
    """Map dark-theme ink to paper and highlights to ink, retaining accent hues."""
    if not isinstance(color, str) or not color.startswith("#") or len(color) != 7:
        return color
    rgb = [int(color[i:i+2], 16) / 255 for i in (1, 3, 5)]
    hue, level, saturation = colorsys.rgb_to_hls(*rgb)
    # Brighten low-luminance dialog surfaces while preserving text contrast.
    lightness = max(.12, min(.99, 1.05 - 1.12 * level + .07 * max(0, 1 - level / .45)))
    rgb = colorsys.hls_to_rgb(hue, lightness, min(.72, saturation))
    return "#" + "".join(f"{round(v * 255):02x}" for v in rgb)


def paint_color(color):
    return light_color(color) if _enabled else color


def light_stylesheet(sheet):
    def mapped(match):
        if match[0].startswith("#"):
            return light_color(match[0])
        code = "#" + "".join(f"{int(v):02x}" for v in match.groups()[:3])
        color = light_color(code)
        rgb = ", ".join(str(int(color[i:i+2], 16)) for i in (1, 3, 5))
        alpha = match[4]
        return f"rgba({rgb}{alpha})" if alpha else f"rgb({rgb})"
    mapped_sheet = _COLOR.sub(mapped, sheet)
    return mapped_sheet


_NATIVE_SELECTION = """
QLineEdit, QSpinBox, QDoubleSpinBox, QPlainTextEdit, QTextEdit, QLabel, QComboBox, QAbstractItemView {
    selection-background-color: #3467d7; selection-color: #ffffff;
}
QComboBox QAbstractItemView::item:selected, QListWidget::item:selected, QMenu::item:selected {
    color:#ffffff; background:#3467d7;
}
QPushButton:hover:enabled, QToolButton:hover:enabled { color:#103b5a; background:#deedf8; }
"""


def report_html(html):
    if not _enabled:
        return html
    return _STYLE.sub(lambda m: m[1] + light_stylesheet(m[2]) + m[3], html)


def _owns(widget):
    from aqt.qt import QDialog
    parent = widget
    while parent is not None:
        if isinstance(parent, QDialog) and (type(parent).__module__.startswith(__package__ + ".")
                or parent.property("speedStreakDialog")):
            return True
        parent = parent.parentWidget()
    return False


def _apply_sheet(widget, base=""):
    if widget.property("speedStreakColorSample"):
        return
    sheet = widget.styleSheet()
    original = widget.property("sstOriginalSheet")
    if _enabled and (sheet or base):
        if sheet == widget.property("sstLightSheet"):
            return
        converted = base + light_stylesheet(sheet)
        if base or "{" in sheet:
            converted += _NATIVE_SELECTION
        widget.setProperty("sstOriginalSheet", sheet)
        widget.setProperty("sstLightSheet", converted)
        widget.setStyleSheet(converted)
    elif not _enabled and original is not None:
        widget.setProperty("sstOriginalSheet", None)
        widget.setProperty("sstLightSheet", None)
        widget.setStyleSheet(original)


def _apply(dialog):
    from aqt.qt import QColor, QDialog, QPalette, QWidget
    _apply_sheet(dialog, _DIALOG_BASE)
    for widget in dialog.findChildren(QWidget):
        _apply_sheet(widget, _DIALOG_BASE if isinstance(widget, QDialog) else "")
    if _enabled and not hasattr(dialog, "_sst_original_palette"):
        dialog._sst_original_palette = dialog.palette()
        palette = QPalette(dialog.palette())
        for name, color in {"Window":"#f8fbff", "Base":"#ffffff", "AlternateBase":"#eff7ff",
                            "WindowText":"#233e62", "Text":"#233e62", "Button":"#eef6ff",
                            "ButtonText":"#233e62", "Highlight":"#376ee4",
                            "HighlightedText":"#ffffff", "ToolTipBase":"#ffffff",
                            "ToolTipText":"#233e62", "PlaceholderText":"#586b7d"}.items():
            palette.setColor(getattr(QPalette.ColorRole, name), QColor(color))
        dialog.setPalette(palette)
    elif not _enabled and hasattr(dialog, "_sst_original_palette"):
        dialog.setPalette(dialog._sst_original_palette)
        del dialog._sst_original_palette
    dialog.update()


def set_enabled(value):
    global _enabled, _filter
    if _enabled == bool(value):
        return
    from aqt.qt import QApplication, QDialog, QEvent, QMenu, QObject
    app = QApplication.instance()
    if app is None:
        return
    _enabled = bool(value)
    if _filter is None:
        class DialogFilter(QObject):
            def eventFilter(self, obj, event):
                if (_enabled and event.type() == QEvent.Type.Show and isinstance(obj, QDialog)
                        and _owns(obj)):
                    _apply(obj)
                elif _enabled and event.type() == QEvent.Type.Show and isinstance(obj, QMenu) and _owns(obj):
                    _apply_sheet(obj)
                return False
        _filter = DialogFilter(app)
        app.installEventFilter(_filter)
    for window in app.topLevelWidgets():
        if isinstance(window, QDialog) and _owns(window):
            _apply(window)
