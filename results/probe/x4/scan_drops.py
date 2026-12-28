import json,glob,os,collections
root=os.path.expanduser('~/.cache/aha-runs')
stats=collections.Counter(); events=[]; maxes=[]
for f in sorted(glob.glob(root+'/cnt-*/calls.jsonl')):
    rows=[json.loads(l) for l in open(f) if l.strip()]
    rows=[r for r in rows if r.get('sent_by_agy')]
    if not rows: continue
    # group by conversation key: system_chars + tool count (subagents differ)
    groups=collections.defaultdict(list)
    for r in rows:
        s=r['sent_by_agy']; groups[(s['system_chars'],len(s['tool_names']))].append(r)
    run=os.path.basename(os.path.dirname(f))
    for k,g in groups.items():
        stats['sessions']+=1
        mx=max(r['sent_by_agy']['body_chars'] for r in g)
        mp=max((r.get('usage') or {}).get('promptTokenCount',0) for r in g)
        maxes.append((mp,mx,len(g),run,k))
        for a,b in zip(g,g[1:]):
            sa,sb=a['sent_by_agy'],b['sent_by_agy']
            ua=(a.get('usage') or {}).get('promptTokenCount'); ub=(b.get('usage') or {}).get('promptTokenCount')
            d=[]
            for key in ('n_contents','body_chars','n_function_calls_in_history'):
                if sb[key]<sa[key]: d.append((key,sa[key],sb[key]))
            if ua and ub and ub<ua: d.append(('prompt',ua,ub))
            stats['pairs']+=1
            if d: events.append((run,k,a.get('call_index'),b.get('call_index'),d,sa['recovery_turns'],sb['recovery_turns'],b.get('status')))
print(stats, 'drop events',len(events))
for e in events[:80]: print(e)
maxes.sort(reverse=True)
print('top prompt tokens:')
for m in maxes[:15]: print(m)
print('longest:')
for m in sorted(maxes,key=lambda m:-m[2])[:12]: print(m)
import itertools
nr=collections.Counter(m[3] for m in maxes); print('runs with >1 group',[(r,c) for r,c in nr.items() if c>1][:20])
