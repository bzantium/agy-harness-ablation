# Minimal copy of bench/agy_run.py's sealed per-run HOME setup (plan or dead-API route), for x4 probes.
import os,sys,json,shutil,subprocess,time
HOME=os.path.expanduser('~'); AGY=f'{HOME}/.local/bin/agy'
PLAN_TOKENS=["antigravity-oauth-token-unified","antigravity-oauth-token-unified-session","installation_id"]
name,route,prompt=sys.argv[1],sys.argv[2],sys.argv[3]
extra_env=json.loads(sys.argv[4]) if len(sys.argv)>4 else {}
timeout=int(sys.argv[5]) if len(sys.argv)>5 else 600
rd=f'{HOME}/.cache/aha-runs/x4-{name}-{int(time.time())}'
ws,home,zd=(os.path.join(rd,x) for x in ('ws','home','zdotdir'))
for d in (ws,zd): os.makedirs(d)
subprocess.run(['git','init','-q'],cwd=ws,check=True)
subprocess.run(['git','-c','user.name=dev','-c','user.email=dev@example.com','commit','-qm','init','--allow-empty'],cwd=ws,check=True)
cfg=os.path.join(home,'.gemini','antigravity-cli'); os.makedirs(cfg)
st={}
if route=='plan':
    for fn in PLAN_TOKENS:
        s=os.path.join(HOME,'.gemini','antigravity-cli',fn)
        if os.path.exists(s): shutil.copy2(s,os.path.join(cfg,fn))
else:
    st={"modelProvider":"gemini"}
json.dump(st,open(os.path.join(cfg,'settings.json'),'w'))
env={"HOME":home,"PATH":f"{HOME}/.local/bin:/usr/local/bin:/usr/bin:/bin","LANG":"C.UTF-8","TERM":"dumb","NO_COLOR":"1",
     "USER":os.environ.get("USER","dev"),"SHELL":"/bin/bash","ZDOTDIR":zd,**extra_env}
if route=='deadapi': env.update({"GEMINI_API_KEY":"sk-local-agy","GOOGLE_GEMINI_BASE_URL":"http://127.0.0.1:9"})
cmd=[AGY,"-p",prompt,"--output-format","stream-json","--dangerously-skip-permissions","--print-timeout",f"{timeout}s","--model","gemini-4-neon-high"]
t0=time.time()
with open(os.path.join(rd,'stream.jsonl'),'w') as o, open(os.path.join(rd,'stderr.txt'),'w') as e:
    p=subprocess.run(cmd,cwd=ws,env=env,stdout=o,stderr=e,stdin=subprocess.DEVNULL,timeout=timeout+120)
print(json.dumps({"rd":rd,"rc":p.returncode,"wall_s":round(time.time()-t0,1)}))
