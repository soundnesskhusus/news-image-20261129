# THE WORLD TODAY — 29 NOV 2026 — SUNDAY EDITION

[![make.fun](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/soundnesskhusus/news-image-20261129/rank.svg)](https://make.fun/bounty/news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/soundnesskhusus/news-image-20261129/reward.svg)](https://make.fun/bounty/news-image-20261129)

![THE WORLD TODAY — 29 NOV 2026 — SUNDAY EDITION](entry.png)

One page, six stories: the world as reported on **Sunday, 29 November
2026**. Spain votes in a snap election with the far right in sight of
power, Switzerland votes on easing arms exports, a Bondi Beach hero
receives Australia's highest bravery honour, the Beach Boys' Mike Love
dies at 85, Saudi defences intercept Houthi missiles, and Hong Kong
orders citywide checks after a scaffold fire. Nothing here is from an
earlier day's edition.

## The six stories

1. **Spain votes** in a snap general election: Sánchez fights for
   another term as polls put the conservative PP ahead, short of the
   176 seats for a majority, with far-right Vox possibly entering
   government.
2. **Switzerland votes** on easing arms-export rules: the referendum
   would let Bern sell weapons to 36 partner states, even ones at war.
   Polls are almost tied, 49% to 48%.
3. **Bondi hero honoured**: Ahmed Al-Ahmed, who wrestled a gun from a
   Bondi Beach attacker in December 2025, receives the Cross of Valour
   — only the sixth ever awarded.
4. **Mike Love dies at 85**: the Beach Boys co-founder who sang lead
   on "Surfin' USA" and "California Girls" died on Saturday night,
   surrounded by family.
5. **Missiles over Saudi Arabia**: the Saudi-led coalition intercepts
   three Houthi ballistic missiles aimed at Riyadh and the Eastern
   Province, while the Houthis claim five strikes on Saudi sites.
6. **Hong Kong checks**: citywide inspections at scaffold sites are
   ordered after a Tuen Mun blaze, blamed on cigarette butts, forced
   200 people to flee.

## How it works

`draw.py` paints the front page with PIL — masthead, lead card, two-
card row, three-card row, footer — and writes `entry.png` (1024x1024
RGB). `main.py` validates that image chunk by chunk (signature, CRCs,
IHDR size, IDAT inflate, scanline unfiltering, pixel probes), then
copies it byte for byte into `MAKEFUN_OUTPUT_DIR` and re-reads the
copy to prove it landed intact.

```sh
python3 draw.py          # renders entry.png
MAKEFUN_OUTPUT_DIR=/tmp/out python3 main.py   # validates + delivers
```

## Sources

Reuters (Spain, Switzerland, Bondi), Associated Press (Mike Love),
Al Jazeera (Houthis, Hong Kong). Every story was first reported on
29 November 2026.
