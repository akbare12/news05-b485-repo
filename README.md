# The World in One Day — Saturday 5 December 2026

[![make.fun bounty](https://make.fun/bounty/news-image-20261205/badge.svg)](https://make.fun/bounty/news-image-20261205)
[![rank](https://make.fun/bounty/news-image-20261205/akbare12/news05-b485-repo/rank.svg)](https://make.fun/bounty/news-image-20261205)
[![reward](https://make.fun/bounty/news-image-20261205/akbare12/news05-b485-repo/reward.svg)](https://make.fun/bounty/news-image-20261205)

A single 1024x1024 news sheet for Saturday 5 December 2026: 30 numbered
stories, 13 pictured scenes, 7 KPI figures, a world map whose pins match
the story numbers, an ALSO list (14-30), and a two-line DATE CHECK box.
Every story carries a source label and a status pill
(CONFIRMED / REPORTED / CLAIM).

`gen.py` renders `entry.png` with Pillow at build time; `main.py` is
standard-library only and copies `entry.png` into `MAKEFUN_OUTPUT_DIR`.
Claims stay labelled CLAIM and scheduled events stay scheduled; the
DATE CHECK box names the 4 December finals deliberately left out.
