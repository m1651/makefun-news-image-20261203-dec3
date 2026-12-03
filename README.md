# The World in One Day — Thursday 3 December 2026

[![Competition](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/competitions/news-image-20261203)
[![Rank](https://make.fun/badge/news-image-20261203/m1651/makefun-news-image-20261203-dec3/rank.svg)](https://make.fun/competitions/news-image-20261203)
[![Reward](https://make.fun/badge/news-image-20261203/m1651/makefun-news-image-20261203-dec3/reward.svg)](https://make.fun/competitions/news-image-20261203)

One image summing up Thursday 3 December 2026's world news, drawn entirely
in code by `main.py` (Python 3.13, standard library only, no network).

## What the image shows

A newspaper front page for 3 December 2026:

- **Lead story — Kyiv hit in daylight:** Russian missiles and drones strike
  central Kyiv and other Ukrainian cities, killing at least 17; the German
  embassy is damaged. Zelenskiy says Ukraine halted the Russian advance on
  Zaporizhzhia.
- **Mines in the Strait:** Iran says more tankers struck mines near the
  Strait of Hormuz; Brent crude climbs to about $93 a barrel.
- **Huang on the Hill:** Nvidia chief Jensen Huang faces 12 hours of
  questions from US lawmakers over chip sales to China.
- **Boat disaster:** more than 100 migrants feared dead after a boat
  capsizes off the coast of Mauritania.
- **Kim in Beijing:** North Korea's Kim Jong-un meets Xi Jinping in China
  and vows closer ties with Beijing.
- **Also today:** rain floods tents and hospitals in Gaza; Ebola vaccine
  trial in Congo; the yen at 160 to the dollar; Pope Leo on West Bank
  church attacks.

## How to run

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Writes `out/entry.png` — a 1024x1024 PNG under 1 MiB. Running it twice
produces byte-identical output.

## License

MIT — see [LICENSE](LICENSE).
