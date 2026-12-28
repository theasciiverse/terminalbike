package main

import (
	"encoding/json"
	"errors"
	"io/fs"
	"os"
	"path/filepath"
	"runtime"
	"sort"
)

// timesPath is where the best times live:
// $XDG_STATE_HOME/terminalbike/best-times.json, or without that variable
// ~/.local/state on Linux and macOS and %LOCALAPPDATA% on Windows.
func timesPath() (string, error) {
	dir := os.Getenv("XDG_STATE_HOME")
	if !filepath.IsAbs(dir) {
		dir = ""
	}
	if dir == "" && runtime.GOOS == "windows" {
		dir = os.Getenv("LOCALAPPDATA")
	}
	if dir == "" {
		home, err := os.UserHomeDir()
		if err != nil {
			return "", err
		}
		dir = filepath.Join(home, ".local", "state")
	}
	return filepath.Join(dir, "terminalbike", "best-times.json"), nil
}

// loadTimes reads the best times: at most three, fastest first. No file yet
// means no times yet.
func loadTimes(path string) ([]float64, error) {
	raw, err := os.ReadFile(path)
	if errors.Is(err, fs.ErrNotExist) {
		return nil, nil
	}
	if err != nil {
		return nil, err
	}
	var all, times []float64
	if err := json.Unmarshal(raw, &all); err != nil {
		return nil, err
	}
	for _, t := range all {
		if t > 0 {
			times = append(times, t)
		}
	}
	sort.Float64s(times)
	if len(times) > 3 {
		times = times[:3]
	}
	return times, nil
}

// saveTimes writes the best times, through a second file so that a crash
// halfway leaves the old ones.
func saveTimes(path string, times []float64) error {
	raw, err := json.Marshal(times)
	if err != nil {
		return err
	}
	if err := os.MkdirAll(filepath.Dir(path), 0o755); err != nil {
		return err
	}
	if err := os.WriteFile(path+".new", append(raw, '\n'), 0o644); err != nil {
		return err
	}
	return os.Rename(path+".new", path)
}
