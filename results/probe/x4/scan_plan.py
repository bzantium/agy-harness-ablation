import json,glob,os,collections
root=os.path.expanduser('~/.cache/aha-runs')
ev=[];tops=[];n=0;pairs=0
for f in sorted(glob.glob(root+'/cnt-*plan*/stream.jsonl')):
    run=os.path.basename(os.path.dirname(f))
    conv=collections.defaultdict(list)
    for l in open(f):
        try: j=json.loads(l)
        except: continue
        su=j.get('step_update')
        if su and su.get('usage'):
            u=su['usage']; conv[su['conversation_id']].append((su['step_index'],u.get('input_tokens',0)+u.get('cache_read_tokens',0)))
    for cid,g in conv.items():
        n+=1; tops.append((max(x[1] for x in g),len(g),run))
        for a,b in zip(g,g[1:]):
            pairs+=1
            if b[1]<a[1]*0.97: ev.append((run,cid[:8],a,b))
print('sessions',n,'pairs',pairs,'drops',len(ev))
for e in ev[:40]: print(e)
tops.sort(reverse=True)
for t in tops[:8]: print(t)
print('longest',sorted(tops,key=lambda t:-t[1])[:5])
