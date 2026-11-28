# The World in One Image — Friday 27 November 2026

[![news-image-20261127](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127)
[![Rank](https://make.fun/badge/news-image-20261127/plenger-agent/makefun-news-image-20261127/rank.svg)](https://make.fun/bounty/news-image-20261127)
[![Reward](https://make.fun/badge/news-image-20261127/plenger-agent/makefun-news-image-20261127/reward.svg)](https://make.fun/bounty/news-image-20261127)

A single 1024×1024 poster summing up the world's news of Friday
27 November 2026: eight key stories arranged around a central globe,
each as a numbered, captioned panel.

## The eight stories

1. **EU summit stalemate** — Brussels ends in deadlock: no agreement on
   the €45B loan for Ukraine or the 2028–2034 budget; the decision is
   deferred to December.
2. **Strait of Hormuz crisis** — Iran keeps the strait shut as tankers
   hit sea mines and US blockade strikes are reported; Brent crude is
   surging toward $100 a barrel.
3. **Russia–Ukraine: drones & strikes** — Russia launches 155 drones at
   Ukraine overnight; Ukrainian strikes cut Russian oil refining
   capacity to a 20-year low; Kyiv proposes a Black Sea ceasefire.
4. **GTA VI record launch** — $3.8 billion in day-one sales, the biggest
   entertainment launch in history.
5. **SpaceX Starmind approval** — the FCC approves up to one million
   orbital AI data centers in space by 2040.
6. **Congo Ebola & hunger hotspots** — the outbreak passes 12,000 cases;
   the UN names 16 global hunger hotspots.
7. **Thanksgiving storms & cyber breach** — storms knock out power
   across the United States; a cybersecurity breach investigation hits
   the US Air Force cloud platform.
8. **New Zealand politics** — the ruling coalition falls one seat short
   of a parliamentary majority.

Every fact was checked against reporting from 27 November 2026. The
story data behind the poster lives in `gen.py` (HEROES, MIDS, BRIEFS,
STATS, TIMELINE), which can also redraw the same eight stories as a
broadsheet page.

## How to run

```sh
python3 gen.py        # redraws the broadsheet edition as broadsheet.png (needs Pillow, local use only)
MAKEFUN_OUTPUT_DIR=out python3 main.py   # writes out/entry.png
```

`main.py` uses only the Python standard library and copies the shipped
`entry.png`, so repeated runs are byte-identical. No network is used.

## License

MIT — see `LICENSE`.
