"""Plays Terminal Bike on any system: a race to the finish by reading the
track, a look at the auto player, leaving, and the best time still there after
starting again. Fails when something is not what it should be. For the smoke
workflow.

    python play-check.py PATH/TO/terminalbike
    (pip install pyte ptyprocess; on Windows pyte pywinpty)
"""
import json
import os
import sys
import tempfile

from bike import Bike

program = os.path.abspath(sys.argv[1])
home = tempfile.mkdtemp()
kept = os.path.join(home, "state", "terminalbike", "best-times.json")


def times():
    with open(kept, encoding="utf-8") as file:
        return json.load(file)


print("--- a race")
bike = Bike(program, home)
bike.wait("the opening screen", lambda: bike.shows("to Start"))
bike.key("enter")
bike.wait("go", lambda: bike.count("go"))
bike.ride()
bike.wait("the time on the screen", lambda: bike.shows("1st"))
first = times()
assert len(first) == 1 and 15 < first[0] < 90, first
print(f"         {first[0]:.2f} seconds, {bike.count('crash')} crashes, {bike.count('jump')} jumps")

print("--- the auto player")
bike.key("q")
bike.wait("the opening screen", lambda: bike.shows("to Start"))
bike.key("a")
bike.wait("auto play", lambda: bike.shows("AUTO PLAY"))
bike.wait("its finish", lambda: bike.count("finish") == 2, 90)
assert times() == first, "the auto player's time was kept"
bike.wait("its next race", lambda: bike.count("countdown") == 3, 30)
bike.key("esc")
bike.wait("the opening screen", lambda: bike.shows("to Start"))
bike.key("q")
bike.leaves()

print("--- started again, at 80x16")
bike = Bike(program, home, 80, 16)
bike.wait("the opening screen", lambda: bike.shows("to Start"))
bike.key("space")
bike.wait("go", lambda: bike.count("go"))
bike.ride()
bike.wait("both times on the screen", lambda: bike.shows("2nd"))
assert len(times()) == 2 and first[0] in times(), times()
print("\n".join(bike.lines()))
bike.key("q")
bike.wait("the opening screen", lambda: bike.shows("to Start"))
bike.key("esc")
bike.leaves()
print("ok", times())
