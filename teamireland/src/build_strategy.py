"""Build strategy.json for the rivalry page.

Inputs: data.json (verified pool bests, categories, multis) + hard facts from the
coaching work (4DM24 category record, 4DM27 pool format, past percentiles).

est_map_win formula (per category):
  base   = smoothed 4DM24 win rate = (wins + 1) / (maps + 2) * 100   (Laplace, so 2-1 isn't read as 67%)
  lineup = best-4 average best accuracy on that category's tryout maps (real scores; an estimate
           counts but is flagged) -> compared with the roster average across RC/LN/HB
  adj    = 25 * (lineup_acc - roster_mean_acc)   # +0.4% acc above our own average ~ +10 win%
  depth  = +3 per new (non-4DM24) player in the best 4 placing >= 60 in the group on that category
  est_map_win = clamp(base + adj + depth, 20, 70)
HR has no 4DM24 record: base = the 4DM24 overall rate (10-15 -> 42% via projection doc).
SV: base from 1-1, then -10 because nobody has played an SV pool map (only one non-pool SV chart).
TB: the projected overall map win rate (47%).
"""
import os
import json
from statistics import mean

D = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'data.json')))
P = {p['key']: p for p in D['players']}
REG = ['Kubanana', 'MilkWatcher', 'SkinnyAlexandre', 'iParacosm', 'Xboxplayer69', '-Nightkore', 'Spocs']
RETURNING = {'iParacosm', 'MilkWatcher', '-Nightkore'}
REC24 = {'RC': (5, 5), 'HB': (2, 1), 'LN': (2, 8), 'SV': (1, 1)}
SLOTS = {'RO32': {'RC': 5, 'HB': 3, 'LN': 2, 'HR': 2, 'SV': 2, 'TB': 1},
         'QF': {'RC': 6, 'HB': 3, 'LN': 3, 'HR': 2, 'SV': 2, 'TB': 1},
         'F': {'RC': 7, 'HB': 4, 'LN': 3, 'HR': 2, 'SV': 2, 'TB': 1}}

# per player per category: list of (acc, est) from the tryout pool bests (registered players only)
cat_maps = {}
for m in D['pool']:
    cats = [m['cat']] + (['HR'] if m.get('mods') == 'HR' else [])
    for b in m['best']:
        if b['player'] not in REG:
            continue
        for c in cats:
            cat_maps.setdefault(c, {}).setdefault(b['player'], []).append((b['acc'], bool(b.get('est'))))

def best4(cat):
    rows = []
    for pl, lst in cat_maps.get(cat, {}).items():
        accs = [a for a, _ in lst]
        n_est = sum(1 for _, e in lst if e)
        # need at least 2 maps in the category to be trusted for a lineup
        if len(accs) < 2:
            continue
        rows.append((mean(accs), pl, len(accs), n_est))
    rows.sort(reverse=True)
    return rows[:4], rows

lineup_acc = {}
lineups = {}
for c in ['RC', 'LN', 'HB', 'HR']:
    top, _ = best4(c)
    lineups[c] = top
    lineup_acc[c] = mean(r[0] for r in top)
roster_mean = mean(lineup_acc[c] for c in ['RC', 'LN', 'HB'])

def pct(pl, c):
    cat = (P[pl].get('categories') or {}).get(c)
    return cat['pct'] if cat else None

def clamp(x, lo=20, hi=70):
    return max(lo, min(hi, x))

outlook = []
win = {}
for c in ['RC', 'HB', 'LN', 'HR']:
    if c in REC24:
        w, l = REC24[c]
        base = (w + 1) / (w + l + 2) * 100
    else:
        base = 42.0
    adj = 25 * (lineup_acc[c] - roster_mean)
    depth = 3 * sum(1 for r in lineups[c] if r[1] not in RETURNING and (pct(r[1], c) or 0) >= 60)
    w_ = round(clamp(base + adj + depth))
    win[c] = w_
    outlook.append({'cat': c, 'slots_ro32': SLOTS['RO32'][c],
                    'our_best': [r[1] for r in lineups[c]],
                    'best4_acc': round(lineup_acc[c], 2),
                    'est_map_win': w_,
                    'verdict': 'strength' if w_ >= 50 else ('coin flip' if w_ >= 40 else 'weakness')})
# SV and TB
w, l = REC24['SV']
win['SV'] = round(clamp((w + 1) / (w + l + 2) * 100 - 10))
outlook.append({'cat': 'SV', 'slots_ro32': 2, 'our_best': ['-Nightkore', 'MilkWatcher'], 'best4_acc': None,
                'est_map_win': win['SV'], 'verdict': 'unknown (no pool data)'})
win['TB'] = 47
outlook.append({'cat': 'TB', 'slots_ro32': 1, 'our_best': [r[1] for r in lineups['RC']], 'best4_acc': None,
                'est_map_win': 47, 'verdict': 'coin flip'})

# expected map wins per category if every slot in the RO32 pool got played once
pie = [{'label': c, 'v': round(SLOTS['RO32'][c] * win[c] / 100, 2)} for c in ['RC', 'HB', 'LN', 'HR', 'SV', 'TB']]
exp_total = round(sum(x['v'] for x in pie), 1)

order = sorted(['RC', 'HB', 'LN', 'HR'], key=lambda c: -win[c])

def names(c):
    return ', '.join(r[1] for r in lineups[c])

lineup_out = []
why = {
    'RC': 'top 4 by rice average (SkinnyAlexandre 99.58%, MilkWatcher 99.33%). Spocs edges Xboxplayer69 (98.91% vs 98.66%) but one of his four is an estimate; Kubanana 98.81% is next.',
    'HB': 'MilkWatcher 99.00% leads; SkinnyAlexandre, Kubanana, iParacosm and Xboxplayer69 are packed at 98.60-98.68%. SkinnyAlexandre took HB3 (the evil one).',
    'LN': 'iParacosm is the only 99%+ LN player (99.14%); everyone else is 97-98.5%.',
    'HR': 'SkinnyAlexandre 98.80% and MilkWatcher 98.65% carry HR, iParacosm 98.51%; Xboxplayer69 (97.05%) and Kubanana (97.02%) drop off.',
}
for c in ['RC', 'HB', 'LN', 'HR']:
    lineup_out.append({'cat': c, 'players': [r[1] for r in lineups[c]],
                       'avg_acc': [round(r[0], 2) for r in lineups[c]],
                       'why': why[c]})
lineup_out.append({'cat': 'SV', 'players': ['-Nightkore', 'MilkWatcher', 'iParacosm', 'SkinnyAlexandre'],
                   'why': 'no pool SV data. -Nightkore was trialled for SV (96.29% on Ievan Polkka, 7 Dec); MilkWatcher hit 98.00% there with FL. needs real SV trials.'})

S = {
    'generated': D.get('generated', '2026-12-13'),
    'summary': [
        'rice is the engine: best-4 average {:.2f}% ({}). RC is 5 of 15 RO32 slots, so pick it and win it.'.format(lineup_acc['RC'], names('RC')),
        'hybrid is our quiet strength: 4DM24 went 2-1 there and five players average 98.6%+ on the HB maps (best 4: {}).'.format(names('HB')),
        'LN is one player deep: iParacosm 99.14%, next best MilkWatcher 98.47%. 4DM24 went 2-8 on LN, so ban it until a second LN player shows up.',
        'SV is a blind spot: zero pool SV data and 2 SV slots every round. ban it, and trial SV now.',
        'register SureFir3 before 19 Dec if we want him: he played the 7 Dec multi but is not on the registration list.',
    ],
    'category_outlook': outlook,
    'pick_ban': {
        'picks': order[:2],
        'bans': ['SV', 'LN'],
        'notes': 'pick {} first ({}% and {}% est. map wins). ban SV (no data) and LN (one-deep, 2-8 at 4DM24). '
                 'if the other team bans RC, fall back to HB. on HR picks, play SkinnyAlexandre + MilkWatcher, not Kubanana/Xboxplayer69 (97% on HR).'
                 .format(order[0], win[order[0]], win[order[1]]),
    },
    'lineups': lineup_out,
    'pie_map_wins': pie,
    'expected_map_wins_ro32_pool': exp_total,
    'est_map_win_formula': 'smoothed 4DM24 category win rate + 25 x (category best-4 accuracy - roster average) + 3 per new player placing 60+ in that category; clamped 20-70. HR uses the 42% overall rate as its base; SV takes -10 for having no data; TB uses the 47% projection.',
    'priorities': [
        {'rank': 1, 'what': 'register SureFir3 (or confirm he is out) before registrations close 19 Dec',
         'who': 'SureFir3 / captain', 'why': 'he is the only extra RC body (99.37% on RC3/RC4) and is missing from the 7 Irish registrations.'},
        {'rank': 2, 'what': 'run an SV trial: 2-3 SV maps at the RO32 level',
         'who': '-Nightkore, MilkWatcher, iParacosm', 'why': 'SV is 2 slots every round and we have one non-pool SV score; iParacosm\'s past SV percentile is 16, -Nightkore\'s 33.'},
        {'rank': 3, 'what': 'find a second LN player',
         'who': 'MilkWatcher (98.47% LN), Kubanana (LN2 98.71%), Xboxplayer69', 'why': 'only iParacosm is 99%+ on LN; LN went 2-8 at 4DM24 and grows to 3 slots from QF.'},
        {'rank': 4, 'what': 'HR LN practice on Hachigatsu (LN3)',
         'who': 'whole LN lineup', 'why': 'best real HR LN3 is 98.09% (iParacosm, 13 Dec); every 98%+ entry above that is an estimate from a no-HR run.'},
        {'rank': 5, 'what': 'cut misses on long maps',
         'who': 'MilkWatcher, Xboxplayer69, Kubanana', 'why': 'in the 13 Dec trials median accuracy (98.6-99.0%) sits well above the average (96.5-98.1%): a few blown maps (Gigantic 92.38%, Ekoro HR 90.98%, Pinkshift HR 76.56%) are costing the most.'},
        {'rank': 6, 'what': 'get Spocs and -Nightkore through the full pool',
         'who': 'Spocs, -Nightkore', 'why': 'Spocs played 4 maps in the trials; -Nightkore has 0 pool maps. we cannot pick a 4v4 lineup around players we have not seen.'},
    ],
    'history_lesson': '4DM23: seed 31, lost every map (0-10). 4DM24: RC 5-5, HB 2-1, LN 2-8, SV 1-1, so rice and hybrid held up and LN sank us. '
                      'this roster is deeper on rice and hybrid than 2024, but LN depth and SV are the same holes. '
                      'projected map win rate moves from 42% to 47% with the current core.',
}
json.dump(S, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'strategy.json'), 'w'), indent=1, ensure_ascii=False)
print(json.dumps({'win': win, 'lineup_acc': {k: round(v, 2) for k, v in lineup_acc.items()},
                  'roster_mean': round(roster_mean, 2), 'lineups': {c: [(r[1], round(r[0], 2), r[2], r[3]) for r in lineups[c]] for c in lineups},
                  'pie': pie, 'exp_total': exp_total}, indent=1))
