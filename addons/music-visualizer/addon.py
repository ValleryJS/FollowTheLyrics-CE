import math

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QPen

_settings = {}


def on_enable(api):
    global _settings
    _settings = api.get_settings()


def on_settings_changed(settings):
    global _settings
    _settings = dict(settings)


def instrumental(context):
    if not (_settings.get("visualizer", True) and context["ready"]):
        return False
    if not context["line_text"].strip():
        return True
    nxt = context["next_time"]
    return (
        nxt is not None
        and context["position"] > context["line_end"]
        and nxt - max(context["line_end"], context["position"]) > 2.0
    )


def on_hud_active(context):
    if not context["playing"]:
        return False
    return bool(_settings.get("progress", False) or instrumental(context))


def on_render_hud(painter, context):
    if not on_hud_active(context):
        return
    bounds = context["bounds"]
    accent = context["accent"]
    painter.setOpacity(painter.opacity() * context["alpha"] * 0.85)
    if instrumental(context):
        pen = QPen(accent, 2.5)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(pen)
        pulse = max(0.15, context["pulse"])
        phase = context["now"] * 5.0
        for i in range(25):
            height = 4 + (9 + pulse * 16) * abs(math.sin(phase + i * 0.42))
            x = bounds.center().x() - 72 + i * 6
            y = bounds.top() + 22
            painter.drawLine(QPointF(x, y - height / 2), QPointF(x, y + height / 2))
    if _settings.get("progress", False) and context["duration"] > 0:
        bar = QRectF(bounds.left() + 15, bounds.bottom() - 14, bounds.width() - 30, 3)
        painter.fillRect(bar, QColor(255, 255, 255, 65))
        fraction = min(1.0, max(0.0, context["position"] / context["duration"]))
        painter.fillRect(
            QRectF(bar.left(), bar.top(), bar.width() * fraction, bar.height()),
            accent,
        )


def on_disable():
    global _settings
    _settings = {}
