# Cat's Edition add-on migration

This branch is a migration candidate for upstream review, not a finished release.

## What changed

- The Club Mode integration, Godot scenes, runtime downloader and CI bundling have been removed.
- Discord Rich Presence now ships as an optional add-on with its own Application ID setting.
- Lyric depth and outlines now render through an optional text-effect callback.
- The instrumental waveform and song progress indicator now render through an optional HUD callback.
- Repeated chorus detection and all-monitor spanning now use optional add-on hooks.
- The Cat's Edition icon is now an optional theme add-on. The default executable keeps FTL branding.
- The add-on manager now supports manifest-defined settings, compatibility requirements and additional callbacks. The Add-ons page includes Configure for add-ons that expose settings.

The rest of the original lyrics application continues to work without the above add-ons installed.

## Install an extracted add-on

Each ZIP in `addons/releases/` contains a `manifest.json` and the add-on files at the ZIP root. Use **Add-ons > Install ZIP manually**, review the warning, and enable the add-on under **Installed**. Use **Configure** for options. The Cat's Edition theme requires restarting FTL to refresh its icon.

The original application's advanced animation controls, base font effects, general multi-screen selection, base startup splash component, cache and networking fixes are still part of the application. This migration is not yet a full upstream extraction of every Cat's Edition change.

## What must be done before an upstream PR

1. Run the entire Windows and Linux CI suite, including Qt UI tests, mypy and Ruff. Only the Python add-on tests were runnable in the preparation environment.
2. Test the Add-ons page on Windows with all six ZIPs, including enabling, configuring, restarting and uninstalling each one.
3. Extract any remaining custom animation controls into explicit extension points if War3l wants them to be optional rather than incorporated as core improvements.
4. Review the general core changes separately (DPI, Linux certificates, crash diagnostics, monitor geometry and bug fixes). Bug fixes should not require optional add-ons.
5. Agree on the official catalogue address, supported API version and maintenance/security process with the original maintainer before submitting.
6. Rebase against the latest upstream source, resolve conflicts and separate the core API PR from the optional add-on package PRs.

## Current limitations

Python add-ons execute in the application process. Catching Python exceptions does not isolate a native crash, malicious code or a blocking call. Manual installation is intentionally marked unverified; approval is a review decision, not a sandbox guarantee. Full process isolation has not yet been implemented.

No new external HTTP or WebSocket API was added. This leaves the communication design open for the original developer's Cyberpunk 2077 integration.


## Official add-on compatibility

War3l publishes the catalogue at
`War3l/FollowTheLyrics-Addons/main/catalog.json`, with SHA-256 verification.
The supported in-process API v1 callbacks are `on_enable`, `on_track`,
`on_lyrics`, and `on_disable`. The API object provides `log`,
`addon_id`, `app_version`, and `data_dir`. The track dictionary includes
`key`. Dependencies must be bundled pure-Python modules or standard library
code.

The fork's rendering, display, settings, and theme hooks are private extensions,
not part of that contract. The extracted packages therefore remain fork-only
until those capabilities are accepted upstream. Their ZIP layout alone does
not establish API compatibility.

An official Discord Presence add-on by ValleryJS is already listed in War3l's
catalogue under `discord-presence`. Do not submit a duplicate of this package.

The application-side catalogue client now reads War3l's repository and accepts
the published `ftl`, `game`, and `external` types. The local add-on API also
provides the official fields. Use `tools/check_upstream_addons.py` to check
local packages for unsupported hooks before any submission.
