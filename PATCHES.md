# Changes from upstream

This is the Asciiverse packaging of
[Terminal Bike](https://github.com/j-un/terminalbike) by Jun Tanaka, a side-on
bike race for the terminal in Go (MIT, `LICENSE`). Upstream is the `upstream`
remote; this build is `main` at af0b10c (November 30, 2026): version 1.5.0 and
newer libraries. The `asciiverse` branch carries the changes below. The bike,
the track, the speeds and the rivals are upstream's.

## Code

- **Best times are kept** (`times.go`, new; `session.go`): the three fastest
  races are in `$XDG_STATE_HOME/terminalbike/best-times.json` (default
  `~/.local/state/terminalbike`; Windows `%LOCALAPPDATA%\terminalbike`), where
  upstream forgets them on leaving. The auto player's times are still not kept.
- **Session log** (`session.go`, new; a few lines in `main.go`):
  `LOG_LEVEL=info terminalbike 2>bike.log` has the races, crashes, jumps,
  overheating and finishes; `debug` adds keys and the state twice a second.
- **Narrow windows** (`drawFooter` in `main.go`): below 90 columns the line
  under the track is set closer, so that the whole TEMP gauge fits in 80, and
  OVERHEAT! goes below the gauge when there is no room beside it.
- **Texts** (`main.go`): arrows and `»` no longer leave gaps after them, and the
  opening screen names the lane keys as they are, `ws/kj` for `wk/jk`.

The game opens no connections and looks for no updates.

## Packaging

- Upstream's workflows and Dependabot settings are removed on this branch (its
  release workflow starts on tags like ours).
- `.github/workflows/asciiverse-release.yml`, `asciiverse/build.sh` (new): av
  archives for Linux (static), macOS and Windows, on x86-64 and ARM64, plus
  SHA256SUMS, on a `*-av.*` tag.
- `.github/workflows/asciiverse-smoke.yml`, `asciiverse/smoke-local.py`,
  `asciiverse/play-check.py`, `asciiverse/bike.py` (new): hub's smoke test
  against this repo's own release, then whole races by script.
- `asciiverse/record-preview.py` (new): the catalog preview.
- `asciiverse/terminalbike.toml`, `.md`, `.cast` (new): the catalog manifest,
  store page and preview.
- `README.md`: how to get this edition, where the times are, the log.
- `CLAUDE.md` is ours; upstream's notes on the code are in it.
- `PATCHES.md`, `UPSTREAM.md` (new): notes.
