import ast
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ADDONS = ROOT / "addons"
CALLBACKS = {"on_enable", "on_track", "on_lyrics", "on_disable"}
API_MEMBERS = {"log", "addon_id", "app_version", "data_dir"}
MANIFEST_FIELDS = {
    "id",
    "name",
    "version",
    "type",
    "api_version",
    "entry",
    "author",
    "description",
}


def problems(directory: Path) -> list[str]:
    issues = []
    manifest_file = directory / "manifest.json"
    try:
        manifest = json.loads(manifest_file.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return ["Invalid or missing manifest.json"]
    issues.extend(
        f"Missing {field}"
        for field in ("id", "name", "version", "entry", "author")
        if not isinstance(manifest.get(field), str) or not manifest[field]
    )
    if manifest.get("type") != "ftl":
        issues.append("Manifest must declare type ftl")
    if manifest.get("api_version") != 1:
        issues.append("Unsupported API version")
    issues.extend(
        f"Unsupported manifest field: {field}"
        for field in sorted(set(manifest) - MANIFEST_FIELDS)
    )

    entry = manifest.get("entry", "addon.py")
    if not isinstance(entry, str) or "/" in entry or "\\" in entry:
        return [*issues, "Invalid add-on entry"]
    try:
        tree = ast.parse((directory / entry).read_text(encoding="utf-8"))
    except (OSError, SyntaxError):
        return [*issues, "Invalid or missing Python entry"]
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if node.name.startswith("on_") and node.name not in CALLBACKS:
                issues.append(f"Unsupported callback: {node.name}")
        elif isinstance(node, ast.Import):
            issues.extend(
                f"Non-public dependency: {item.name}"
                for item in node.names
                if item.name.split(".")[0] in ("PyQt6", "followthelyrics")
            )
        elif isinstance(node, ast.ImportFrom):
            if (node.module or "").split(".")[0] in (
                "PyQt6",
                "followthelyrics",
            ):
                issues.append(f"Non-public dependency: {node.module}")
        elif isinstance(node, ast.Attribute) and (
            isinstance(node.value, ast.Name)
            and node.value.id in ("api", "app_api", "ftl")
            and node.attr not in API_MEMBERS
        ):
            issues.append(f"Unsupported API member: {node.attr}")
    return sorted(set(issues))


def main() -> int:
    names = sys.argv[1:] or [
        item.name
        for item in ADDONS.iterdir()
        if item.is_dir() and (item / "manifest.json").exists()
    ]
    failed = False
    for name in sorted(names):
        directory = ADDONS / name
        issues = problems(directory)
        if issues:
            failed = True
            print(f"{name}:")
            for issue in issues:
                print(f"  {issue}")
        else:
            print(f"{name}: compatible with documented API v1")
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
