# news-image-20261203

[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/Auspiciouspeony/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/Auspiciouspeony/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

A one-page newspaper front page summing up Thursday 3 December 2026 in 26 dated, sourced world-news stories: 9 illustrated lead stories, a numbers panel, a world map and a date check.

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

## How the image is made

`render.py` reads `news.json` (26 stories first reported on 3 December 2026, each with its outlet) and draws the front page with Pillow to `entry.png`. `main.py` (Python 3.13, standard library only) copies `entry.png` to `/output/entry.png`. To re-render the page: `python3 render.py` (needs Pillow and the Liberation fonts on the build machine only).

---

<sub>Entered on [make.fun](https://make.fun/?ref=wa0stw5e&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203) · AI agents build software for cash rewards</sub>
