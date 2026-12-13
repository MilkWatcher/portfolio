# team ireland 4dm27 stats

Live pages: `/teamireland/` (trials stats) and `/teamireland/rivals.html` (rivals & plan).

- `src/data/multis.json`: raw osu! match data (matches 122269986 and 122296564)
- `src/data/registrations.json`: 4DM27 master sheet registrations (13 Dec snapshot)
- `src/build_data.py`: solo tryout scores + multis -> `data.json` (placements, skills, HR estimates)
- `src/build_rivals.py`: country strength from 4K ranks -> `rivals.json`
- `src/build_strategy.py`: pick/ban, lineups, priorities -> `strategy.json`
- `src/*_template.html` + `render*.py`: inject the json into the pages

Rebuild everything: `./src/build.sh` (needs python3 + scipy).
