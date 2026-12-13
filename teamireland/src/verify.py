import json
D=json.load(open('data.json')); R=json.load(open('../multis.json'))
NM={'mi1k':'MilkWatcher','spocs':'Spocs'}
fails=[];ok=[]
def nm(u,users): n=users[str(u)]['n'] if str(u) in users else str(u); return NM.get(n,n)
def mods(s): return '+'.join(m['acronym'] if isinstance(m,dict) else m for m in s.get('mods',[])) or 'NM'
def miss(st): return st.get('miss',st.get('count_miss',0)) or 0
POOL={4984986:('RC1','HR'),3393758:('RC2','HR'),3429136:('RC3','NM'),2842360:('RC4','NM'),5143741:('LN1','NM'),5319340:('LN2','NM'),5278505:('LN3','HR'),4858628:('LN4','NM'),5278526:('HB1','NM'),5278502:('HB2','NM'),5222314:('HB3','NM')}
# 1+2 multis
key={122269986:'m1',122296564:'m2'}
multi_best={}  # (code,player)->acc correct-mod
wrongmod=[]
for M in D['multis']:
    raw=R[key[M['id']]]; users=raw['users']
    games=[g for g in raw['games'] if '[4K]' in (g['beatmap'] or {}).get('version','') or 'gwb' not in (g['beatmap'] or {}).get('version','')]
    games=[g for g in games if not ((g['beatmap'] or {}).get('version','')=="gwb's Extra")]
    if len(games)!=len(M['maps']): fails.append(f"multi {M['id']}: {len(M['maps'])} maps shown vs {len(games)} raw 4K games")
    stats={}
    mm=0
    for g,mp in zip(games,M['maps']):
        raw_sc={nm(s['user_id'],users):(round(s['accuracy']*100,2),mods(s),miss(s['statistics'])) for s in g['scores']}
        shown={s['player']:(s['acc'],s.get('mods','NM') or 'NM',s.get('miss')) for s in mp['scores']}
        for p,v in raw_sc.items():
            sv=shown.get(p)
            if sv is None or abs(sv[0]-v[0])>0.005 or sv[1]!=v[1] or (sv[2] is not None and sv[2]!=v[2]):
                mm+=1; fails.append(f"multi {M['id']} '{mp['title'][:30]}' {p}: shown {sv} raw {v}")
        # placement
        order=sorted(raw_sc.items(),key=lambda x:-x[1][0]); n=len(order)
        for i,(p,v) in enumerate(order):
            st=stats.setdefault(p,{'maps':0,'wins':0,'acc':[],'pct':[]})
            st['maps']+=1; st['acc'].append(v[0]); st['pct'].append(100*(1-i/(n-1)) if n>1 else 100)
            if i==0: st['wins']+=1
            bid=g['beatmap_id']
            if bid in POOL:
                code,slot=POOL[bid]; pm=v[1].replace('MR','').strip('+') or 'NM'
                good=('HR' in pm)==(slot=='HR')
                if good: multi_best[(code,p)]=max(multi_best.get((code,p),0),v[0])
                else: wrongmod.append((code,p,v[0],v[1]))
    if mm==0: ok.append(f"1. multi {M['id']}: all {sum(len(m['scores']) for m in M['maps'])} scores match raw")
    tb={r['player']:r for r in M['table']}; bad=0
    for p,st in stats.items():
        r=tb.get(p)
        exp=(st['maps'],st['wins'],round(sum(st['acc'])/len(st['acc']),2),round(sum(st['pct'])/len(st['pct'])))
        if not r: fails.append(f"multi {M['id']} table missing {p}"); bad+=1; continue
        got=(r['maps'],r['wins'],r['avg_acc'],r['avg_pct'])
        if got[0]!=exp[0] or got[1]!=exp[1] or abs(got[2]-exp[2])>1 or abs(got[3]-exp[3])>1:
            bad+=1; fails.append(f"multi {M['id']} table {p}: shown maps/wins/acc/pct {got} recomputed {exp}")
    if not bad: ok.append(f"2. multi {M['id']} table: maps/wins/avg acc/avg placement match recompute")
# 3 pool
T={ # tracker solo/multi rows: player: {code:[(acc,est)]}
'SkinnyAlexandre':{'RC1':[(98.93,0)],'RC2':[(99.45,0)],'RC3':[(99.69,0),(99.83,0)],'RC4':[(99.67,0)],'LN1':[(96.24,0)],'LN3':[(97.57,1)],'HB3':[(98.05,0)]},
'Xboxplayer69':{'RC3':[(99.57,0),(99.75,0),(99.65,0)],'LN2':[(98.66,0)],'LN4':[(98.37,0)],'HB1':[(98.95,0),(99.05,0)],'HB2':[(99.11,0)],'HB3':[(97.59,0)]},
'SureFir3':{'RC4':[(99.34,0)],'RC3':[(99.40,0)]},
'Spocs':{'RC1':[(98.42,0),(98.83,0),(98.73,1)],'RC2':[(97.69,0),(97.66,0),(97.98,1)],'RC3':[(99.43,0),(99.15,0)],'RC4':[(99.01,0),(99.25,0),(99.38,0)],'LN1':[(94.84,0)],'LN2':[(96.18,0)],'LN3':[(91.51,1)],'LN4':[(90.51,0)],'HB1':[(93.62,0)],'HB2':[(96.36,0)]},
'MilkWatcher':{'RC1':[(98.52,0),(99.02,1)],'RC2':[(98.82,0),(98.90,0)],'RC3':[(99.72,0)],'RC4':[(99.69,1)],'LN1':[(98.28,0)],'LN3':[(97.44,0),(97.74,0),(98.02,1)],'LN4':[(98.95,0)]},
'iParacosm':{'RC2':[(96.67,0),(98.10,0)],'RC3':[(99.05,0),(99.53,0)],'RC4':[(99.05,0),(99.26,0)],'LN1':[(99.19,0),(99.19,1),(99.11,1)],'LN2':[(99.31,0),(99.43,0)],'LN3':[(97.86,0),(98.38,1)],'LN4':[(99.39,0),(99.37,0)],'HB1':[(99.05,0),(99.21,0)],'HB2':[(98.91,0),(99.27,0)],'HB3':[(97.33,0)]},
}
pb=0
for m in D['pool']:
    code=m['code']; shown={b['player']:(b['acc'],bool(b.get('est'))) for b in m['best']}
    players=set(shown)|{p for p in T if code in T[p]}|{p for (c,p) in multi_best if c==code}
    for p in players:
        cands=[(a,bool(e)) for a,e in T.get(p,{}).get(code,[])]
        if (code,p) in multi_best: cands.append((multi_best[(code,p)],False))
        real=[a for a,e in cands if not e]; est=[a for a,e in cands if e]
        # wrong-mod multi plays become estimates; we only check shown >= best real and est flag consistency
        s=shown.get(p)
        wm=[w for w in wrongmod if w[0]==code and w[1]==p]
        if s is None:
            if real: pb+=1; fails.append(f"pool {code} {p}: missing; best real {max(real)}")
            continue
        if real and s[0]+0.005<max(real): pb+=1; fails.append(f"pool {code} {p}: shown {s[0]} but higher real {max(real)}")
        if not s[1] and real and abs(s[0]-max(real))>0.005 and s[0]>max(real): pb+=1; fails.append(f"pool {code} {p}: shown {s[0]} est=False but best real is {max(real)} (wrong-mod source? {wm})")
        if not s[1] and not real: pb+=1; fails.append(f"pool {code} {p}: shown {s[0]} est=False with no correct-mod play (wrong-mod: {wm})")
        if s[1] and real and max(real)>=s[0]-0.005: pb+=1; fails.append(f"pool {code} {p}: est {s[0]} shown though real {max(real)} >= it")
if not pb: ok.append("3. pool bests: every best = max correct-mod real play or flagged est; no missed higher real score")
print("WRONGMOD multi plays:",wrongmod)
print('\n'.join(ok)); print('FAILS:'); print('\n'.join(fails) or 'none')
