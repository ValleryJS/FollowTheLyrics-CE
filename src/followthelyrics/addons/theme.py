import json
from pathlib import Path

from followthelyrics.config import settings


def current_icon() -> Path | None:
    root = Path(settings.DATA_DIR) / "addons"
    try:
        state = json.loads((root / "state.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if not isinstance(state, dict):
        return None
    for addon_id, info in sorted(state.items()):
        if not isinstance(info, dict) or not info.get("enabled"):
            continue
        folder = root / addon_id
        try:
            manifest = json.loads(
                (folder / "manifest.json").read_text(encoding="utf-8")
            )
        except (OSError, ValueError):
            continue
        icon_name = (
            manifest.get("theme_icon") if isinstance(manifest, dict) else None
        )
        if icon_name != "icon.png":
            continue
        path = folder / icon_name
        if path.is_file():
            return path
    return None


def startup_enabled() -> bool:
    icon = current_icon()
    if icon is None:
        return False
    try:
        state = json.loads(
            (icon.parent.parent / "state.json").read_text(encoding="utf-8")
        )
        options = state.get(icon.parent.name, {}).get("settings", {})
        return options.get("startup_animation", True) is True
    except (OSError, ValueError, AttributeError, TypeError):
        return False
