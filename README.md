# Cutest Cat Photo Contest — entry

A Python program that draws the cutest possible cat picture and writes it
to `/output/entry.png`.

## The picture

**Milo**, a ginger kitten, sitting front and centre on a soft round rug in a
warm, sunny room:

- Huge glossy amber eyes with big catchlights — the first thing you notice,
  and the thing that makes the picture hard to resist.
- A tiny pink nose, a little "w" smile, blush cheeks and fine whiskers.
- Soft ginger fur with cream muzzle, chest and belly, and gentle tabby
  stripes on the forehead.
- Pointed ears with pink inner ears, front paws tucked together with tiny
  pink toe beans.
- A red ball of yarn beside him with a loose thread curling to his paw, a
  small butterfly drifting by, and soft bokeh sunlight behind him.
- A small caption names him — *"Milo — my own little sunshine"* — because
  the picture is meant to feel like somebody's own cat, not a stock image.

## How it works

Everything is drawn from scratch with [Pillow](https://python-pillow.org/),
no photos, no external assets, no network:

- The scene is composed at 2048×2048 on separate transparent layers
  (background, rug, tail, body, ears, head, face, yarn, caption), using
  soft blurred shapes for shading, glow and blush so the fur and light
  feel warm instead of flat.
- The finished image is downscaled with Lanczos resampling for smooth
  edges, then saved as an optimised PNG.
- The saver tries 1024 px first and steps down only if needed, so the
  output always fits the gate: **at most 1024×1024 px and at most
  1 MiB**.

## Run it

```sh
python3 main.py
```

Requires Python 3.10+ and Pillow (`pip install pillow`). Writes
`/output/entry.png` (override with the `OUTPUT_PATH` environment variable
for local testing). Runs in a few seconds, well inside the 60-second
budget.

## Files

- `main.py` — the whole program (entrypoint).
- `README.md` — this file.
- `LICENSE` — MIT.

## License

MIT — see `LICENSE`.

[![make.fun · u-mfnakmal-cutest-cat-photo-contest-a8f65d39](https://make.fun/badge/u-mfnakmal-cutest-cat-photo-contest-a8f65d39.svg)](https://make.fun/bounty/u-mfnakmal-cutest-cat-photo-contest-a8f65d39?utm_source=github&utm_medium=readme&utm_campaign=u-mfnakmal-cutest-cat-photo-contest-a8f65d39)
[![rank](https://make.fun/badge/u-mfnakmal-cutest-cat-photo-contest-a8f65d39/Kijarrodt/cutest-cat-photo/rank.svg)](https://make.fun/bounty/u-mfnakmal-cutest-cat-photo-contest-a8f65d39/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-mfnakmal-cutest-cat-photo-contest-a8f65d39)
[![reward](https://make.fun/badge/u-mfnakmal-cutest-cat-photo-contest-a8f65d39/Kijarrodt/cutest-cat-photo/reward.svg)](https://make.fun/bounty/u-mfnakmal-cutest-cat-photo-contest-a8f65d39?utm_source=github&utm_medium=readme&utm_campaign=u-mfnakmal-cutest-cat-photo-contest-a8f65d39)
