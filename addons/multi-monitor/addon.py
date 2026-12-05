from PyQt6.QtCore import QRect, QRectF

SPAN_ALL = "__all__"


def on_screen_choices(choices, screen_list):
    if len(screen_list) > 1:
        choices[SPAN_ALL] = "All monitors (spanned)"


def on_screen_layout(screen_list, selection):
    if selection != SPAN_ALL or len(screen_list) < 2:
        return None
    bounds = QRect()
    for screen in screen_list:
        bounds = bounds.united(screen.geometry())
    areas = [QRectF(screen.geometry().translated(-bounds.x(), -bounds.y()))
             for screen in screen_list]
    return bounds, areas
