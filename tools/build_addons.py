from pathlib import Path
from zipfile import ZIP_DEFLATED
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
ADDONS = ROOT / "addons"
PACKAGES = (
    "discord-rich-presence",
    "lyric-effects",
    "music-visualizer",
    "repeated-chorus",
    "multi-monitor",
    "cats-edition-theme",
)


def build_addon(name: str, destination: Path) -> Path:
    if name not in PACKAGES:
        raise ValueError(f"Unknown add-on: {name}")
    source = ADDONS / name
    files = sorted(
        p
        for p in source.rglob("*")
        if p.is_file() and "__pycache__" not in p.parts
    )
    if (
        not (source / "manifest.json").is_file()
        or not (source / "addon.py").is_file()
    ):
        raise FileNotFoundError(f"Incomplete add-on: {name}")
    destination.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(destination, "w", ZIP_DEFLATED, compresslevel=9) as archive:
        for path in files:
            archive.write(path, path.relative_to(source).as_posix())
    return destination


def main() -> None:
    for name in PACKAGES:
        output = build_addon(name, ADDONS / "releases" / f"{name}.zip")
        print(output.relative_to(ROOT))


if __name__ == "__main__":
    main()
