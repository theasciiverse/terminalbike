package main

import (
	"os"
	"path/filepath"
	"slices"
	"testing"
)

func TestTimes_SaveAndLoad(t *testing.T) {
	path := filepath.Join(t.TempDir(), "terminalbike", "best-times.json")
	if got, err := loadTimes(path); err != nil || got != nil {
		t.Fatalf("no file: got %v, %v", got, err)
	}
	want := []float64{21.5, 24.25}
	for range 2 { // the second time over the first file
		if err := saveTimes(path, want); err != nil {
			t.Fatal(err)
		}
	}
	if got, err := loadTimes(path); err != nil || !slices.Equal(got, want) {
		t.Fatalf("got %v, %v; want %v", got, err, want)
	}
}

func TestLoadTimes_KeepsThreeFastest(t *testing.T) {
	path := filepath.Join(t.TempDir(), "best-times.json")
	os.WriteFile(path, []byte("[30, 20, -1, 25, 40]"), 0o644)
	if got, err := loadTimes(path); err != nil || !slices.Equal(got, []float64{20, 25, 30}) {
		t.Fatalf("got %v, %v", got, err)
	}
	os.WriteFile(path, []byte("not times"), 0o644)
	if got, err := loadTimes(path); err == nil || got != nil {
		t.Fatalf("a damaged file: got %v, %v", got, err)
	}
}
