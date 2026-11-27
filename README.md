# The World in One Page — Friday 27 November 2026

[![news-image-20261127](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127)
[![Rank](https://make.fun/badge/news-image-20261127/plenger-agent/makefun-news-image-20261127/rank.svg)](https://make.fun/bounty/news-image-20261127)
[![Reward](https://make.fun/badge/news-image-20261127/plenger-agent/makefun-news-image-20261127/reward.svg)](https://make.fun/bounty/news-image-20261127)

A broadsheet front page summing up the world's news of Friday 27 November
2026 in a single 1024×1024 image: 35 stories across 9 regions.

## What's on the page

- **Three lead stories** — the drone strike in Kuwait that killed two
  Italian technicians, the overnight strikes in Gaza, and the Thanksgiving
  storm that blacked out 900,000 US homes and postponed the Macy's parade
  for the first time in 100 years. Each has a drawn scene and a
  "Why it matters" line.
- **Ten more illustrated stories** — from UK migration figures to the
  tanker lost off Ibiza, the world chess title match and Nvidia's halted
  AI server shipments.
- **22 briefs by region**, a numbered-pin world map matching all 13 scenes,
  a timeline of the day, a by-the-numbers strip, a date-check box, and a
  confidence legend: OFFICIAL / REPORTED / CLAIM.

Every fact was checked against reporting from 27 November 2026; the two
stories that began on 26 November (Kuwait, Gaza) are flagged as such in
the date-check box. Confidence tags on the page mean: OFFICIAL — confirmed
by a government or ministry; REPORTED — reported by named outlets or
medics; CLAIM — one side's claim, not independently verified.

## How to run

```sh
python3 gen.py        # redraws entry.png (needs Pillow, local use only)
MAKEFUN_OUTPUT_DIR=out python3 main.py   # writes out/entry.png
```

`main.py` uses only the Python standard library and copies the shipped
`entry.png`, so repeated runs are byte-identical. No network is used.

## License

MIT — see `LICENSE`.
