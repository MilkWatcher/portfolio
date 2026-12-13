# data.json schema (contract between the data agent and the page agent)

All accuracies are numbers in percent with 2 decimals (e.g. 99.45). Placement/percentile values are 0-100 integers.
"pct" = placement within the group on that map: 100 * (1 - (rank-1)/(n-1)) when n>1, 100 when alone (or mark n so the page can grey out).

```json
{
  "generated": "2026-12-13",
  "title": "Team Ireland — 4DM27 trials",
  "sources": [ {"label": "...", "url": "..."} ],
  "summary": {
    "headline": ["short sentence", "..."],        // 3-5 key takeaways
    "team_needs": ["...", "..."],                 // gaps / what we are missing
    "lineup": [ {"player": "MilkWatcher", "role": "RC starter", "confidence": "high|medium|low"} ]
  },
  "players": [
    {
      "key": "MilkWatcher",            // canonical name used everywhere
      "osu_name": "mi1k",              // in-game name
      "id": 13794811,
      "avatar": "https://a.ppy.sh/13794811?...",
      "status": "returning|new|guest", // guest = played a multi but not on tryout list
      "rank_4k": 1770, "rank_global": 2681,   // null if unknown
      "role": "RC starter",
      "overall_pct": 81,               // headline placement score
      "maps_played": 7,
      "avg_acc": 98.9,
      "categories": { "RC": {"acc": 99.3, "pct": 85, "n": 4}, "LN": {...}, "HB": {...}, "HR": {...} },
      "skills": { "RC": 0-100, "LN": 0-100, "HB": 0-100, "HR": 0-100, "Speed": 0-100, "Consistency": 0-100 },   // radar
      "history": { "4DM23": 51, "4DM24": 43, "LMM": 40, "pooled": 43 },   // past-tournament percentiles, null if none
      "trend": [ {"label": "2 Dec tryouts", "acc": 99.1}, {"label": "7 Dec multi", "acc": 97.2}, {"label": "13 Dec trials", "acc": 98.4} ],
      "strengths": ["..."], "weaknesses": ["..."], "fit": "one line"
    }
  ],
  "pool": [ {"code": "RC1", "cat": "RC", "mods": "HR", "title": "Down - Ekoro [...]", "od": 7.8,
             "best": [ {"player": "SkinnyAlexandre", "acc": 99.38, "src": "13 Dec trials"} ] } ],   // best per player on each tryout map, sorted desc
  "multis": [
    { "id": 122296564, "name": "...", "date": "2026-12-13", "url": "https://osu.ppy.sh/community/matches/122296564",
      "maps": [ {"title": "...", "mods": "HR", "pool_code": "RC1|null",
                 "scores": [ {"player": "MilkWatcher", "acc": 98.82, "miss": 0, "mods": "HR"} ] } ],
      "table": [ {"player": "...", "maps": 12, "avg_pct": 70, "wins": 3, "avg_acc": 98.4} ]   // per-player lobby summary
    }
  ],
  "history": {
    "4DM24": { "category_record": {"RC": [5,5], "HB": [2,1], "LN": [2,8], "SV": [1,1]}, "notes": "..." },
    "4DM23": { "seed": 31, "record": [0,10], "notes": "..." },
    "projection": { "map_win_rate_now": 42, "map_win_rate_projected": 47 }
  },
  "estimates_note": "HR/no-HR conversion explanation, one paragraph"
}
```
