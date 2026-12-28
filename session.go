package main

import (
	"io"
	"log/slog"
	"os"
	"strings"
)

// The session log: with LOG_LEVEL set (debug, info, warn, error) the race
// goes to stderr, for example
//
//	LOG_LEVEL=info terminalbike 2>bike.log
var session = openLog()

func openLog() *slog.Logger {
	var level slog.Level
	name := os.Getenv("LOG_LEVEL")
	if name == "" || level.UnmarshalText([]byte(strings.ToUpper(name))) != nil {
		return slog.New(slog.NewTextHandler(io.Discard, nil))
	}
	return slog.New(slog.NewTextHandler(os.Stderr, &slog.HandlerOptions{Level: level}))
}

// stateEvery is how many seconds pass between snapshots at the debug level.
const stateEvery = 0.5

// follower compares the game with what it was a frame ago: it logs what
// happened and keeps the best times on disk. The game itself knows of neither.
type follower struct {
	path string // where the best times are, "" if there is no place for them
	was  game
	wait float64
}

// follow gives g the best times of earlier sessions and starts watching it.
func follow(g *game) *follower {
	f := &follower{}
	path, err := timesPath()
	if err != nil {
		session.Error("no place for the best times", "error", err)
	} else {
		f.path = path
		if g.bestTimes, err = loadTimes(path); err != nil {
			session.Error("best times not read", "path", path, "error", err)
		}
	}
	session.Info("start", "cols", g.w, "rows", g.h, "best", g.bestTimes)
	f.was = *g
	return f
}

// step is called after every update.
func (f *follower) step(g *game, dt float64) {
	was := &f.was
	at := []any{"time", g.elapsed.Seconds(), "dist", int(g.distance), "lane", g.playerLane}
	switch {
	case !g.started && was.started:
		session.Info("opening")
	case g.countdown > 0 && was.countdown <= 0:
		session.Info("countdown", "auto", g.autoMode, "obstacles", len(g.obstacles), "rivals", len(g.rivals))
	case g.countdown <= 0 && was.countdown > 0 && g.started:
		session.Info("go")
	}
	if g.crashed && !was.crashed {
		what := "block"
		if len(g.rivals) < len(was.rivals) {
			what = "rival"
		}
		session.Info("crash", append(at, "into", what)...)
	}
	if g.jumping && !was.jumping {
		session.Info("jump", at...)
	}
	if g.overheatTimer > 0 && was.overheatTimer <= 0 {
		session.Info("overheat", at...)
	}
	if g.finishing && !was.finishing {
		session.Info("finish", append(at, "auto", g.autoMode, "rank", g.lastBestRank)...)
		if !g.autoMode && f.path != "" {
			if err := saveTimes(f.path, g.bestTimes); err != nil {
				session.Error("best times not saved", "path", f.path, "error", err)
			}
		}
	}
	if f.wait -= dt; f.wait <= 0 && g.started && !g.finished {
		f.wait = stateEvery
		session.Debug("state", append(at, "speed", int(g.speed), "temp", int(g.temp),
			"turbo", g.turboOn, "accel", g.accelOn, "brake", g.brakeOn)...)
	}
	f.was = *g
}
