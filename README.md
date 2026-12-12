# OPTCG leaders in regional and CS tops

Which One Piece TCG leaders reach the top cut of regionals, Japanese Championship events, finals
and Worlds, from 2022 to 2026, by color, format and region.

Live: https://vtgare.github.io/optcg-leader-stats/

## Data

- `export/events.csv`: one row per event, with region, tier, format, players and cut size.
- `export/entries.csv`: one row per known top-cut deck, with its leader and place.
- `share/`: the "Top cuts by color" chart for each Events filter, as images.

Western results come from Egman Events, Limitless TCG, gumgum.gg and Tier One. Japanese results
before mid-2024 come from archived write-ups on second-storage, game-baka and LaughTale. Card
images are from Limitless TCG. The page's "Where the data comes from" section lists the gaps.

Japanese formats use Japan's own release dates, since Japan released sets ahead of the West until
OP17. A Japanese CS held on a release day counts under the previous set.

## Building

The scripts expect the scraped source pages in `src/`, which aren't in this repo.

```sh
python3 scripts/build.py src out_events.json
python3 scripts/export.py out_events.json src/leaders.json export
python3 scripts/sprite.py      # leader art sheet, reads card images from ART_CACHE (default art/)
python3 scripts/colorcard.py   # the share images' HTML, rendered with headless Chrome
python3 scripts/site.py        # the site in docs/
```

`site.py` wraps `page/dashboard.html` with `site-src/dash.js`, a small runtime for its filters,
calcs and charts. Filters are kept in the URL, so views can be linked.

Not affiliated with Bandai or any of the sources. ONE PIECE card images © Eiichiro Oda/Shueisha,
Toei Animation, Bandai.
