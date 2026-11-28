# Saturday 28 November 2026 in One Front Page

[![news-image-20261128](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128)
[![Rank](https://make.fun/badge/news-image-20261128/emasinves0-commits/news-image-20261128/rank.svg)](https://make.fun/bounty/news-image-20261128)
[![Reward](https://make.fun/badge/news-image-20261128/emasinves0-commits/news-image-20261128/reward.svg)](https://make.fun/bounty/news-image-20261128)

**Saturday 28 November 2026 in one front page** — a broadsheet-style poster
summing up the day's world news in a single 1024×1024 image.

## What it is

- **3 leads** — Taiwan votes as China watches; Victoria votes with 2.6M
  already cast; India's parliament to grow by half.
- **10 smalls + 29 more** — 42 stories in total across 9 regions, every
  headline verified against reporting first published on 28 November 2026
  (data to 01:20 UTC — a "day so far" edition).
- **A pinned schematic map** — world map plus Europe and Middle East
  insets, all 42 stories located, pins coloured by region, with a
  de-collision pass so no two pins overlap.
- **The day in numbers, an hour-by-hour UTC strip, and a DATE CHECK**
  panel that names the big stories that are *not* today (NZ election
  deadlock, Macy's parade, Black Friday $13bn, the Kuwait drone strike,
  the failed EU budget summit, Australia's gas law).

## How it is made

The poster is drawn in code, not by an image model — an image model cannot
render 42 verified headlines legibly at this size. `draw28.py` (Python +
Pillow, Noto Sans Condensed) renders `entry.png` deterministically:
re-running it produces byte-identical output. `main.ts` copies `entry.png`
into `$MAKEFUN_OUTPUT_DIR` and verifies it is under the 1 MiB limit.

```sh
python3 draw28.py   # regenerates entry.png (deterministic)
```

## Files

- `entry.png` — the poster, 1024×1024, ~233 KB
- `draw28.py` — the renderer
- `stories28.py` — the verified story set (42 stories, sources, map pins)
- `main.ts` — entrypoint: copies `entry.png` to `$MAKEFUN_OUTPUT_DIR`
