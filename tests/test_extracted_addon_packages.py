from pathlib import Path

import pytest

from followthelyrics.addons.manager import AddonManager


PACKAGES = Path(__file__).resolve().parents[1] / "addons" / "releases"


@pytest.mark.parametrize(
    "name",
    [
        "discord-rich-presence",
        "lyric-effects",
        "music-visualizer",
        "repeated-chorus",
        "multi-monitor",
        "cats-edition-theme",
    ],
)
def test_extracted_addon_installs_disabled(tmp_path, name):
    manager = AddonManager(tmp_path)
    installed = manager.install(PACKAGES / f"{name}.zip")
    assert installed.id == name
    assert installed.enabled is False
    assert installed.approved is False
    assert manager.list_addons()[0].id == name
    manager.shutdown()
