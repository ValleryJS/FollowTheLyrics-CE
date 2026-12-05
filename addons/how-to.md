# Making an add-on

Follow the official guide:
https://github.com/War3l/FollowTheLyrics-Addons/blob/main/how-to.md

## Package format

An in-app add-on is a ZIP containing `manifest.json` and `addon.py` at
the archive root. The manifest uses `type: "ftl"` and `api_version: 1`.

```json
{
  "id": "example-addon",
  "name": "Example Add-on",
  "version": "1.0.0",
  "type": "ftl",
  "api_version": 1,
  "entry": "addon.py",
  "author": "your-github-name",
  "description": "What the add-on does."
}
```

API v1 supports `on_enable(api)`, `on_track(track)`,
`on_lyrics(key, lines)`, and `on_disable()`. The API object provides
`log(text)`, `addon_id`, `app_version`, and `data_dir`. Track data
includes `title`, `artist`, `album`, `duration`, `position`,
`playing`, `app`, and `key`. Each lyric line contains `time`,
`text`, and `end`.

Use the standard library or include any extra pure-Python modules inside
the ZIP. Keep callbacks fast and handle slow I/O in a separate thread.

## Testing

Install the ZIP with **Add-ons > Install a ZIP**. Read the application logs
for startup errors and messages written using `api.log`.

The Cat's Edition branch also supports additional callbacks for rendering,
screen geometry, lyric preparation, settings, and themes. These are not part
of the official API v1. Packages that depend on them must not be submitted
to the official catalogue until the host supports those hooks.

Run `python tools/check_upstream_addons.py` to check a package's manifest,
callbacks, imports, and API calls. This is a static check, not a substitute
for testing in the official application.

## Publishing

1. Publish a versioned ZIP using an HTTPS link, preferably a GitHub release.
2. Submit it using the [official form](https://github.com/War3l/FollowTheLyrics-Addons/issues/new?template=submit-addon.yml).
3. The submission workflow validates the ZIP and records its SHA-256 hash.
4. Publish updates with the same ID, a higher version, and a new ZIP.

The catalogue is maintained in
[War3l/FollowTheLyrics-Addons](https://github.com/War3l/FollowTheLyrics-Addons),
not in this repository.
