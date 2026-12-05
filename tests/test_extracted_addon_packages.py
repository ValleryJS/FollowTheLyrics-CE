import pytest
from tools.build_addons import build_addon

from followthelyrics.addons.manager import AddonManager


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
    archive = build_addon(name, tmp_path / f"{name}.zip")
    installed = manager.install(archive)
    assert installed.id == name
    assert installed.enabled is False
    assert installed.approved is False
    assert manager.list_addons()[0].id == name
    manager.shutdown()
