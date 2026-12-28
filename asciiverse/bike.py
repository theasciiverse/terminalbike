"""Terminal Bike in a pseudo-terminal on any system, and a rider that reads
the track from the screen, for play-check.py and record-preview.py.
Needs pyte and ptyprocess (on Windows pywinpty).
"""
import os
import re
import signal
import subprocess
import sys
import threading
import time

import pyte

WINDOWS = sys.platform == "win32"
KEYS = {"up": "\x1b[A", "down": "\x1b[B", "right": "\x1b[C", "left": "\x1b[D",
        "enter": "\r", "esc": "\x1b", "space": " "}
LANES, RIDER = 5, 12  # as in main.go


def green(color):
    """The cool part of the TEMP gauge; Windows gives the color in numbers."""
    return color == "green" or (len(color) == 6 and color[2:4] > max(color[:2], color[4:]))


class Bike:
    def __init__(self, program, home, cols=100, rows=30):
        self.log = os.path.join(home, "bike.log")
        open(self.log, "w").close()
        self.size = cols, rows
        self.screen = pyte.Screen(cols, rows)
        self.stream = pyte.Stream(self.screen)
        self.lock = threading.Lock()
        self.output = []  # (seconds since the start, text)
        self.started = time.time()
        env = {k: v for k, v in os.environ.items()
               if not k.startswith(("VTE_", "TERM_PROGRAM", "KITTY_", "WT_", "TMUX"))}
        env.update(HOME=home, USERPROFILE=home, XDG_STATE_HOME=os.path.join(home, "state"),
                   LOG_LEVEL="debug", TERM="xterm-256color", COLORTERM="truecolor",
                   LANG="C.UTF-8", USER="player", LOGNAME="player")
        if WINDOWS:
            from winpty import PtyProcess
            script = os.path.join(home, "bike.cmd")
            with open(script, "w") as file:
                file.write(f"@{subprocess.list2cmdline([program])} 2>\"{self.log}\"\n@exit %errorlevel%\n")
            self.pty = PtyProcess.spawn(["cmd.exe", "/c", script], dimensions=(rows, cols), env=env)
        else:
            from ptyprocess import PtyProcessUnicode
            self.pty = PtyProcessUnicode.spawn(
                ["/bin/sh", "-c", 'log=$1; shift; exec "$@" 2>"$log"', "sh", self.log, program],
                dimensions=(rows, cols), env=env)
        threading.Thread(target=self.read, daemon=True).start()

    def read(self):
        while True:
            try:
                text = self.pty.read(65536)
            except Exception:
                return
            for query, answer in (("\x1b[6n", "\x1b[1;1R"), ("\x1b[c", "\x1b[?62;22c")):
                if query in text:
                    self.pty.write(answer)
            self.output.append((time.time() - self.started, text))
            with self.lock:
                self.stream.feed(text)

    def key(self, *names, pause=0.0):
        for name in names:
            self.pty.write(KEYS.get(name, name))
            time.sleep(pause)

    def lines(self):
        with self.lock:
            return list(self.screen.display)

    def shows(self, text):
        return any(text in line for line in self.lines())

    def count(self, message):
        with open(self.log, encoding="utf-8", errors="replace") as file:
            return len(re.findall(rf"\bmsg={message}\b", file.read()))

    def wait(self, what, ready, seconds=20):
        end = time.time() + seconds
        while not ready():
            if time.time() > end or not self.pty.isalive():
                print("\n".join(self.lines()))
                self.stop()
                sys.exit(f"MISSING: {what}")
            time.sleep(0.05)
        print(f"{time.time() - self.started:5.1f} s  {what}", flush=True)

    def resize(self, cols, rows):
        with self.lock:
            self.size = cols, rows
            self.screen.resize(rows, cols)
        self.pty.setwinsize(rows, cols)

    def track(self):
        """(rider's lane, in the air, {lane: [(distance, sign), ...]})."""
        lines = self.lines()
        top = max((self.size[1] - 15) // 2, 0) + 2
        lane, flying = None, False
        for row in range(top - 1, top + 2 * LANES):
            if lines[row][RIDER - 1] == "=" and lines[row][RIDER] in ">^*":
                flying = lines[row][RIDER] == "^"
                lane = (row - top + flying) // 2
        ahead = {n: [(x - RIDER, sign) for x, sign in enumerate(lines[top + 2 * n])
                     if x > RIDER and sign in "#~@/»"] for n in range(LANES)}
        return lane, flying, ahead

    def heat(self):
        """How much of the TEMP gauge is red, 0 to 1."""
        with self.lock:
            for y, line in enumerate(self.screen.display):
                if (at := line.find("TEMP ")) >= 0:
                    cells = [self.screen.buffer[y][x].bg for x in range(at + 5, min(at + 25, self.size[0]))]
                    return 1 - sum(map(green, cells)) / 20
        return 0.0

    def ride(self, seconds=90, boil=False):
        """Rides until the finish: away from trouble, over ramps, through cool
        zones when hot, turbo while the engine can take it (with boil, once
        until it can't)."""
        finished = self.count("finish")
        turbo_at, moved_at, resting = 0.0, 0.0, False
        end = time.time() + seconds
        while time.time() < end and self.pty.isalive():
            time.sleep(0.03)
            if self.shows("FINISH!"):
                self.wait("the finish", lambda: self.count("finish") > finished, 5)
                return
            lane, flying, ahead = self.track()
            now = time.time()
            if lane is None or flying or self.shows("CRASH!!"):
                continue
            heat, turbo = self.heat(), self.shows("Mode: Turbo")
            boil = boil and not self.count("overheat")
            resting = not boil and (heat > 0.75 or (resting and heat > 0.2))

            def worth(n):
                trouble = min([d for d, s in ahead[n] if s in "#~@"] + [60])
                nice = min([d for d, s in ahead[n] if s == "/" or (s == "»" and heat > 0.3)] + [99])
                return trouble + (12 if nice < trouble else 0)

            best = max(range(LANES), key=lambda n: (worth(n) - 4 * abs(n - lane)))
            step = (best > lane) - (best < lane)
            if step and now - moved_at > 0.09:
                beside = [d for d, s in ahead[lane + step] if s in "#~@"]
                if not beside or min(beside) > 4:
                    self.key("down" if step > 0 else "up")
                    moved_at = now
                    continue
            if turbo == resting and now - turbo_at > 0.35:
                self.key("space")
                turbo_at = now
            elif not turbo and not self.shows("Mode: Accel"):
                self.key("right")
        self.stop()
        sys.exit("NEVER FINISHED")

    def leaves(self, seconds=10):
        end = time.time() + seconds
        while self.pty.isalive() and time.time() < end:
            time.sleep(0.1)
        if self.pty.isalive():
            self.stop()
            sys.exit("DOES NOT EXIT")
        if self.pty.exitstatus:
            sys.exit(f"exit status {self.pty.exitstatus}")

    def stop(self):
        if self.pty.isalive():
            self.pty.terminate(force=True) if WINDOWS else self.pty.kill(signal.SIGKILL)
