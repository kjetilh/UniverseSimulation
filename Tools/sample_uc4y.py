"""Natural two-hop arrivals, matched counterfactuals before free follow-up."""
import gzip
import random
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from Tools.sample_uc4x import law, initialize, compact, sha, fast_step, dump_state, restore, localize
from Tools.verify_uc4s import profile
from Tools.uc3g_match import component


def stream(w,key):
    return random.Random(int(sha(f"UC4Y/{w}/{key}".encode())[:16],16))


def capacity(g,u,x):
    # Symmetric unit capacities, including reverse residuals. Stop at three.
    rem={v:dict.fromkeys(ns,1) for v,ns in g.items()}
    for value in range(3):
        prev={u:None}
        queue=[u]
        for v in queue:
            if x in prev:
                break
            for w,n in rem[v].items():
                if n and w not in prev:
                    prev[w]=v
                    queue.append(w)
        if x not in prev:
            return value
        v=x
        while v!=u:
            w=prev[v]
            rem[w][v]-=1
            rem[v][w]+=1
            v=w
    return 3


def branch(base,j,u,c):
    q=law.clone_state(base)
    v=q.units[j]
    law.apply_event(q,j,"slide",u,c)
    law.apply_event(q,j,"cut",v)
    return q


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
        if k in labels:
            labels[k].append((c,profile(s)))
    return sorted((a,b) for a,f in labels[1] for b,t in labels[2] if f==t)


def one(n,i,check=False):
    seed=309040000000+n*100000+i
    w=f"y{n}-{i:04d}"
    r=dict(world=w,n=n,i=i,seed=seed,block=i//2048)
    s,rng,_=initialize(dict(n=n,units=n//4,seed=seed,role="candidate"))
    g=s.adjacency
    last=[None]*len(s.units)
    while s.ticks<4*n and s.attempts<4096 and any(g[v] for v in s.units):
        prev=s.units[:]
        e=law.attempt_step(s,rng) if check else fast_step(s,rng)
        if prev==s.units:
            continue
        j=next(k for k,v in enumerate(prev) if s.units[k]!=v)
        x=last[j]
        v=last[j]=prev[j]
        if not e or e.kind!="slide" or x not in g[v]:
            continue
        u,c=e.target,e.carried
        if x==u or x in g[u] or len(g[v])<2 or not (g[u]&g[x]-{v,c}):
            continue
        before=law.clone_state(s)
        law.apply_event(before,j,"slide",v,c)
        before.attempts-=2
        before.ticks-=2
        p,k=localize(before,u,j)
        options=eligible(p,k,u,x)
        if options:
            a,b=stream(w,"pick").choice(options)
            r.update(state=dump_state(p),actor=k,u=u,x=x,v=v,one=a,two=b,natural=c,
                     choices=options,hosts=len(p.units),equal_degree=len(g[a])==len(g[b]))
            break
    return dict(**r,ticks=s.ticks,attempts=s.attempts,end=sha(compact(dump_state(s)).encode()))


def main(d):
    if not __debug__ or law.DEFAULT_WEIGHTS!=(4,1,2,1):
        raise RuntimeError("UC3 and assertions required")
    d.mkdir(exist_ok=False)
    with gzip.open(d/"UC4Y_starts.jsonl.gz","xt") as f:
        for b in range(2):
            for n in (32,64):
                counts=[0,0,0,0]
                for i in range(2048*b,2048*(b+1)):
                    r=one(n,i)
                    if "state" in r or i%128==0:
                        assert compact(r)==compact(one(n,i,True))
                    if "state" in r:
                        counts[0]+=1
                        counts[1]+=r["natural"]==r["one"]
                        counts[2]+=r["natural"]==r["two"]
                        counts[3]+=r["equal_degree"]
                    f.write(compact(r)+"\n")
                print(b,n,counts,flush=True)


if __name__=="__main__":
    main(Path(sys.argv[1]))
