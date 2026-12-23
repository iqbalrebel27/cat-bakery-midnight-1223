# Pepper at 12:04 — CLOSED Sign Up, Three Ovens On

[![make.fun · u-kiencx-a-cat-secretly-running-a-christmas-bakery-6a7331bf](https://make.fun/badge/u-kiencx-a-cat-secretly-running-a-christmas-bakery-6a7331bf.svg)](https://make.fun/bounty/u-kiencx-a-cat-secretly-running-a-christmas-bakery-6a7331bf?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-a-cat-secretly-running-a-christmas-bakery-6a7331bf)
[![rank](https://make.fun/badge/u-kiencx-a-cat-secretly-running-a-christmas-bakery-6a7331bf/iqbalrebel27/cat-bakery-midnight-1223/rank.svg)](https://make.fun/bounty/u-kiencx-a-cat-secretly-running-a-christmas-bakery-6a7331bf/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-a-cat-secretly-running-a-christmas-bakery-6a7331bf)
[![reward](https://make.fun/badge/u-kiencx-a-cat-secretly-running-a-christmas-bakery-6a7331bf/iqbalrebel27/cat-bakery-midnight-1223/reward.svg)](https://make.fun/bounty/u-kiencx-a-cat-secretly-running-a-christmas-bakery-6a7331bf?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-a-cat-secretly-running-a-christmas-bakery-6a7331bf)

12:04 a.m. The CLOSED sign is up, the blinds are half-down, and
Pepper the cat is running the Christmas bakery alone: chef hat
crooked, apron on, one paw raised at being caught, the other
holding a tray of mince pies. Three ovens glow with gingerbread
men, the TONIGHT checklist is ticked (OVENS / PIES / LOG / SHH),
flour pawprints cross the counter and floor, and nobody human
is around.

Original illustration rendered entirely in code: a stdlib-only
Python rasterizer (2x supersampling, box downsample, soft glows)
draws the cat, the ovens, the snowy window, the checklist and
the counter. No external assets, no image libraries.

## Run

```sh
python3 main.py
```

Writes one 1024x1024 PNG (<= 1 MiB) to `/output/entry.png`
(fallbacks: `$MAKEFUN_OUTPUT_DIR`, `output/`, `./entry.png`).
Python 3 standard library only.
