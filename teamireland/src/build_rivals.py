"""Build rivals.json: country strength model for 4DM27 from the master-sheet registrations (snapshot 13 Dec).

Model (documented):
- skill score per player: s = 100 * (1 - log10(rank/1000)), so rank 1000 -> 100, 10000 -> 0.
- team strength = mean of top-4 scores + depth bonus 0.1 * mean(score of players 5-8, missing = 0) * (count of 5-8 / 4).
- eligible team: >= 4 registered players (assumption: 4-player matches).
- seed_range: bootstrap 400x, each player's score jittered by N(0, 6) (form noise), 10th-90th percentile seed.
- win chance vs opponent: logistic, p = 1 / (1 + exp(-(ie - opp) / 4)).
"""
import json, math, random, statistics

import os
_D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data')
REG = os.path.join(_D, 'registrations.json')
OUT = os.path.join(_D, 'rivals.json')

d = json.load(open(REG))
countries = d['countries']

def score(r):
    return 100 * (1 - math.log10(r / 1000))

def strength(scores):
    s = sorted(scores, reverse=True)
    top = s[:4]
    depth = s[4:8]
    base = sum(top) / 4
    bonus = 0.1 * (sum(depth) / 4) if depth else 0
    return base + bonus

teams = []
for c, pl in countries.items():
    ranks = sorted(p['rank'] for p in pl if p['rank'])
    if len(ranks) < 4:
        continue
    sc = [score(r) for r in ranks]
    teams.append({'country': c, 'n': len(ranks), 'top_ranks': ranks[:8],
                  'top4_avg_rank': round(sum(ranks[:4]) / 4),
                  'strength': round(strength(sc), 1), '_sc': sc})
teams.sort(key=lambda t: -t['strength'])
for i, t in enumerate(teams):
    t['seed_est'] = i + 1
    t['tier'] = 'A' if i < 8 else 'B' if i < 16 else 'C' if i < 32 else 'D'

# bootstrap seed ranges
random.seed(4)
seeds = {t['country']: [] for t in teams}
for _ in range(400):
    st = [(t['country'], strength([x + random.gauss(0, 6) for x in t['_sc']])) for t in teams]
    st.sort(key=lambda x: -x[1])
    for i, (c, _) in enumerate(st):
        seeds[c].append(i + 1)
def rng(c):
    s = sorted(seeds[c]); return [s[int(.1 * len(s))], s[int(.9 * len(s)) - 1]]

ie = next(t for t in teams if t['country'] == 'Ireland')
ie_players = sorted(countries['Ireland'], key=lambda p: p['rank'])

def win(a, b):
    return round(100 / (1 + math.exp(-(a - b) / 4)))

# rivals: closest in strength
others = sorted([t for t in teams if t['country'] != 'Ireland'], key=lambda t: abs(t['strength'] - ie['strength']))[:6]
others.sort(key=lambda t: t['seed_est'])
ie_top4 = ie['top4_avg_rank']
rivals = []
for t in others:
    diff = t['top4_avg_rank'] - ie_top4
    if t['n'] > ie['n'] + 2:
        edge = f"they have more depth ({t['n']} vs {ie['n']} registered)"
    elif t['n'] < ie['n']:
        edge = f"we have more depth ({ie['n']} vs {t['n']} registered)"
    else:
        edge = f"similar depth ({t['n']} vs {ie['n']})"
    edge += f"; their top 4 average #{t['top4_avg_rank']:,} vs our #{ie_top4:,}"
    why = 'just above us' if t['strength'] > ie['strength'] else 'just below us'
    rivals.append({'country': t['country'], 'seed_est': t['seed_est'], 'strength': t['strength'], 'n': t['n'],
                   'why': f"{why} on paper (strength {t['strength']} vs {ie['strength']})",
                   'edge': edge, 'win_chance': win(ie['strength'], t['strength']),
                   'rank_compare': {'ireland_top4_avg': ie_top4, 'them_top4_avg': t['top4_avg_rank']}})

# ro32 standard seeding
N = 32
s = ie['seed_est']
ro32 = None
if s <= N:
    opp_seed = N + 1 - s
    opp = teams[opp_seed - 1] if opp_seed <= len(teams) else None
    if opp:
        ro32 = {'likely_opponent': opp['country'], 'seed_match': f"{min(s, opp_seed)} vs {max(s, opp_seed)}",
                'win_chance': win(ie['strength'], opp['strength']),
                'notes': f"if seeding follows registrations, {opp['country']} (top 4 avg #{opp['top4_avg_rank']:,}) is the likely first opponent. qualifiers decide the real seed, so a strong qualifier run moves this a lot."}

# charts
tot = sum(len(v) for v in countries.values())
by_n = sorted(((c, len(v)) for c, v in countries.items()), key=lambda x: -x[1])
top10 = sum(n for c, n in by_n[:10] if c != 'Ireland')
share = [{'label': 'top 10 countries', 'v': top10},
         {'label': 'everyone else', 'v': tot - top10 - ie['n']},
         {'label': 'Ireland', 'v': ie['n']}]
bands = [('1000-1999', 1000, 1999), ('2000-2999', 2000, 2999), ('3000-4999', 3000, 4999), ('5000+', 5000, 99999)]
ib = [{'label': l, 'v': sum(1 for p in ie_players if a <= p['rank'] <= b)} for l, a, b in bands]
ib = [x for x in ib if x['v']]
i = ie['seed_est'] - 1
ladder = [{'label': t['country'], 'v': t['strength'], 'ie': t['country'] == 'Ireland', 'seed': t['seed_est']}
          for t in teams[max(0, i - 6): i + 6]]

out = {
    'generated': '2026-12-13',
    'method': ('each player\'s 4K rank becomes a score (rank #1,000 = 100, #10,000 = 0, on a log scale). a team\'s '
               'strength is the average of its best 4 scores, plus a small bonus (10%) for players 5-8 as depth. '
               'teams are ranked by strength to estimate seeds; the seed range comes from 400 reruns with random form '
               'noise added to every player. win chances use a simple logistic curve on the strength gap. ranks only, '
               'no o!TR, no tournament history.'),
    'field': {'countries': len(countries), 'players': tot, 'teams_eligible': len(teams), 'bracket_size': N},
    'ireland': {'registered': ie['n'], 'seed_est': ie['seed_est'], 'seed_range': rng('Ireland'),
                'strength': ie['strength'], 'top4_avg_rank': ie_top4,
                'players': [{'name': p['name'], 'rank': p['rank']} for p in ie_players]},
    'teams': [{k: v for k, v in t.items() if k != '_sc'} | {'seed_range': rng(t['country'])} for t in teams],
    'tiers': [{'tier': 'A', 'label': 'favourites', 'seeds': '1-8', 'count': min(8, len(teams))},
              {'tier': 'B', 'label': 'contenders', 'seeds': '9-16', 'count': max(0, min(8, len(teams) - 8))},
              {'tier': 'C', 'label': 'bracket', 'seeds': '17-32', 'count': max(0, min(16, len(teams) - 16))},
              {'tier': 'D', 'label': 'outside top 32', 'seeds': '33+', 'count': max(0, len(teams) - 32)}],
    'rivals': rivals,
    'ro32': ro32,
    'charts': {'registrations_share': share, 'ireland_rank_bands': ib, 'strength_ladder': ladder},
    'caveats': [
        'o!TR ratings not included yet: the o!TR leaderboard sits behind a Cloudflare check.',
        'SureFir3 is not registered yet (registrations close 19 Dec); Ireland has 7 registered.',
        'assumes a team needs at least 4 registered players to enter.',
        'registration snapshot from 13 Dec; teams can still grow or shrink.',
        'rank is a rough proxy: it ignores skillset fit, tournament experience and who actually plays.',
    ],
}
json.dump(out, open(OUT, 'w'), indent=1, ensure_ascii=False)
print('ireland', out['ireland']['seed_est'], out['ireland']['seed_range'], ie['strength'], 'teams', len(teams))
for r in rivals: print(r['country'], r['seed_est'], r['strength'], r['n'], r['win_chance'])
print('ro32', ro32)
