from pathlib import Path


def test_theme_icon_is_packaged_separately():
    path = (
        Path(__file__).resolve().parents[1]
        / "addons/cats-edition-theme/icon.png"
    )
    assert path.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"
