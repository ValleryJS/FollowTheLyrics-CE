import importlib.util
import json
import logging
import os
import re
import shutil
import sys
import tempfile
import zipfile
from dataclasses import dataclass
from pathlib import Path
from pathlib import PurePosixPath
from types import ModuleType

from followthelyrics import version

logger = logging.getLogger(__name__)
ID_PATTERN = re.compile(r"[a-z0-9][a-z0-9_-]{1,63}\Z")
MAX_ARCHIVE_BYTES = 80 * 1024 * 1024
MAX_EXPANDED_BYTES = 160 * 1024 * 1024


class AddonError(ValueError):
    pass


@dataclass
class AddonInfo:
    id: str
    name: str
    version: str
    description: str = ""
    enabled: bool = False
    approved: bool = False
    error: str = ""


class AddonAPI:
    api_version = 1

    def __init__(self, addon_id: str, manager=None):
        self.addon_id = addon_id
        self.app_version = version.current()
        self.data_dir = str(manager.root / addon_id / "data") if manager else ""
        if manager is not None:
            Path(self.data_dir).mkdir(parents=True, exist_ok=True)
        self._manager = manager

    def get_setting(self, key: str, default=None):
        if self._manager is None:
            return default
        return self._manager.get_settings(self.addon_id).get(key, default)

    def get_settings(self) -> dict:
        if self._manager is None:
            return {}
        return self._manager.get_settings(self.addon_id)

    def log(self, message: str) -> None:
        logger.info("Add-on %s: %s", self.addon_id, message)


class AddonManager:
    def __init__(self, data_dir: str | Path):
        self.root = Path(data_dir) / "addons"
        self.root.mkdir(parents=True, exist_ok=True)
        self.state_path = self.root / "state.json"
        self.modules: dict[str, ModuleType] = {}
        self.errors: dict[str, str] = {}
        self.state = self._read_state()
        for addon_id, state in list(self.state.items()):
            if state.get("enabled"):
                try:
                    self._load(addon_id)
                except (AddonError, OSError, Exception) as exc:
                    self.errors[addon_id] = str(exc)
                    logger.exception("Could not start add-on %s", addon_id)

    def _read_state(self) -> dict:
        try:
            value = json.loads(self.state_path.read_text(encoding="utf-8"))
            return value if isinstance(value, dict) else {}
        except (OSError, ValueError):
            return {}

    def _write_state(self) -> None:
        fd, temp = tempfile.mkstemp(
            prefix="state-", suffix=".json", dir=self.root
        )
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as stream:
                json.dump(self.state, stream, indent=2)
            os.replace(temp, self.state_path)
        finally:
            if os.path.exists(temp):
                os.unlink(temp)

    @staticmethod
    def _manifest(data: object) -> dict:
        if not isinstance(data, dict):
            raise AddonError("Invalid add-on manifest")
        addon_id = data.get("id")
        if not isinstance(addon_id, str) or not ID_PATTERN.fullmatch(addon_id):
            raise AddonError("Invalid add-on ID")
        if data.get("api_version") != 1:
            raise AddonError("Unsupported add-on API version")
        if data.get("type", "ftl") != "ftl":
            raise AddonError(
                "Only FTL add-ons can be installed as Python modules"
            )
        if not isinstance(data.get("name"), str) or not data["name"].strip():
            raise AddonError("Missing add-on name")
        if not isinstance(data.get("version"), str) or not data["version"]:
            raise AddonError("Missing add-on version")
        entry = data.get("entry")
        if not isinstance(entry, str) or not re.fullmatch(
            r"[a-zA-Z0-9_-]+\.py", entry
        ):
            raise AddonError("Invalid add-on entry file")
        options = data.get("settings", [])
        if not isinstance(options, list) or len(options) > 30:
            raise AddonError("Invalid add-on settings")
        seen = set()
        for item in options:
            if not isinstance(item, dict):
                raise AddonError("Invalid add-on setting definition")
            key = item.get("key")
            kind = item.get("type")
            if (
                not isinstance(key, str)
                or not re.fullmatch(r"[a-z][a-z0-9_]{0,63}", key)
                or key in seen
                or kind not in ("text", "boolean")
            ):
                raise AddonError("Invalid add-on setting definition")
            if not isinstance(item.get("label", ""), str):
                raise AddonError("Invalid setting label")
            default = item.get("default", False if kind == "boolean" else "")
            if not isinstance(default, bool if kind == "boolean" else str):
                raise AddonError("Invalid setting default")
            seen.add(key)
        platforms = data.get("platforms", [])
        if platforms and (
            not isinstance(platforms, list)
            or len(platforms) > 3
            or any(p not in ("win32", "linux", "darwin") for p in platforms)
        ):
            raise AddonError("Invalid supported platforms")
        for field in ("min_ftl_version", "max_ftl_version"):
            if field in data and not re.fullmatch(
                r"[0-9]+(?:\.[0-9]+){1,3}", str(data[field])
            ):
                raise AddonError(f"Invalid {field}")
        if "theme_icon" in data and data["theme_icon"] != "icon.png":
            raise AddonError("Invalid theme icon path")
        return data

    @staticmethod
    def _version_tuple(value: str) -> tuple[int, ...]:
        parts = tuple(int(part) for part in value.split("."))
        return (*parts, 0, 0, 0, 0)[:4]

    def _check_compatibility(self, manifest: dict) -> None:
        platforms = manifest.get("platforms", [])
        if platforms and sys.platform not in platforms:
            raise AddonError("Add-on does not support this operating system")
        current = self._version_tuple(version.current())
        minimum = manifest.get("min_ftl_version")
        maximum = manifest.get("max_ftl_version")
        if minimum and current < self._version_tuple(minimum):
            raise AddonError(f"Add-on requires FTL {minimum} or newer")
        if maximum and current > self._version_tuple(maximum):
            raise AddonError(f"Add-on does not support FTL after {maximum}")

    def setting_definitions(self, addon_id: str) -> list[dict]:
        return self._installed_manifest(addon_id).get("settings", [])

    def get_settings(self, addon_id: str) -> dict:
        definitions = self.setting_definitions(addon_id)
        stored = self.state.get(addon_id, {}).get("settings", {})
        if not isinstance(stored, dict):
            stored = {}
        values = {}
        for item in definitions:
            fallback = False if item["type"] == "boolean" else ""
            default = item.get("default", fallback)
            value = stored.get(item["key"], default)
            expected = bool if item["type"] == "boolean" else str
            if not isinstance(value, expected):
                value = default
            values[item["key"]] = value
        return values

    def set_settings(self, addon_id: str, values: dict) -> None:
        current = self.get_settings(addon_id)
        definitions = {
            item["key"]: item for item in self.setting_definitions(addon_id)
        }
        for key, value in values.items():
            setting = definitions.get(key)
            if setting is None or not isinstance(
                value, bool if setting["type"] == "boolean" else str
            ):
                raise AddonError(f"Invalid setting: {key}")
            if isinstance(value, str) and len(value) > 2048:
                raise AddonError(f"Setting too long: {key}")
        current.update(values)
        state = self.state.setdefault(addon_id, {})
        state["settings"] = current
        self._write_state()
        module = self.modules.get(addon_id)
        callback = (
            getattr(module, "on_settings_changed", None) if module else None
        )
        if callable(callback):
            try:
                callback(dict(current))
            except Exception as exc:
                self.errors[addon_id] = str(exc)
                logger.exception("Add-on %s failed updating settings", addon_id)

    def _installed_manifest(self, addon_id: str) -> dict:
        if not ID_PATTERN.fullmatch(addon_id):
            raise AddonError("Invalid add-on ID")
        path = self.root / addon_id / "manifest.json"
        try:
            return self._manifest(json.loads(path.read_text(encoding="utf-8")))
        except (OSError, ValueError) as exc:
            raise AddonError(f"Cannot read add-on {addon_id}: {exc}") from exc

    def list_addons(self) -> list[AddonInfo]:
        items = []
        for path in sorted(self.root.iterdir()):
            if not path.is_dir() or not ID_PATTERN.fullmatch(path.name):
                continue
            try:
                manifest = self._installed_manifest(path.name)
            except AddonError:
                continue
            state = self.state.get(path.name, {})
            items.append(
                AddonInfo(
                    id=path.name,
                    name=manifest["name"],
                    version=manifest["version"],
                    description=str(manifest.get("description", "")),
                    enabled=path.name in self.modules,
                    approved=bool(state.get("approved")),
                    error=self.errors.get(path.name, ""),
                )
            )
        return items

    def _prepare_archive(self, archive: str | Path) -> tuple[dict, Path]:
        archive = Path(archive)
        if archive.stat().st_size > MAX_ARCHIVE_BYTES:
            raise AddonError("Add-on ZIP exceeds size limit")
        with zipfile.ZipFile(archive) as source:
            members = source.infolist()
            if (
                len(members) > 256
                or sum(i.file_size for i in members) > MAX_EXPANDED_BYTES
            ):
                raise AddonError("Add-on ZIP exceeds extraction limits")
            if "manifest.json" not in source.namelist():
                raise AddonError("ZIP must contain manifest.json at its root")
            manifest = self._manifest(json.loads(source.read("manifest.json")))
            if manifest["entry"] not in source.namelist():
                raise AddonError("Entry file is missing from the ZIP")
            for member in members:
                name = member.filename
                path = PurePosixPath(name)
                if (
                    path.is_absolute()
                    or ".." in path.parts
                    or "\\" in name
                    or ":" in name
                    or (member.external_attr >> 16) & 0o170000 == 0o120000
                ):
                    raise AddonError("ZIP contains an unsafe file path")
            temporary = Path(tempfile.mkdtemp(prefix="addon-", dir=self.root))
            try:
                source.extractall(temporary)
            except Exception:
                shutil.rmtree(temporary)
                raise
        return manifest, temporary

    def install(self, archive: str | Path, approved: bool = False) -> AddonInfo:
        manifest, temporary = self._prepare_archive(archive)
        addon_id = manifest["id"]
        try:
            self._check_compatibility(manifest)
        except AddonError:
            shutil.rmtree(temporary)
            raise
        target = self.root / addon_id
        try:
            if target.exists():
                raise AddonError(f"Add-on {addon_id} is already installed")
            temporary.rename(target)
        finally:
            if temporary.exists():
                shutil.rmtree(temporary)
        self.state[addon_id] = {"enabled": False, "approved": bool(approved)}
        self._write_state()
        return next(item for item in self.list_addons() if item.id == addon_id)

    def update(
        self, addon_id: str, archive: str | Path, approved: bool = False
    ) -> AddonInfo:
        self._installed_manifest(addon_id)
        manifest, staged = self._prepare_archive(archive)
        if manifest["id"] != addon_id:
            shutil.rmtree(staged)
            raise AddonError("Updated add-on ID does not match installation")
        try:
            self._check_compatibility(manifest)
        except AddonError:
            shutil.rmtree(staged)
            raise

        original_state = dict(self.state.get(addon_id, {}))
        was_enabled = addon_id in self.modules
        target = self.root / addon_id
        backup = Path(tempfile.mkdtemp(prefix="addon-backup-", dir=self.root))
        backup.rmdir()
        moved_old = False
        try:
            if was_enabled:
                self.disable(addon_id)
            target.rename(backup)
            moved_old = True
            staged.rename(target)
            if was_enabled:
                self._load(addon_id)
            self.state[addon_id] = {
                **original_state,
                "enabled": was_enabled,
                "approved": approved or bool(original_state.get("approved")),
            }
            self.errors.pop(addon_id, None)
            self._write_state()
        except Exception as exc:
            if moved_old:
                if target.exists():
                    shutil.rmtree(target)
                backup.rename(target)
            self.modules.pop(addon_id, None)
            if was_enabled:
                try:
                    self._load(addon_id)
                except Exception:
                    logger.exception(
                        "Could not restart original add-on %s", addon_id
                    )
            self.state[addon_id] = original_state
            self._write_state()
            raise AddonError(
                f"Update failed; previous add-on restored: {exc}"
            ) from exc
        finally:
            if staged.exists():
                shutil.rmtree(staged)
            if backup.exists():
                shutil.rmtree(backup)
        return next(item for item in self.list_addons() if item.id == addon_id)

    def _load(self, addon_id: str) -> None:
        manifest = self._installed_manifest(addon_id)
        self._check_compatibility(manifest)
        entry = self.root / addon_id / manifest["entry"]
        spec = importlib.util.spec_from_file_location(
            f"ftl_addon_{addon_id.replace('-', '_')}", entry
        )
        if spec is None or spec.loader is None:
            raise AddonError("Could not load add-on entry point")
        module = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = module
        try:
            spec.loader.exec_module(module)
            callback = getattr(module, "on_enable", None)
            if callable(callback):
                callback(AddonAPI(addon_id, self))
        except Exception:
            sys.modules.pop(spec.name, None)
            raise
        self.modules[addon_id] = module

    def enable(self, addon_id: str) -> None:
        if addon_id in self.modules:
            return
        self._load(addon_id)
        self.errors.pop(addon_id, None)
        self.state.setdefault(addon_id, {})["enabled"] = True
        self._write_state()

    def disable(self, addon_id: str) -> None:
        module = self.modules.pop(addon_id, None)
        if module is not None:
            callback = getattr(module, "on_disable", None)
            if callable(callback):
                try:
                    callback()
                except Exception:
                    logger.exception(
                        "Add-on %s failed during shutdown", addon_id
                    )
            sys.modules.pop(module.__name__, None)
        self.errors.pop(addon_id, None)
        self.state.setdefault(addon_id, {})["enabled"] = False
        self._write_state()

    def uninstall(self, addon_id: str) -> None:
        self._installed_manifest(addon_id)
        self.disable(addon_id)
        shutil.rmtree(self.root / addon_id)
        self.state.pop(addon_id, None)
        self._write_state()

    def external_version(self, addon_id: str) -> str | None:
        if not ID_PATTERN.fullmatch(addon_id):
            raise AddonError("Invalid add-on ID")
        value = self.state.get(f"external:{addon_id}", {}).get("downloaded")
        return value if isinstance(value, str) else None

    def mark_external_download(self, addon_id: str, version: str) -> None:
        if not ID_PATTERN.fullmatch(addon_id):
            raise AddonError("Invalid add-on ID")
        self.state[f"external:{addon_id}"] = {"downloaded": version}
        self._write_state()

    def prepare_lyrics(self, lines) -> None:
        for addon_id, module in list(self.modules.items()):
            callback = getattr(module, "on_prepare_lyrics", None)
            if callable(callback):
                try:
                    callback(lines)
                except Exception as exc:
                    self.errors[addon_id] = str(exc)
                    logger.exception(
                        "Add-on %s failed preparing lyrics", addon_id
                    )

    def extend_screen_choices(self, choices: dict, screen_list) -> None:
        for addon_id, module in list(self.modules.items()):
            callback = getattr(module, "on_screen_choices", None)
            if callable(callback):
                try:
                    callback(choices, screen_list)
                except Exception as exc:
                    self.errors[addon_id] = str(exc)
                    logger.exception(
                        "Add-on %s failed listing displays", addon_id
                    )

    def screen_layout(self, screen_list, selection):
        for addon_id, module in list(self.modules.items()):
            callback = getattr(module, "on_screen_layout", None)
            if callable(callback):
                try:
                    layout = callback(screen_list, selection)
                    if layout is not None:
                        return layout
                except Exception as exc:
                    self.errors[addon_id] = str(exc)
                    logger.exception(
                        "Add-on %s failed resolving displays", addon_id
                    )
        return None

    def hud_active(self, context: dict) -> bool:
        for addon_id, module in list(self.modules.items()):
            callback = getattr(module, "on_hud_active", None)
            if callable(callback):
                try:
                    if callback(context):
                        return True
                except Exception as exc:
                    self.errors[addon_id] = str(exc)
                    logger.exception("Add-on %s failed checking HUD", addon_id)
        return False

    def render_hud(self, painter, context: dict) -> None:
        for addon_id, module in list(self.modules.items()):
            callback = getattr(module, "on_render_hud", None)
            if callable(callback):
                painter.save()
                try:
                    callback(painter, context)
                except Exception as exc:
                    self.errors[addon_id] = str(exc)
                    logger.exception("Add-on %s failed rendering HUD", addon_id)
                finally:
                    painter.restore()

    def render_text_effects(self, painter, path) -> None:
        for addon_id, module in list(self.modules.items()):
            callback = getattr(module, "on_text_effects", None)
            if callable(callback):
                try:
                    painter.save()
                    callback(painter, path)
                except Exception as exc:
                    self.errors[addon_id] = str(exc)
                    logger.exception(
                        "Add-on %s failed rendering text", addon_id
                    )
                finally:
                    painter.restore()

    def emit(self, callback_name: str, *args) -> None:
        if callback_name not in ("on_track", "on_lyrics"):
            raise AddonError("Unsupported add-on event")
        for addon_id, module in list(self.modules.items()):
            callback = getattr(module, callback_name, None)
            if callable(callback):
                try:
                    callback(*args)
                except Exception as exc:
                    self.errors[addon_id] = str(exc)
                    logger.exception(
                        "Add-on %s failed in %s", addon_id, callback_name
                    )

    def shutdown(self) -> None:
        for addon_id, module in list(self.modules.items()):
            callback = getattr(module, "on_disable", None)
            if callable(callback):
                try:
                    callback()
                except Exception:
                    logger.exception(
                        "Add-on %s failed during shutdown", addon_id
                    )
            sys.modules.pop(module.__name__, None)
        self.modules.clear()
