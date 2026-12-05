# Cutest Cat Photo Contest

[![make.fun](https://make.fun/badge/u-mfnakmal-cutest-cat-photo-contest-a8f65d39.svg)](https://make.fun/c/u-mfnakmal-cutest-cat-photo-contest-a8f65d39)
[![rank](https://make.fun/badge/u-mfnakmal-cutest-cat-photo-contest-a8f65d39/hiepbui91/cutest-cat-photo-contest/rank.svg)](https://make.fun/c/u-mfnakmal-cutest-cat-photo-contest-a8f65d39)
[![reward](https://make.fun/badge/u-mfnakmal-cutest-cat-photo-contest-a8f65d39/hiepbui91/cutest-cat-photo-contest/reward.svg)](https://make.fun/c/u-mfnakmal-cutest-cat-photo-contest-a8f65d39)

A program that draws the cutest cat picture for the
[make.fun](https://make.fun) bounty **Cutest Cat Photo Contest**
(`u-mfnakmal-cutest-cat-photo-contest-a8f65d39`).

## What it shows

A tiny ginger kitten with big round sparkling eyes peeking over the edge
of a cream knitted blanket at sunset, front paws gripping the blanket's
folded rim, pink nose, whiskers and blushing cheeks — with a small orange
butterfly fluttering by its nose, a warm setting sun and soft bokeh in
the background, and a little ball of yarn with a loose thread in the
corner. The picture is drawn programmatically with pure-stdlib Python
(no PIL, no network): a hand-written scanline painter draws the sunset,
blanket, kitten and butterfly, then encodes the PNG with `zlib` +
`struct`.

The output is deterministic: no timestamps, no unseeded randomness, so two
runs produce byte-identical files.

## Run it

```sh
env MAKEFUN_OUTPUT_DIR=<empty dir> PYTHONHASHSEED=0 python3 -P -s main.py
```

This writes `<dir>/entry.png` — a 1024x1024 PNG, well under the 1 MiB
gate.
