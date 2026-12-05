# Add-ons

The add-ons in this repository target the extra hooks in Cat's Edition.
They are not compatible with the public FTL API v1 without changes to the host.

War3l's add-on format is documented at
https://github.com/War3l/FollowTheLyrics-Addons/blob/main/how-to.md

| Add-on | Extra functionality needed |
| --- | --- |
| Discord Rich Presence | Add-on settings; an official Discord Presence add-on already exists |
| Lyric Effects | Settings and a text rendering callback |
| Music Visualizer | Settings and HUD rendering callbacks |
| Repeated Chorus | Mutable lyrics preparation callback and internal analysis module |
| Multi-Monitor | Screen choice and geometry callbacks |
| Cat's Edition Theme | Theme icon loading and startup settings |

These packages can still be installed in this development branch. They should
not be submitted to the official catalogue as API v1 add-ons.

Build ZIPs with `python tools/build_addons.py`. Check their compatibility
before publishing with `python tools/check_upstream_addons.py`.

To propose new official hooks, use a separate upstream core pull request. After
the hooks are accepted, update the add-ons to the supported API and submit each
ZIP through the official add-on submission form.
