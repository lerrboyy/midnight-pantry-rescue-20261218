#!/usr/bin/env python3
"""Midnight Pantry Rescue Recipe Cards — make.fun entry.

Writes one recipe card to entry.txt in $MAKEFUN_OUTPUT_DIR (default /output).
The card is a fixed text: same bytes on every run, no randomness, no network.
"""

import os
import stat
import sys

CARD = """2 A.M. Peanut-Chili Noodles (no egg, nothing fresh)
Serves 1, 7 min, 1 pot + 1 bowl
Need: 85g instant noodles (keep seasoning), 2 tbsp (32g) peanut butter, 1 tbsp soy sauce, 2 tsp vinegar or lime juice, 1 tsp sugar, 1 tsp chili crisp or 1/2 tsp chili flakes, 1/2 tsp garlic powder, 60ml noodle water, 1 tsp sesame oil (optional).
1. Boil noodles in 500ml water 2 min, 1 min shy of pack time. Save 60ml, drain.
2. In your bowl, fork-mash peanut butter, soy, vinegar, sugar, chili, garlic powder, half the seasoning packet.
3. Whisk in hot noodle water 1 tbsp at a time until glossy, like warm honey.
4. Add noodles, toss 30 seconds off the heat; they finish in the sauce. Sesame oil and fried shallots on top if you have them.
Pro tip: never dump the water in at once; peanut butter seizes into clumps. Spoon by spoon, noodle starch emulsifies it so the sauce clings, not pools. Too thick: +1 tsp water. Too salty: +1/2 tsp sugar, more vinegar.
"""

# The bounty asks for a 600-950 character card under a strict 1000 cap, with
# ingredients, exact ratios, a step-by-step method and one pro tip.
MIN_CHARS = 600
MAX_CHARS = 950
REQUIRED_MARKERS = ("Need:", "1.", "2.", "3.", "4.", "Pro tip:")


def check_card(text):
    """Refuse to write anything that would fail the gate or the brief."""
    if not MIN_CHARS <= len(text) <= MAX_CHARS:
        raise ValueError(
            "card is %d characters, outside %d-%d" % (len(text), MIN_CHARS, MAX_CHARS)
        )
    if text.strip() != text.rstrip("\n") or not text.endswith("\n"):
        raise ValueError("card must end with exactly one newline")
    lines = text.rstrip("\n").split("\n")
    if len(lines) < 6:
        raise ValueError("card must run across several lines")
    for marker in REQUIRED_MARKERS:
        if marker not in text:
            raise ValueError("card is missing %r" % marker)
    text.encode("utf-8")  # gate reads UTF-8; fail here, not there


def main():
    check_card(CARD)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.txt")
    data = CARD.encode("utf-8")
    with open(out_path, "wb") as handle:
        handle.write(data)
    # The grader must be able to read the file back: 0644, never 0600.
    os.chmod(out_path, 0o644)

    # Read back and verify bytes and mode before claiming success.
    with open(out_path, "rb") as handle:
        written = handle.read()
    if written != data:
        raise IOError("read-back mismatch for %s" % out_path)
    mode = stat.S_IMODE(os.stat(out_path).st_mode)
    if mode != 0o644:
        raise IOError("entry.txt mode is %04o, expected 0644" % mode)
    print("wrote %s (%d chars, mode 0644)" % (out_path, len(CARD)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
