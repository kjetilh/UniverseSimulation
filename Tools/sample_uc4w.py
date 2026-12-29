"""New UC3 worlds. Stop at first strictly matched and favorable return opportunity."""
from dataclasses import astuple
from pathlib import Path
import hashlib
import random
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from Tools.uc4s_select import alternatives,initialize,dump_state
from Tools.uc4u_observe import compact,law,sha,classify


def stream(w,key):
    return random.Random(int(sha(f"UC4W/{w}/{key}".encode())[:16],16))


def one(n,i):
    seed=309015000000+10000*n+i
    w=f"w{n}-{i:04d}"
    r=dict(n=n,seed=seed,world=w,tried=0)
    s,rng,_=initialize(dict(n=n,seed=seed,units=n//4,role="candidate"))
    pick=stream(w,"pick")
    h=hashlib.sha256()
    g=s.adjacency
    while s.ticks<4*n and s.attempts<4096 and any(g[v] for v in s.units):
        e=law.attempt_step(s,rng)
        h.update((compact(astuple(e))+"\n").encode())
        if not e.changed or e.kind!="slide" or len(g[e.carried])!=1:
            continue
        u,x=e.source,e.target
        ds=sorted(g[u]&g[x]&set(s.units))
        if not ds:
            continue
        opts=[b for b,_ in alternatives(s,e) if len(g[b])>1]
        if not opts:
            continue
        r["tried"]+=1
        t=dict(**r,u=u,x=x,a=e.carried,actor=e.unit_index,d=pick.choice(ds),
               b=opts[0],state=dump_state(s))
        m,_=classify(t)
        choices=sorted(set(opts)&set(m["fav"]))
        if choices:
            r=dict(**t,chosen=pick.choice(choices),options=choices)
            break
    return dict(**r,ticks=s.ticks,attempts=s.attempts,trace=h.hexdigest())


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Use assertions")
    d=Path(sys.argv[1])
    d.mkdir(exist_ok=False)
    rep=sys.argv[2:]==['rep']
    for j in range(2):
        with (d/f"UC4W_{j}_starts.jsonl").open("x") as f:
            for n in (32,64):
                count=0
                indices=range(4100+3200*j,7300+3200*j) if rep else range(2048*j,2048*(j+1))
                for i in indices:
                    r=one(n,i)
                    f.write(compact(r)+"\n")
                    count+=int("chosen" in r)
                print(j,n,count,flush=True)
