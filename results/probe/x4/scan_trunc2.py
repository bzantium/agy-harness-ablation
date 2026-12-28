import json,glob,os,re,collections
root=os.path.expanduser('~/.cache/aha-runs')
tr=[];untr=collections.defaultdict(int);runs=collections.Counter();per_route=collections.Counter()
for f in glob.glob(root+'/cnt-*/stream.jsonl'):
    run=os.path.basename(os.path.dirname(f))
    for l in open(f):
        try:j=json.loads(l)
        except:continue
        su=j.get('step_update') or {}; ti=su.get('tool_info') or {}; out=ti.get('output')
        if su.get('state')!='DONE' or not isinstance(out,str): continue
        n=ti.get('name')
        m=re.search(r'<truncated (\d+) of (\d+) bytes from the middle',out)
        if m: tr.append((int(m.group(2)),int(m.group(1)),len(out.encode()),n,run)); runs[run]+=1; per_route['plan' if '-plan_' in run else 'api']+=1
        else: untr[n]=max(untr[n],len(out.encode()))
        per_route['calls_'+('plan' if '-plan_' in run else 'api')]+=1
tr.sort()
print('truncated outputs',len(tr),'in runs',len(runs),per_route)
print('smallest truncated originals',[t[:3] for t in tr[:5]]); print('largest',[t[:3] for t in tr[-5:]])
print('kept bytes (orig-cut):',sorted(set(t[0]-t[1] for t in tr))[:10])
print('max untruncated output bytes by tool',dict(untr))
fam=collections.Counter(re.sub(r'-r\d+-\d+$','',r).split('-')[1] for r in runs); print(fam)
