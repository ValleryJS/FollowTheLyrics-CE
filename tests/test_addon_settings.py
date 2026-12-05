import json
import zipfile

import pytest

from followthelyrics.addons.manager import AddonError
from followthelyrics.addons.manager import AddonManager


def test_addon_settings_are_editable_and_persist(tmp_path):
    z = tmp_path / "plugin.zip"
    with zipfile.ZipFile(z, "w") as archive:
        archive.writestr(
            "manifest.json",
            json.dumps(
                {
                    "id": "settings-test",
                    "name": "Settings test",
                    "api_version": 1,
                    "version": "1.0.0",
                    "entry": "addon.py",
                    "settings": [
                        {
                            "key": "enabled",
                            "type": "boolean",
                            "default": True,
                            "label": "Enabled",
                        },
                        {"key": "client_id", "type": "text", "label": "App ID"},
                    ],
                }
            ),
        )
        archive.writestr(
            "addon.py",
            (
                "def on_enable(api):\n"
                "    global CLIENT\n"
                "    CLIENT = api.get_setting('client_id', '')\n"
            ),
        )
    manager = AddonManager(tmp_path)
    manager.install(z)
    assert manager.get_settings("settings-test") == {
        "enabled": True,
        "client_id": "",
    }
    manager.set_settings("settings-test", {"client_id": "123456789012345678"})
    manager.enable("settings-test")
    assert manager.modules["settings-test"].CLIENT == "123456789012345678"
    reopened = AddonManager(tmp_path)
    assert (
        reopened.get_settings("settings-test")["client_id"]
        == "123456789012345678"
    )
    with pytest.raises(AddonError, match="Invalid setting"):
        manager.set_settings("settings-test", {"missing": "bad"})
    with pytest.raises(AddonError, match="Invalid setting"):
        manager.set_settings("settings-test", {"enabled": "true"})
    reopened.shutdown()
    manager.shutdown()


def test_platform_and_version_restrictions(tmp_path):
    z = tmp_path / "incompatible.zip"
    with zipfile.ZipFile(z, "w") as archive:
        archive.writestr(
            "manifest.json",
            json.dumps(
                {
                    "id": "too-new",
                    "name": "Future add-on",
                    "api_version": 1,
                    "version": "1.0.0",
                    "entry": "addon.py",
                    "min_ftl_version": "999.0.0",
                }
            ),
        )
        archive.writestr("addon.py", "")
    manager = AddonManager(tmp_path)
    with pytest.raises(AddonError, match="requires FTL"):
        manager.install(z)
    assert manager.list_addons() == []
