from pathlib import Path

from tools.check_upstream_addons import problems

ROOT = Path(__file__).resolve().parents[1]
ADDONS = ROOT / "addons"


def test_extracted_addons_require_extra_host_hooks():
    names = (
        "discord-rich-presence",
        "lyric-effects",
        "music-visualizer",
        "repeated-chorus",
        "multi-monitor",
        "cats-edition-theme",
    )
    for name in names:
        assert problems(ADDONS / name), name


def test_public_api_addon_passes(tmp_path):
    (tmp_path / "manifest.json").write_text(
        '{"id": "test", "name": "Test", "version": "1.0.0", '
        '"type": "ftl", "api_version": 1, "entry": "addon.py", '
        '"author": "ValleryJS", "description": "Test"}',
        encoding="utf-8",
    )
    (tmp_path / "addon.py").write_text(
        "def on_enable(api):\n"
        "    api.log(api.app_version)\n"
        "def on_track(track):\n"
        "    pass\n",
        encoding="utf-8",
    )
    assert problems(tmp_path) == []
