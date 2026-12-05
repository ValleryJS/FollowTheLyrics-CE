from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor, QPen

_settings = {}


def on_enable(api):
    global _settings
    _settings = api.get_settings()


def on_settings_changed(settings):
    global _settings
    _settings = dict(settings)


def on_text_effects(painter, path):
    if _settings.get("depth", True):
        painter.fillPath(path.translated(3, 5), QColor(0, 0, 0, 115))
        painter.fillPath(path.translated(1.5, 2.5), QColor(0, 0, 0, 100))
    if _settings.get("outline", False):
        color = QColor(str(_settings.get("color", "#000000")))
        if not color.isValid():
            color = QColor("#000000")
        try:
            width = max(0.5, min(4.0, float(_settings.get("width", "2.0"))))
        except (ValueError, TypeError):
            width = 2.0
        pen = QPen(color, width)
        pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        painter.strokePath(path, pen)


def on_disable():
    global _settings
    _settings = {}
