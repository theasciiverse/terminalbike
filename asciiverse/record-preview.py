#!/usr/bin/env python3
"""Records the catalog preview, asciiverse/terminalbike.cast
(hub/RECORDING.md): two races at 100x30, ridden by asciiverse/bike.py. The
first with too much turbo at the start, so the engine boils over; the second with care, and
faster.

    python3 asciiverse/record-preview.py out/terminalbike [out.cast]

Plays until a take is right. Needs pyte and ptyprocess.
"""
import json
import os
import re
import sys
import tempfile
import time

import pyte

from bike import Bike

LONGEST = 59
program = os.path.abspath(sys.argv[1])
here = os.path.dirname(os.path.abspath(__file__))
target = sys.argv[2] if len(sys.argv) > 2 else os.path.join(here, "terminalbike.cast")


def lean(texts):
    """The same output without colors set again to what they already are."""
    style = shown = None
    rest = ""
    for text in texts:
        text = (rest + text).replace("\x1b(B", "")
        whole = re.sub(r"\x1b[^a-zA-Z]*$", "", text)  # a sequence cut in two waits
        rest, text = text[len(whole):], whole
        out = []
        for part in re.split(r"(\x1b\[[0-9;]*m)", text):
            if re.fullmatch(r"\x1b\[0?m", part):
                style = part
            elif re.fullmatch(r"\x1b\[[0-9;]*m", part):
                style = (style or "") + part
            elif part:
                if style != shown:
                    out.append(style)
                    shown = style
                out.append(part)
        yield "".join(out)


for take in range(1, 40):
    home = tempfile.mkdtemp()
    bike = Bike(program, home)
    bike.wait("the opening screen", lambda: bike.shows("to Start"))
    time.sleep(2)
    bike.key("enter")
    bike.wait("go", lambda: bike.count("go"))
    bike.ride(boil=True)
    boiled = bike.count("overheat")
    time.sleep(2.5)
    bike.key("enter")
    bike.wait("go", lambda: bike.count("go") == 2)
    bike.ride()
    time.sleep(3)
    end = time.time() - bike.started
    crashes, jumps = bike.count("crash"), bike.count("jump")
    bike.stop()
    with open(os.path.join(home, "state", "terminalbike", "best-times.json")) as file:
        times = json.load(file)
    with open(bike.log) as file:
        last = [line for line in file if "msg=finish" in line][-1]
    print(f"take {take}: {end:.0f} s, times {times}, {boiled} overheats, {crashes} crashes, {jumps} jumps")
    if end <= LONGEST and boiled and "rank=1" in last and jumps >= 6:
        break
else:
    sys.exit("none of the takes was right")

header = {"version": 3, "term": {"cols": 100, "rows": 30, "type": "xterm-256color"},
          "timestamp": int(time.time()), "idle_time_limit": 2.0,
          "command": "terminalbike", "title": "Terminal Bike",
          "env": {"TERM": "xterm-256color", "COLORTERM": "truecolor", "LANG": "C.UTF-8"}}
with open(target, "w", encoding="utf-8") as file:
    file.write(json.dumps(header) + "\n")
    before = 0.0
    full, small = pyte.Screen(100, 30), pyte.Screen(100, 30)
    feeds = pyte.Stream(full), pyte.Stream(small)
    output = [(at, text) for at, text in list(bike.output) if at <= end]
    for (at, _), text in zip(output, lean(text for _, text in output)):
        file.write(json.dumps([round(at - before, 3), "o", text], ensure_ascii=False) + "\n")
        before = at
        feeds[1].feed(text)
    for _, text in output:
        feeds[0].feed(text)
assert full.buffer == small.buffer, "the lean output looks different"
print(f"{target}: {os.path.getsize(target) / 1e6:.1f} MB")
