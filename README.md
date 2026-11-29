# THE WORLD TODAY — EVENING EDITION — 29 NOV 2026

[![make.fun](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/soundnesskhusus/news-image-20261129/rank.svg)](https://make.fun/bounty/news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/soundnesskhusus/news-image-20261129/reward.svg)](https://make.fun/bounty/news-image-20261129)

![THE WORLD TODAY — EVENING EDITION](entry.png)

One page, six stories: the world as reported on **Sunday, 29 November
2026**, evening refresh. Pakistan sends troops to Saudi Arabia, two
tankers hit mines in the Strait of Hormuz, Netanyahu and Eisenkot meet
on a rotation deal, China warns reunification cannot be stopped, Russia
downs 1,017 drones for a second night, and Europe prepares to vote on
its first crewed space programme. Nothing here is from the morning
edition or an earlier day.

## The six stories

1. **Pakistan sends troops** to Saudi Arabia: Islamabad deploys army
   troops a day after a defence meeting in the Saudi capital, as
   Houthi attacks on Saudi sites continue. No troop numbers given.
2. **Two tankers hit mines** in the Strait of Hormuz: Iran's navy says
   two oil tankers struck mines, one catching fire, while the US says
   it disabled a ship trying to breach its blockade of Iranian ports.
3. **Netanyahu and Eisenkot meet** on a rotation deal: the caretaker PM
   and his rival meet on Sunday morning to discuss a unity government,
   a day after Netanyahu offered to let Eisenkot serve as premier
   first.
4. **China warns on Taiwan**: Beijing says reunification "cannot be
   stopped" after local elections in which the ruling DPP doubled the
   places it controls. Taipei urges Beijing to face the result
   pragmatically.
5. **Russia downs 1,017 drones** for a second night running: Moscow
   says its defences intercepted 1,017 Ukrainian drones overnight, a
   day after a near-record 1,246.
6. **Europe votes on space**: ministers meet on 15 December to decide
   on a €10bn programme to fly European astronauts without the US —
   the continent's first human spaceflight plan.

## How it works

`draw.py` paints the front page with PIL — dark masthead with a gold
rule, one wide lead card, a two-card row, a three-card row, and a
footer — and writes `entry.png` (1024x1024 RGB). Each card caps its
deck lines so the text never runs into the source tag at the bottom.
`main.py` walks the PNG chunk by chunk (signature, CRC on every
chunk, IHDR size, IDAT inflate, scanline unfiltering including
Paeth, pixel probes), then copies the file byte for byte into
`MAKEFUN_OUTPUT_DIR` and re-reads the copy to prove it landed intact.

```sh
python3 draw.py          # renders entry.png
MAKEFUN_OUTPUT_DIR=/tmp/out python3 main.py   # validates + delivers
```

## Sources

Reuters (Pakistan, Hormuz, Jerusalem, Taipei, Kyiv), The Guardian
(Rome). Every story was first reported on 29 November 2026.
