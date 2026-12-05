# Add-ons

The official catalogue, creator guide, and submission form are maintained in
[War3l/FollowTheLyrics-Addons](https://github.com/War3l/FollowTheLyrics-Addons).

The application reads:

`https://raw.githubusercontent.com/War3l/FollowTheLyrics-Addons/main/catalog.json`

## Types

- `ftl`: an in-process Python add-on using API v1.
- `external`: a separately installed mod or integration.
- `game`: a game integration supported by the host. The catalogue currently
  includes the Cyberpunk 2077 integration.

The official catalogue lists authors, published versions, URLs, tags,
installation notes, and SHA-256 hashes. Downloaded packages are checked
against the published hash.

## Creating an add-on

Follow [addons/how-to.md](addons/how-to.md) for the ZIP structure and
callback contract, or the official
[creator guide](https://github.com/War3l/FollowTheLyrics-Addons/blob/main/how-to.md)
for the current rules.

For an in-app add-on, put `manifest.json` and the Python entry at the
root of the ZIP. Install the ZIP manually to test it before publishing.

Publish through the
[official submission form](https://github.com/War3l/FollowTheLyrics-Addons/issues/new?template=submit-addon.yml).
The submission workflow downloads the ZIP, verifies its contents, and
records the hash. An add-on update needs a higher version and a new ZIP.

## Cat's Edition extensions

The optional add-ons in `addons/` currently rely on additional callbacks
that only exist in the Cat's Edition development branch. They are not yet
compatible with the documented public API v1. See
[addons/README.md](addons/README.md) and
[UPSTREAM_MIGRATION.md](UPSTREAM_MIGRATION.md) for the outstanding hooks.

Do not publish those ZIPs to the official catalogue until the required
capabilities are available in the official host. The official Discord
Presence add-on is already published under `discord-presence`, with
ValleryJS credited as author.

Python add-ons execute with the permissions of the application process.
Hash verification checks the downloaded bytes but does not make an add-on
safe to run.
