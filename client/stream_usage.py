#!/usr/bin/env python3
"""Agent usage: the Claude and Codex screens on one device, taking turns.

The device accepts a single stream client, so "show Claude and Codex" can't be
two processes — it has to be one that holds the connection and swaps what it
draws. That is all this source is: it asks each module for its `Screen` and
hands the list to `burnscreen.run`, which owns the rotation. Each screen is
still drawn by its own `Screen.frame()`, the same one the standalone sources
use, so the rotating version cannot drift from them.

    python stream_usage.py [--host IP] [--claude SECONDS] [--codex SECONDS]

Each screen holds the device for its own number of seconds (the panel's
`claude_secs` / `codex_secs`), so the one you actually use can get most of the
time. 0 leaves a screen out. A screen whose key was rejected is NOT skipped: it
shows the notice in its turn, since that is the thing to go and fix.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import burnscreen as bs                                     # noqa: E402
import config as cfg_mod                                    # noqa: E402
import logs                                                 # noqa: E402
import stream_claude as claude                              # noqa: E402
import stream_codex as codex                                # noqa: E402

MODULES = (claude, codex)


def turn_secs(argv, name):
    """Seconds `name`'s screen holds the device: `--<name> SECONDS`, else the
    panel's saved `<name>_secs`. 0 = leave it out; anything else is at least
    MIN_TURN, below which it is gone before it can be read."""
    v = cfg_mod.load().get(f"{name}_secs", 0)
    for i, a in enumerate(argv):
        if a == f"--{name}" and i + 1 < len(argv):
            v = argv[i + 1]
    try:
        v = float(v)
    except (TypeError, ValueError):
        return 0.0
    return max(bs.MIN_TURN, v) if v > 0 else 0.0


def main():
    logs.setup("usage")
    argv = sys.argv[1:]
    picked = [(m, turn_secs(argv, m.__name__.removeprefix("stream_"))) for m in MODULES]
    picked = [(m, t) for m, t in picked if t] or [(MODULES[0], bs.MIN_TURN)]
    bs.run([m.screen() for m, _ in picked], bs.parse_host(argv),
           turns=[t for _, t in picked], label="usage")


if __name__ == "__main__":
    main()
