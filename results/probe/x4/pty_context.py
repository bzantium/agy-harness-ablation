import os,sys,pty,time,select,re,signal,fcntl,termios,struct
home,ws,zd,route=sys.argv[1:5]; steps=sys.argv[5:]
HOME=os.path.expanduser('~')
env={"HOME":home,"PATH":f"{HOME}/.local/bin:/usr/local/bin:/usr/bin:/bin","LANG":"C.UTF-8","TERM":"xterm-256color",
     "USER":os.environ.get("USER","dev"),"SHELL":"/bin/bash","ZDOTDIR":zd}
if route=='deadapi': env.update({"GEMINI_API_KEY":"sk-local-agy","GOOGLE_GEMINI_BASE_URL":"http://127.0.0.1:9"})
pid,fd=pty.fork()
if pid==0:
    os.chdir(ws); os.execve(f"{HOME}/.local/bin/agy",["agy","--model","gemini-4-neon-high"],env)
fcntl.ioctl(fd,termios.TIOCSWINSZ,struct.pack('HHHH',60,200,0,0))
def clean(b): return re.sub(rb'\x1b\[[0-9;?$>=<]*[A-Za-z~]|\x1b\][^\x07]*\x07|\x1b[()][A-Z0-9]|\x1b[=>]',b'',b).decode('utf-8','replace')
def pump(sec):
    b=b''; t=time.time()
    while time.time()-t<sec:
        r,_,_=select.select([fd],[],[],0.3)
        if r:
            try: b+=os.read(fd,65536)
            except OSError: return b
    return b
keys={'ENTER':b'\r','DOWN':b'\x1b[B','UP':b'\x1b[A','ESC':b'\x1b','SPACE':b' ','RIGHT':b'\x1b[C','TAB':b'\t'}
allb=pump(8)
print('#### start\n',clean(allb)[-600:])
for s in steps:
    w=s.split(':')
    k,wait=w[0],float(w[1]) if len(w)>1 else 2
    os.write(fd,keys.get(k,k.encode())); b=pump(wait); allb+=b
    print('####',k,'\n',clean(b)[-900:])
os.kill(pid,signal.SIGKILL)
open(os.path.join(os.path.dirname(home),'pty.txt'),'w').write(clean(allb))
