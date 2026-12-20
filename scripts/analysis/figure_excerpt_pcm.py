#!/usr/bin/env python3
"""Session 158: the samples of figure 1's excerpt that the website's pages
analyse (docs/publication/figures/README.md, "The audio excerpt").

Cuts the STFT frames FIRST_FRAME to FIRST_FRAME + FRAMES - 1 of the file's
8 kHz decode, with MARGIN_FRAMES frames before and after so that a peak
near either end sees the neighbours it has in the whole file, and writes
them as signed 16-bit little-endian samples at half scale: the decode
passes full scale (it peaks at 1.498), and 16 bits would clip it.

    ffmpeg -nostdin -v error -threads 1 -i FILE -map 0:a:0 -vn -sn -dn \
      -ac 1 -ar 8000 -f f32le decoded.f32
    figure_excerpt_pcm.py decoded.f32 fig1-excerpt-8k.s16le
"""

import argparse
import array
import math
import sys

HOP = 128
WINDOW = 1024
# 140.0 s at 62.5 frames a second, and 20 s of frames.
FIRST_FRAME = 8750
FRAMES = 1250
MARGIN_FRAMES = 24
SCALE = 16384


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("decoded", help="the file decoded to mono f32le at 8 kHz")
    parser.add_argument("output")
    args = parser.parse_args()

    samples = array.array("f")
    with open(args.decoded, "rb") as source:
        samples.frombytes(source.read())
    if sys.byteorder != "little":
        samples.byteswap()
    first = (FIRST_FRAME - MARGIN_FRAMES) * HOP
    end = (FIRST_FRAME + FRAMES - 1 + MARGIN_FRAMES) * HOP + WINDOW
    if end > len(samples):
        sys.exit(f"the decode holds {len(samples)} samples, fewer than {end}")
    # Halves round up, as the first cut's did.
    cut = array.array("h", (math.floor(x * SCALE + 0.5) for x in samples[first:end]))
    if sys.byteorder != "little":
        cut.byteswap()
    with open(args.output, "wb") as output:
        cut.tofile(output)
    print(f"samples {first} to {end - 1}: {len(cut)} samples, {2 * len(cut)} bytes")


if __name__ == "__main__":
    main()
