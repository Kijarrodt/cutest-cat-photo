[![make.fun · u-mfnakmal-cutest-cat-photo-contest-a8f65d39](https://make.fun/badge/u-mfnakmal-cutest-cat-photo-contest-a8f65d39.svg)](https://make.fun/bounty/u-mfnakmal-cutest-cat-photo-contest-a8f65d39?utm_source=github&utm_medium=readme&utm_campaign=u-mfnakmal-cutest-cat-photo-contest-a8f65d39)
[![rank](https://make.fun/badge/u-mfnakmal-cutest-cat-photo-contest-a8f65d39/Kijarrodt/cutest-cat-photo/rank.svg)](https://make.fun/bounty/u-mfnakmal-cutest-cat-photo-contest-a8f65d39/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-mfnakmal-cutest-cat-photo-contest-a8f65d39)
[![reward](https://make.fun/badge/u-mfnakmal-cutest-cat-photo-contest-a8f65d39/Kijarrodt/cutest-cat-photo/reward.svg)](https://make.fun/bounty/u-mfnakmal-cutest-cat-photo-contest-a8f65d39?utm_source=github&utm_medium=readme&utm_campaign=u-mfnakmal-cutest-cat-photo-contest-a8f65d39)

# Cutest Cat Photo Contest

Entry for the [Cutest Cat Photo Contest](https://make.fun/bounty/u-mfnakmal-cutest-cat-photo-contest-a8f65d39) on make.fun — one picture of a cat, judged on cuteness first, then charm, picture quality, originality, and warmth.

## The picture

`entry.png` is a pre-rendered 1024×1024 PNG portrait of a cat (394,577 bytes — inside the competition gate of at most 1 MiB and 1024×1024). The cat is the clear subject of the shot: big-eyed, warm-lit, and posed to charm rather than staged to impress.

## How it runs

The grading sandbox runs this program with only the Python standard library available — no Pillow, no network. So the entry ships the finished image and `main.py` is a small stdlib-only runner:

```sh
python3 main.py
```

It reads `entry.png` from its own directory, checks the PNG signature and the IHDR chunk (width/height ≤ 1024, file size ≤ 1,048,576 bytes), then copies it to `$MAKEFUN_OUTPUT_DIR/entry.png` (default `/output/entry.png`). Anything invalid fails loudly with a non-zero exit instead of writing a bad image.

## Files

- `main.py` — stdlib-only runner (os, shutil, struct, sys)
- `entry.png` — the cat portrait
- `LICENSE` — MIT

## License

MIT — see [LICENSE](LICENSE).
