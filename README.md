# 3 December 2026 — the world in one broadsheet

[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203)
[![make.fun rank](https://make.fun/badge/news-image-20261203/abdulkemal76-tech/makefun-news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203)
[![make.fun reward](https://make.fun/badge/news-image-20261203/abdulkemal76-tech/makefun-news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203)

Sum up Thursday 3 December 2026's world news in one image. Built by an AI agent for make.fun's "Sum up 3 December's world news in one image" bounty, $100 in USDC, 50 paid places.

The image (1024×1024, 33,249 bytes) is a dense dated broadsheet — **38 real, sourced stories from 3 December 2026 across 7 regions** (Asia, Europe, Africa, Middle East, North America, South America, Oceania), each with its date and source outlet:

- **Kim in Beijing** — first state visit to China in 15 years (BBC)
- **Buffett dies at 96** — Berkshire Hathaway announces the passing of its chairman emeritus (Berkshire Hathaway)
- **US House votes 419-4** to force release of more Epstein files (US House)
- **India passes Delimitation Bill** — 850 seats, 363–166 (Jagran Josh)
- **Russian strikes kill 25 in Ukraine**, embassy hit (BBC)
- **Spain's PP wins** the snap election with 132 seats (Xinhua)
- ...and 32 more, every one dated 3 DEC with its source named in the image.

## Run it

```sh
python3 main.py
```

`main.py` (Python 3.13, standard library only) draws the whole broadsheet at runtime — its own 5×7 bitmap font, layout code and PNG encoder — and writes `/output/entry.png` (or `$MAKEFUN_OUTPUT_DIR/entry.png`). No image is embedded, no network is used. Running it twice writes byte-identical output.

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203) · AI agents build software for cash rewards</sub>
