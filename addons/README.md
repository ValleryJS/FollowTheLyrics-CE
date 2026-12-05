# Optional add-ons

The ZIP files in `releases/` can be installed from the application's Add-ons tab. They are **not** pre-approved entries in the official catalogue.

| ZIP | Function |
| --- | --- |
| `discord-rich-presence.zip` | Discord activity and download button |
| `lyric-effects.zip` | Depth shadows and configurable outlines |
| `music-visualizer.zip` | Instrumental waveform and optional song progress |
| `repeated-chorus.zip` | Repeated chorus styling |
| `multi-monitor.zip` | All-monitor lyric spanning |
| `cats-edition-theme.zip` | Optional Cat's Edition icon |

Install packages individually, enable them under Installed, and use Configure for add-ons with settings. To publish an approved catalogue entry, follow `addons.md` in the repository root.

For developers, the optional callbacks are:

- `on_enable(api)`, `on_disable()`
- `on_track(track)`, `on_lyrics(key, lines)`
- `on_settings_changed(settings)`
- `on_text_effects(painter, path)`
- `on_hud_active(context)`, `on_render_hud(painter, context)`
- `on_prepare_lyrics(lines)`
- `on_screen_choices(options, screens)`, `on_screen_layout(screens, selected)`

Use the render callbacks sparingly. They're invoked on the Qt UI thread. Add-ons with those capabilities must be reviewed carefully because they execute Python inside FTL.
