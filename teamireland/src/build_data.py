"""Builds data.json for the Team Ireland 4DM27 stats page (schema: SCHEMA.md).

Inputs: ../multis.json (raw osu! match JSON for 122269986 + 122296564) and the solo
tryout rows copied from the tracker sheet (TRYOUT below).

Formulas
- pct (placement) on one map = 100 * (1 - (rank-1)/(n-1)); a lone player gets 100 but n=1 is kept.
- pool.best = best accuracy per player per tryout map from solo screenshots + multi plays.
  Multi plays count only with the slot's mod (HR slot = HR, no-mod slot = no HR; Mirror ok).
  Wrong-mod plays are converted (hit spread fitted from MAX/300/200, re-judged with the
  other timing windows, HR = windows / 1.4) and flagged est=True.
- categories: RC/LN/HB from pool maps by code; HR = the HR slots (RC1, RC2, LN3).
  acc = mean of best accs, pct = mean placement, n = maps.
- overall_pct = mean of all placements: pool maps + non-pool 4K maps in the two multis
  (pool maps played in multis are already in pool.best, so not counted twice).
- avg_acc = mean of pool best accuracies (same maps for everyone, so comparable).
- skills (0-100 radar): RC/LN/HB/HR = category pct; Speed = mean placement on speed maps
  (pool RC4 280bpm + multi maps with rate >= 1.2x or >= 280bpm in the name);
  Consistency = clamp(100 - 15*miss% - 4*std(acc)) over the player's multi plays
  (solo rows if no multi plays). null when no data.
- trend = median accuracy per session (median so one failed play doesn't dominate).
"""
import json, math, re, statistics as st
from math import erf, sqrt
from scipy.optimize import minimize_scalar

import os
W = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data') + '/'
M = json.load(open(W + 'multis.json'))
NAME = {'mi1k': 'MilkWatcher', 'spocs': 'Spocs'}
nm = lambda n: NAME.get(n, n)

# ---------- conversion (same method as conv.py) ----------
def P(w, s): return erf(w / (s * sqrt(2)))
def win(od, hr):
    w = [16, 64 - 3 * od, 97 - 3 * od]
    return [x / 1.4 for x in w] if hr else w
def probs(w, s):
    a, b, c = P(w[0], s), P(w[1], s), P(w[2], s)
    return [a / c, (b - a) / c, (c - b) / c]
def fit(core, w):
    f = lambda s: -sum(n * math.log(max(q, 1e-12)) for n, q in zip(core, probs(w, s)))
    return minimize_scalar(f, bounds=(1, 80), method='bounded').x
def acc_of(c, o):
    N = sum(c) + sum(o)
    return (305 * c[0] + 300 * c[1] + 200 * c[2] + 100 * o[0] + 50 * o[1]) / (305 * N)
def convert(stt, od, played_hr):
    core = [stt.get('perfect', 0), stt.get('great', 0), stt.get('good', 0)]
    o = [stt.get('ok', 0), stt.get('meh', 0), stt.get('miss', 0)]
    s = fit(core, win(od, played_hr)); n = sum(core)
    return round(acc_of([n * q for q in probs(win(od, not played_hr), s)], o) * 100, 2)

# ---------- tryout pool ----------
POOL = [  # code, cat, mods, bid, od, title
    ('RC1', 'RC', 'HR', 4984986, 7.8, 'Down - Ekoro [YuEast\'s RO32 RC]'),
    ('RC2', 'RC', 'HR', 3393758, 8, 'Pinkshift - i\'m gonna tell my therapist on you [my psychosis. x1.1]'),
    ('RC3', 'RC', 'NM', 3429136, 8, 'TAMAONSEN - Tairin no Soul [The Spirit of Numen x1.05]'),
    ('RC4', 'RC', 'NM', 2842360, 8, 'Kommisar - HYPER WEABOO VODKA SHOTZ [Laser Stream (280bpm)]'),
    ('LN1', 'LN', 'NM', 5143741, 7.5, '2hollis - afraid [Stage 2: i love it]'),
    ('LN2', 'LN', 'NM', 5319340, 8, 'konoco - Love ka? [alter ego]'),
    ('LN3', 'LN', 'HR', 5278505, 7.4, 'Yorushika - Hachigatsu, Bou, Tsukiakari [The 27 Club]'),
    ('LN4', 'LN', 'NM', 4858628, 8, 'yuikonnu - Gigantic O.T.N [Yueastic D.E.N]'),
    ('HB1', 'HB', 'NM', 5278526, 8, 'Sasuke Haraguchi feat. Kasane Teto - Igaku [Dissociation]'),
    ('HB2', 'HB', 'NM', 5278502, 8, 'seatrus - V!rtuaresort [Wave Ocean]'),
    ('HB3', 'HB', 'NM', 5222314, 8, 'NormalM - Luas na Gaoithe: IU [Sreabhadh]'),
]
BYBID = {p[3]: p for p in POOL}
CAT = {p[0]: p[1] for p in POOL}
HRSLOT = {p[0] for p in POOL if p[2] == 'HR'}

SOLO = 'solo tryouts (2-11 Dec)'
# (player, code, acc, estimate?)  -- from the tracker's Scores tab, solo screenshot rows
TRYOUT = [
    ('SkinnyAlexandre', 'RC1', 98.93, 0), ('SkinnyAlexandre', 'RC2', 99.45, 0), ('SkinnyAlexandre', 'RC3', 99.69, 0),
    ('SkinnyAlexandre', 'RC4', 99.67, 0), ('SkinnyAlexandre', 'LN1', 96.24, 0), ('SkinnyAlexandre', 'LN3', 97.57, 1),
    ('SkinnyAlexandre', 'HB3', 98.05, 0),
    ('Xboxplayer69', 'RC3', 99.57, 0), ('Xboxplayer69', 'RC3', 99.75, 0), ('Xboxplayer69', 'LN2', 98.66, 0),
    ('Xboxplayer69', 'LN4', 98.37, 0), ('Xboxplayer69', 'HB1', 98.95, 0), ('Xboxplayer69', 'HB1', 99.05, 0),
    ('Xboxplayer69', 'HB2', 99.11, 0), ('Xboxplayer69', 'HB3', 97.59, 0),
    ('SureFir3', 'RC4', 99.34, 0),
    ('Spocs', 'RC1', 98.42, 0), ('Spocs', 'RC1', 98.83, 0), ('Spocs', 'RC1', 98.73, 1),
    ('Spocs', 'RC2', 97.69, 0), ('Spocs', 'RC2', 97.66, 0), ('Spocs', 'RC2', 97.98, 1),
    ('Spocs', 'RC3', 99.43, 0), ('Spocs', 'RC4', 99.01, 0), ('Spocs', 'RC4', 99.25, 0), ('Spocs', 'RC4', 99.38, 0),
    ('Spocs', 'LN1', 94.84, 0), ('Spocs', 'LN2', 96.18, 0), ('Spocs', 'LN3', 91.51, 1), ('Spocs', 'LN4', 90.51, 0),
    ('Spocs', 'HB1', 93.62, 0), ('Spocs', 'HB2', 96.36, 0),
    ('MilkWatcher', 'RC1', 98.52, 0), ('MilkWatcher', 'RC1', 99.02, 1), ('MilkWatcher', 'RC2', 98.82, 0),
    ('MilkWatcher', 'RC2', 98.90, 0), ('MilkWatcher', 'RC4', 99.69, 1), ('MilkWatcher', 'LN1', 98.28, 0),
    ('MilkWatcher', 'LN3', 97.44, 0), ('MilkWatcher', 'LN3', 97.74, 0), ('MilkWatcher', 'LN3', 98.02, 1),
    ('MilkWatcher', 'LN4', 98.95, 0),
    ('iParacosm', 'RC2', 96.67, 0), ('iParacosm', 'RC2', 98.10, 0), ('iParacosm', 'RC3', 99.05, 0),
    ('iParacosm', 'RC3', 99.53, 0), ('iParacosm', 'RC4', 99.05, 0), ('iParacosm', 'RC4', 99.26, 0),
    ('iParacosm', 'LN1', 99.19, 0), ('iParacosm', 'LN1', 99.19, 1), ('iParacosm', 'LN1', 99.11, 1),
    ('iParacosm', 'LN2', 99.31, 0), ('iParacosm', 'LN2', 99.43, 0), ('iParacosm', 'LN3', 97.86, 0),
    ('iParacosm', 'LN3', 98.38, 1), ('iParacosm', 'LN4', 99.39, 0), ('iParacosm', 'LN4', 99.37, 0),
    ('iParacosm', 'HB1', 99.05, 0), ('iParacosm', 'HB1', 99.21, 0), ('iParacosm', 'HB2', 98.91, 0),
    ('iParacosm', 'HB2', 99.27, 0), ('iParacosm', 'HB3', 97.33, 0),
]

PLAYERS = {  # key: status, 4K rank, global rank, trying for
    'MilkWatcher': ('returning', 1770, 2681, 'RC starter'),
    'iParacosm': ('returning', 2305, 3296, 'LN anchor'),
    'SkinnyAlexandre': ('new', 2011, 2943, 'second LN player'),
    'Xboxplayer69': ('new', 2487, 3511, 'RC depth'),
    'SureFir3': ('new', 2042, 2985, 'RC starter, possible SV'),
    'Kubanana': ('new', 1631, 2527, 'unknown'),
    'Spocs': ('new', None, None, 'RC depth'),
    '-Nightkore': ('returning', None, None, 'SV trial'),
    'C0mp1ex_': ('guest', None, None, 'not on the tryout list'),
    'keynumb': ('guest', None, None, 'not on the tryout list'),
    'volcanic': ('guest', None, None, 'not on the tryout list'),
}
HISTORY = {  # pooled past-tournament percentiles (4DM23, 4DM24, LMM) from the coaching doc
    'iParacosm': {'4DM23': None, '4DM24': None, 'LMM': None, 'pooled': 51, 'by_cat': {'RC': 38, 'HB': 49, 'LN': 70, 'SV': 16}},
    'MilkWatcher': {'4DM23': None, '4DM24': None, 'LMM': None, 'pooled': 43, 'by_cat': {'RC': 53, 'LN': 29}},
    '-Nightkore': {'4DM23': None, '4DM24': None, 'LMM': None, 'pooled': 25, 'by_cat': {'SV': 33}},
}

def pct(rank, n): return 100 if n <= 1 else round(100 * (1 - (rank - 1) / (n - 1)))
def ranked(pairs):  # pairs [(player, acc)] -> {player: pct}
    s = sorted(pairs, key=lambda x: -x[1]); n = len(s)
    return {p: pct(i + 1, n) for i, (p, a) in enumerate(s)}

users, avatar, ids, osu_name = {}, {}, {}, {}
for k in ('m1', 'm2'):
    for uid, u in M[k]['users'].items():
        key = nm(u['n']); users[int(uid)] = key; avatar[key] = u['a']; ids[key] = int(uid); osu_name[key] = u['n']

SESS = {'m1': ('7 Dec multi', '2026-12-07'), 'm2': ('13 Dec trials', '2026-12-13')}
SPEED_RE = re.compile(r'(1\.[2-9]\d*x|[2-9]\.\d+x|2[89]\dbpm|3\d\dbpm)', re.I)

def mods_of(s): return [m['acronym'] if isinstance(m, dict) else m for m in s.get('mods', [])]

# ---------- pool bests ----------
best = {}  # (player, code) -> dict(acc, est, src)
def offer(p, code, acc, est, src):
    cur = best.get((p, code))
    if cur is None or acc > cur['acc']: best[(p, code)] = {'acc': acc, 'est': bool(est), 'src': src}
for p, c, a, e in TRYOUT: offer(p, c, a, e, SOLO)

multis, extra_place, plays = [], {}, {}  # extra_place[player] -> list of pcts on non-pool maps
speed_place, sv_place, sv_acc = {}, {}, {}
for k in ('m1', 'm2'):
    m = M[k]; label, date = SESS[k]; maps = []
    per = {}  # player -> list of (pct, acc, win)
    for g in m['games']:
        b = g.get('beatmap') or {}; ver = b.get('version', '')
        bs = b.get('beatmapset') or {}
        st0 = g['scores'][0]['statistics'] if g['scores'] else {}
        if '[4K]' not in ver and (st0.get('perfect', 0) == 0 and st0.get('good', 0) == 0):
            continue  # not a 4K chart (e.g. 7K Sweets Holic)
        title = f"{bs.get('artist','')} - {bs.get('title','')} {ver.replace('[4K] ', '[')}{']' if ver.startswith('[4K] ') else ''}".strip()
        poolrow = BYBID.get(g['beatmap_id'])
        scores = []
        for s in g['scores']:
            p = users.get(s['user_id'], str(s['user_id'])); mods = mods_of(s); a = round(s['accuracy'] * 100, 2)
            stt = s['statistics']; total = sum(stt.get(x, 0) for x in ('perfect', 'great', 'good', 'ok', 'meh', 'miss'))
            scores.append({'player': p, 'acc': a, 'miss': stt.get('miss', 0), 'mods': '+'.join(mods) or 'NM'})
            plays.setdefault(p, []).append({'sess': label, 'acc': a, 'miss': stt.get('miss', 0), 'total': total})
            if poolrow:
                code, _, slot, _, od, _ = poolrow; hr = 'HR' in mods
                if (slot == 'HR') == hr: offer(p, code, a, False, label)
                else: offer(p, code, convert(stt, od, hr), True, label + ' (converted)')
        scores.sort(key=lambda x: -x['acc'])
        pl = ranked([(s['player'], s['acc']) for s in scores])
        for i, s in enumerate(scores):
            per.setdefault(s['player'], []).append((pl[s['player']], s['acc'], i == 0 and len(scores) > 1))
            if not poolrow:
                extra_place.setdefault(s['player'], []).append(pl[s['player']])
                if re.search(r'\bSV\b', ver + ' ' + bs.get('title', '')):
                    sv_place.setdefault(s['player'], []).append(pl[s['player']]); sv_acc.setdefault(s['player'], []).append(s['acc'])
                if SPEED_RE.search(ver) or SPEED_RE.search(bs.get('title', '')):
                    speed_place.setdefault(s['player'], []).append(pl[s['player']])
        cat = None
        if poolrow: cat = poolrow[1]
        elif re.search(r'\bSV\b', ver + ' ' + bs.get('title', '')): cat = 'SV'
        elif 'HowToPlayLN' in bs.get('artist', '') or 'Type-II' in ver: cat = 'LN'
        maps.append({'title': title, 'mods': '+'.join(g.get('mods') or []) or 'NM', 'pool_code': poolrow[0] if poolrow else None,
                     'cat': cat, 'scores': scores})
    table = [{'player': p, 'maps': len(v), 'avg_pct': round(st.mean(x[0] for x in v)), 'wins': sum(x[2] for x in v),
              'avg_acc': round(st.mean(x[1] for x in v), 2), 'median_acc': round(st.median(x[1] for x in v), 2)}
             for p, v in per.items()]
    table.sort(key=lambda r: (-r['avg_pct'], -r['median_acc']))
    multis.append({'id': m['match']['id'], 'name': m['match']['name'], 'date': date, 'label': label,
                   'url': f"https://osu.ppy.sh/community/matches/{m['match']['id']}", 'maps': maps, 'table': table})

# ---------- pool placements ----------
pool, pool_pct = [], {}
for code, cat, mods, bid, od, title in POOL:
    rows = sorted([(p, v) for (p, c), v in best.items() if c == code], key=lambda x: -x[1]['acc'])
    pr = ranked([(p, v['acc']) for p, v in rows])
    for p, v in rows: pool_pct[(p, code)] = pr[p]
    pool.append({'code': code, 'cat': cat, 'mods': mods, 'title': title, 'od': od, 'bid': bid,
                 'url': f'https://osu.ppy.sh/b/{bid}',
                 'best': [{'player': p, 'acc': v['acc'], 'est': v['est'], 'src': v['src'], 'pct': pr[p]} for p, v in rows]})

def mean(x): return round(st.mean(x), 2) if x else None
players = []
for key, (status, r4, rg, role) in PLAYERS.items():
    codes = [c for (p, c) in best if p == key]
    cats = {}
    svp = sv_place.get(key, [])
    for cname, sel in (('RC', lambda c: CAT[c] == 'RC'), ('LN', lambda c: CAT[c] == 'LN'),
                       ('HB', lambda c: CAT[c] == 'HB'), ('HR', lambda c: c in HRSLOT)):
        cs = [c for c in codes if sel(c)]
        cats[cname] = ({'acc': mean([best[(key, c)]['acc'] for c in cs]),
                        'pct': round(st.mean(pool_pct[(key, c)] for c in cs)), 'n': len(cs)} if cs else None)
    allp = [pool_pct[(key, c)] for c in codes] + extra_place.get(key, [])
    sp = speed_place.get(key, []) + ([pool_pct[(key, 'RC4')]] if (key, 'RC4') in pool_pct else [])
    mp = plays.get(key, [])
    if mp:  # robust: median per-play miss %, and IQR-based spread so a quit/fail doesn't dominate
        missr = st.median(100 * x['miss'] / max(1, x['total']) for x in mp)
        accs = sorted(x['acc'] for x in mp)
        sd = (accs[(3 * len(accs)) // 4] - accs[len(accs) // 4]) / 1.35 if len(accs) > 3 else (st.pstdev(accs) if len(accs) > 1 else 0)
    else:
        solo = [a for p, c, a, e in TRYOUT if p == key and not e]
        missr, sd = 0, (st.pstdev(solo) if len(solo) > 1 else None)
    cons = None if (not mp and sd is None) else max(0, min(100, round(100 - 15 * missr - 4 * sd)))
    if svp: cats['SV'] = {'acc': mean(sv_acc[key]), 'pct': round(st.mean(svp)), 'n': len(svp), 'note': 'non-pool SV map in the 7 Dec multi'}
    skills = {c: (cats[c]['pct'] if cats[c] else None) for c in ('RC', 'LN', 'HB', 'HR')}
    skills['Speed'] = round(st.mean(sp)) if sp else None
    skills['Consistency'] = cons
    trend = []
    solo_acc = [a for p, c, a, e in TRYOUT if p == key and not e]
    if solo_acc: trend.append({'label': '2-11 Dec solo', 'acc': round(st.median(solo_acc), 2), 'n': len(solo_acc)})
    for k in ('m1', 'm2'):
        xs = [x['acc'] for x in mp if x['sess'] == SESS[k][0]]
        if xs: trend.append({'label': SESS[k][0], 'acc': round(st.median(xs), 2), 'n': len(xs)})
    players.append({
        'key': key, 'osu_name': osu_name.get(key, key), 'id': ids.get(key), 'avatar': avatar.get(key),
        'profile': f"https://osu.ppy.sh/users/{ids[key]}" if key in ids else None,
        'status': status, 'rank_4k': r4, 'rank_global': rg, 'role': role,
        'overall_pct': round(st.mean(allp)) if allp else None,
        'maps_played': len(allp), 'pool_maps': len(codes),
        'avg_acc': mean([best[(key, c)]['acc'] for c in codes]),
        'categories': cats, 'skills': skills,
        'history': HISTORY.get(key, {'4DM23': None, '4DM24': None, 'LMM': None, 'pooled': None}),
        'trend': trend, 'multi_misses': sum(x['miss'] for x in mp), 'multi_plays': len(mp),
        'strengths': [], 'weaknesses': [], 'fit': '',
    })

P = {p['key']: p for p in players}
json.dump({'players': players, 'pool': pool, 'multis': multis}, open(W + '_stage1.json', 'w'), indent=1)

# ---------- text: strengths / weaknesses / fit (generated from the numbers) ----------
LBL = {'RC': 'rice', 'LN': 'LN', 'HB': 'hybrid', 'HR': 'HR slots'}
def f(x): return f'{x:.2f}%'
for p in players:
    c = p['categories']; have = [(k, v) for k, v in c.items() if v and k in LBL]
    if have:
        top = max(have, key=lambda kv: (kv[1]['pct'], kv[1]['acc']))
        low = min(have, key=lambda kv: (kv[1]['pct'], kv[1]['acc']))
        p['strengths'].append(f"{LBL[top[0]]}: {f(top[1]['acc'])} avg over {top[1]['n']} pool map{'s' if top[1]['n'] > 1 else ''}, placement {top[1]['pct']}")
        if low[0] != top[0]:
            p['weaknesses'].append(f"{LBL[low[0]]}: {f(low[1]['acc'])} avg, placement {low[1]['pct']}")
    tops = [b['code'] for b in pool for i, x in enumerate(b['best']) if i == 0 and x['player'] == p['key']]
    if tops: p['strengths'].append('best in the group on ' + ', '.join(tops))
    missing = [b['code'] for b in pool if not any(x['player'] == p['key'] for x in b['best'])]
    if p['status'] != 'guest' and missing:
        p['weaknesses'].append(f"no score yet on {', '.join(missing)}" if len(missing) < 11 else 'no tryout pool scores yet')

FIT = {
    'iParacosm': 'LN anchor. best on every LN map (LN avg 99.14%); also strong on HB1/HB2.',
    'SkinnyAlexandre': 'RC and HR starter. top RC average (99.58%) and best on RC1 and RC2 with HR; LN is the gap.',
    'MilkWatcher': 'RC starter and the strongest second-LN option so far (LN 98.47%, second to iParacosm on 3 of 4 LN maps).',
    'Xboxplayer69': 'HB and tech-RC depth. tied top placement on 13 Dec (65) with iParacosm; HR maps are his weak spot.',
    'Kubanana': 'RC/speed depth. 99.61% on RC4 and steady accuracy, but bottom half on HR and HB so far.',
    'SureFir3': 'not enough pool data yet: 2 pool maps. 7 Dec multi was mid-pack (51 placement).',
    'Spocs': 'RC depth only. RC is close to the group (98.91%) but LN and HB are well behind.',
    '-Nightkore': 'no pool scores yet. only 3 maps in the 7 Dec multi (96.29% on the SV map).',
    'C0mp1ex_': 'not on the tryout list, but won 15 of 18 maps in the 7 Dec multi. worth checking eligibility.',
    'keynumb': 'guest. bottom of both lobbies he played.',
    'volcanic': 'guest. one map only.',
}
for p in players: p['fit'] = FIT.get(p['key'], '')

players.sort(key=lambda p: (p['status'] == 'guest', -(p['overall_pct'] or -1) if p['pool_maps'] >= 3 else 1000 - p['pool_maps']))

data = {
    'generated': '2026-12-13',
    'title': 'Team Ireland — 4DM27 trials',
    'sources': [
        {'label': 'osu! match 122269986 ("milk", 7 Dec)', 'url': 'https://osu.ppy.sh/community/matches/122269986'},
        {'label': 'osu! match 122296564 (Team Ireland trials, 13 Dec)', 'url': 'https://osu.ppy.sh/community/matches/122296564'},
        {'label': 'tryout tracker (solo screenshots 2-11 Dec)', 'url': 'https://docs.google.com/spreadsheets/d/1bFyyVZfNqewNBnedXVfbr_1G07dLsgPeeq4sCIY5v-M/edit'},
        {'label': '4DM27 coaching & statistics doc (4DM23, 4DM24, LMM)', 'url': 'https://docs.google.com/document/d/1ov9QNz5OJXyzfMhyBuE68MnltiZSjtz2UR-b8Z5UAKY/edit'},
        {'label': '4DM24 coaching analysis sheet', 'url': 'https://docs.google.com/spreadsheets/d/12Zp4YXArtBkaIc6M0rLFV99Txeq7iIr0dx4smghpNZM/edit'},
    ],
    'summary': {
        'headline': [
            'iParacosm is the LN anchor: best score on all four LN pool maps, LN average 99.14%.',
            'SkinnyAlexandre has the best rice: 99.58% RC average and top on both HR rice maps (99.38% Ekoro, 99.45% Pinkshift).',
            '13 Dec trials: iParacosm and Xboxplayer69 tied on 65 average placement; iParacosm won 12 of the 28 maps.',
            'MilkWatcher is the best second-LN option so far: 98.47% LN average, second to iParacosm on three LN maps.',
            'C0mp1ex_ won 15 of 18 maps in the 7 Dec multi but is not on the tryout list.',
        ],
        'team_needs': [
            'a second LN player: only iParacosm averages above 99% on LN; MilkWatcher is next at 98.47%.',
            'SV: the pool has no SV maps and only one SV chart has been played (Ievan Polkka, 7 Dec). LN was also our worst category at 4DM24 (2-8).',
            'HR LN: nobody has broken 98.4% on LN3 (Hachigatsu HR); the best is an estimate from a no-HR run.',
            'more data from SureFir3, -Nightkore and Spocs on the pool (2, 0 and 10 maps; Spocs only 4 in the trials).',
        ],
        'lineup': [
            {'player': 'iParacosm', 'role': 'LN anchor, HB', 'confidence': 'high'},
            {'player': 'SkinnyAlexandre', 'role': 'RC starter, HR', 'confidence': 'high'},
            {'player': 'MilkWatcher', 'role': 'RC starter, second LN', 'confidence': 'medium'},
            {'player': 'Xboxplayer69', 'role': 'HB, tech RC', 'confidence': 'medium'},
            {'player': 'Kubanana', 'role': 'RC/speed depth', 'confidence': 'low'},
            {'player': 'SureFir3', 'role': 'RC, needs pool scores', 'confidence': 'low'},
        ],
    },
    'players': players,
    'pool': pool,
    'multis': multis,
    'history': {
        '4DM24': {'category_record': {'RC': [5, 5], 'HB': [2, 1], 'LN': [2, 8], 'SV': [1, 1]},
                  'notes': 'map wins-losses by category. LN was the clear weak spot.'},
        '4DM23': {'seed': 31, 'record': [0, 10], 'notes': 'seed 31, lost every map.'},
        'projection': {'map_win_rate_now': 42, 'map_win_rate_projected': 47},
    },
    'estimates_note': ('Some scores were played with the wrong mod for their slot (HR on a no-mod map, or no HR on an HR map). '
                       'For those, the hit spread is fitted from the MAX/300/200 counts and judged again with the slot\'s timing windows '
                       '(HR makes them 1.4x tighter), keeping 100s, 50s and misses the same. Checked against real pairs, it is usually within about 0.5%. '
                       'They are marked "est".'),
}
json.dump(data, open(W + 'data.json', 'w'), indent=1, ensure_ascii=False)
print('ok', len(players), 'players')
