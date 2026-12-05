# FTL-Cat's Edition

This is my heavily modified version of [FollowTheLyrics](https://github.com/War3l/FollowTheLyrics), originally created by **War3l**.

I started working on this fork because I enjoyed the original application and wanted to experiment with a few ideas of my own. It has since grown into a much larger set of changes, with new features, UI improvements and fixes built on top of War3l's work.

**This is an unofficial fork.** I am not affiliated with War3l, and I am not part of the development team behind the official FollowTheLyrics application. Please don't mistake this repository or its releases for the official version.

## What's different?

Some of the changes in Cat's Edition include:

- Optional add-ons for multi-monitor spanning, lyric effects, Discord Rich Presence, chorus detection and instrumental visualization.
- UI and text-rendering improvements.
- An optional Cat's Edition theme and startup animation.
- An add-on manager with a catalogue, manual ZIP installation, settings and compatibility checks.
- Various bug fixes and quality-of-life changes.

## Downloads

You can find my builds on the [Cat's Edition releases page](https://github.com/ValleryJS/FollowTheLyrics-CE/releases).

If you'd rather use the official application, download it from [War3l's repository](https://github.com/War3l/FollowTheLyrics).

## Building from source

The project uses Python 3.12+ and PyQt6. Install the project dependencies and launch it with:

```bash
python -m pip install -e .
python -m followthelyrics
```

To produce a standalone executable, install the build dependencies and run:

```bash
python -m pip install -e ".[build]"
python tools/build.py
```

## Credits

All credit for creating FollowTheLyrics goes to **War3l**. Cat's Edition would not exist without the original project.

This repository contains my modifications to that project. For issues specific to this fork, please open an issue **here**, not on War3l's repository.

## Optional add-ons

Add-ons are distributed separately. Install the packages in [`addons/releases`](addons/releases) using **Add-ons > Install ZIP manually**. Then enable them in **Installed**. Use **Configure** to adjust each add-on's settings.

The default FTL application runs without these packages. See [the migration notes](UPSTREAM_MIGRATION.md) for what has been extracted and what still needs review before an upstream pull request.
