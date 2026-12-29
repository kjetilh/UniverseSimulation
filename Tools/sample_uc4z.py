"""UC4Z: intervene after a spontaneous move, before the next choice."""
from pathlib import Path
import gzip
import random
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from Tools.sample_uc4y import (law, initialize, compact, sha, fast_step, dump_state,
                             restore, localize, component, capacity, branch, profile)


def stream(w,key):
    return random.Random(int(sha(f"UC4Z/{w}/{key}".encode())[:16],16))


def eligible(p,j,u,x):
    v=p.units[j]
    g=p.adjacency
    labels={1:[],2:[]}
    for c in sorted(g[v]-g[u]-{x,u}):
        s=branch(p,j,u,c)
        h=s.adjacency
        if len(h[x]&h[u])!=1 or len(component(h,u))!=len(g):
            continue
        k=capacity(h,u,x)
        if k==2:
            w,=h[u]&h[x]
            k=2 if x in component({v:ns-{w} for v,ns in h.items() if v!=w},u) else 1
            labels[k].append((c,profile(s)))
    return sorted((a,b) for a,f in labels[1] for b,t in labels[2] if f==t)


def one(n,i,check=False):
    seed=309070000000+n*100000+i
    w=f"z{n}-{i:04d}"
    r=dict(world=w,n=n,i=i,seed=seed,block=i//4096)
    s,rng,_=initialize(dict(n=n,units=n//4,seed=seed,role="candidate"))
    g=s.adjacency
    while s.ticks<4*n and s.attempts<4096 and any(g[v] for v in s.units):
        prev=s.units[:]
        e=law.attempt_step(s,rng) if check else fast_step(s,rng)
        if prev==s.units:
            continue
        j=next(k for k,v in enumerate(prev) if s.units[k]!=v)
        x,v=prev[j],s.units[j]
        if x not in g[v] or len(g[v])<4:
            continue
        opts=[]
        for u in sorted(g[v]-g[x]-{x}):
            if len(g[u]&g[x]-{v})!=1 or len(g[v]-g[u]-{u,x})<2:
                continue
            p,k=localize(s,u,j)
            opts.extend((u,a,b) for a,b in eligible(p,k,u,x))
        if opts:
            u,a,b=stream(w,"pick").choice(opts)
            p,k=localize(s,u,j)
            r.update(state=dump_state(p),actor=k,u=u,x=x,v=v,shared=a,separate=b,
                     choices=opts,hosts=len(p.units),equal_degree=len(g[a])==len(g[b]))
            break
    return dict(**r,ticks=s.ticks,attempts=s.attempts,end=sha(compact(dump_state(s)).encode()))


def main(d):
    if not __debug__ or law.DEFAULT_WEIGHTS!=(4,1,2,1):
        raise RuntimeError("UC3 and assertions required")
    d.mkdir(exist_ok=False)
    with gzip.open(d/"UC4Z_starts.jsonl.gz","xt") as f:
        for b in range(2):
            for n in (32,64):
                count=equal=0
                for i in range(4096*b,4096*(b+1)):
                    r=one(n,i)
                    if "state" in r or i%256==0:
                        assert compact(r)==compact(one(n,i,True))
                    if "state" in r:
                        count+=1
                        equal+=r["equal_degree"]
                    f.write(compact(r)+"\n")
                print(b,n,count,equal,flush=True)


if __name__=="__main__":
    main(Path(sys.argv[1]))
