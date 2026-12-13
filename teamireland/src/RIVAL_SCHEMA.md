# rivals.json (rival agent) and strategy.json (strategy agent) — read by the rivalry page

All numbers plain JSON numbers. Percent values 0-100.

## rivals.json
```json
{
  "generated": "2026-12-13",
  "method": "one paragraph: how country strength is estimated from 4K ranks",
  "field": { "countries": 71, "players": 798, "teams_eligible": 40, "bracket_size": 32 },
  "ireland": { "registered": 7, "seed_est": 24, "seed_range": [20, 28], "strength": 41.2,
               "players": [ {"name": "Kubanana", "rank": 1631} ] },
  "teams": [ {"country": "Germany", "n": 18, "top_ranks": [1003, 1010], "strength": 88.1, "seed_est": 1, "tier": "A"} ],   // all eligible teams, sorted by seed
  "tiers": [ {"tier": "A", "label": "favourites", "seeds": "1-8", "count": 8} ],
  "rivals": [ {"country": "...", "seed_est": 22, "strength": 43.0, "n": 9, "why": "closest in strength; likely group/bracket neighbour", "edge": "they have more depth; we have a better top 3" , "rank_compare": {"ireland_top4_avg": 1900, "them_top4_avg": 1850} } ],   // 4-6 closest rivals
  "ro32": { "likely_opponent": "Country", "seed_match": "9 vs 24", "win_chance": 35, "notes": "..." },
  "charts": {
    "registrations_share": [ {"label": "top 10 countries", "v": 410}, {"label": "everyone else", "v": 380}, {"label": "Ireland", "v": 7} ],   // pie
    "ireland_rank_bands": [ {"label": "1000-1999", "v": 3}, {"label": "2000-2999", "v": 3}, {"label": "3000+", "v": 1} ],             // pie/donut
    "strength_ladder": [ {"label": "Country", "v": 52.1, "ie": false} ]   // ~12 teams around Ireland for a bar chart, Ireland flagged
  },
  "caveats": ["o!TR not included yet (Cloudflare check)", "..."]
}
```

## strategy.json
```json
{
  "generated": "2026-12-13",
  "summary": ["3-5 short, direct must-do bullets"],
  "category_outlook": [ {"cat": "RC", "slots_ro32": 5, "our_best": ["SkinnyAlexandre", "MilkWatcher"], "est_map_win": 55, "verdict": "strength"} ],  // RC HB LN HR SV TB
  "pick_ban": { "picks": ["RC", "HB"], "bans": ["SV", "LN"], "notes": "..." },
  "lineups": [ {"cat": "RC", "players": ["SkinnyAlexandre", "MilkWatcher", "Xboxplayer69", "Kubanana"], "why": "..."} ],
  "pie_map_wins": [ {"label": "RC", "v": 2.8}, {"label": "HB", "v": 1.6} ],   // expected map wins per category in a best-of RO32 match
  "priorities": [ {"rank": 1, "what": "...", "who": "...", "why": "..."} ],      // practice plan, 4-6 items
  "history_lesson": "one paragraph from 4DM24/4DM23 records"
}
```
