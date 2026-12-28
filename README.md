# Terminal Bike

![title](assets/title.png)
![gameplay](assets/gameplay.png)

Five lanes, one bike, ramps, mud and riders who won't move over. Open the
throttle, hit the turbo, and keep an eye on the engine: after four seconds of
that it boils.

This is the Asciiverse edition: `PATCHES.md` lists what it changes. The game is
Jun Tanaka's, from https://github.com/j-un/terminalbike

## Play

    av install terminalbike
    av play terminalbike

It runs on Linux, macOS and Windows, in a window of **80x16 or larger**. A wider
window shows more of the track ahead. It is one small program: a release archive
from this repository works on its own too.

## Controls

| Key             | Action                                          |
| --------------- | ----------------------------------------------- |
| ↑ / w / k       | Lane up                                         |
| ↓ / s / j       | Lane down                                       |
| → / d / l       | Accelerate                                      |
| ← / a / h       | Brake                                           |
| Space           | Turbo                                           |
| Enter / Space   | Start a normal run (opening screen only)        |
| a               | Start auto-play mode (opening screen only)      |
| q / Esc         | Return to opening (in game) / Quit (on opening) |

## Objects

| Symbol | Meaning                                |
| ------ | -------------------------------------- |
| `#`    | Block, crash on contact               |
| `/`    | Ramp, jump over obstacles             |
| `»`    | Cool zone, instantly cools the engine |
| `~`    | Mud, resets speed to default          |
| `@`    | Rival, crash on contact               |

## Best times

Your three fastest races are kept in
`~/.local/state/terminalbike/best-times.json` (in `$XDG_STATE_HOME` if you set it;
on Windows `%LOCALAPPDATA%\terminalbike\best-times.json`). Delete the file to start
afresh. The auto player's times are forgotten when it stops.

If something goes wrong, `LOG_LEVEL=debug terminalbike 2>bike.log` keeps a log of
the races.

## Build from source

With [Go](https://go.dev/) 1.26 or newer:

    git clone https://github.com/theasciiverse/terminalbike.git
    cd terminalbike
    go build -o terminalbike .

## License

MIT, see [LICENSE](LICENSE).
