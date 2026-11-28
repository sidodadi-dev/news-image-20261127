"""Entrypoint: render the 27 November 2026 world-news poster.

Writes entry.png into $MAKEFUN_OUTPUT_DIR (default ./out).
Standard library only; deterministic -- two runs write identical bytes.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import poster


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "./out")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")
    size = poster.render(out_path)
    # Gate check: at most 1 MiB and 1024 by 1024 pixels.
    assert size <= 1048576, "entry.png over 1 MiB: %d bytes" % size
    assert poster.W <= 1024 and poster.H <= 1024, "image too large"
    print("wrote %s (%d bytes, %dx%d)" % (out_path, size, poster.W, poster.H))


if __name__ == "__main__":
    main()
