"""UC5A. Select two lawful moves for A and one fixed recipient B before follow-up."""
import gzip
import random
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from Tools.sample_uc4y import (law, initialize, compact, sha, fast_step, dump_state,
                             restore, localize, component, capacity, branch, profile)


def stream(w,key):
    return random.Random(int(sha(f"UC5A/{w}/{key}".encode())[:16],16))


def options(p,j,kind):
    g=p.adjacency
    v=p.units[j]
    for u in sorted(g[v]):
        candidates=g[v]-g[u]-{u}
        if len(candidates)<2:
            continue
        arms={}
        for l,x in enumerate(p.units):
            if x in g[u] or x in (v,u) or x in g[v]:
                continue
            bs=g[x]&candidates
            cs=candidates-g[x] if kind=="extra" else bs
            common=g[x]&g[u]
            if not bs or not cs or not common or (kind=="degree" and len(bs)<2):
                continue
            for k in sorted(bs|cs):
                if k not in arms:
                    h=branch(p,j,u,k)
                    arms[k]=profile(h) if len(component(h.adjacency,u))==len(g) else None
            for b in sorted(bs):
                for c in sorted(cs):
                    if kind=="degree" and len(g[b])>=len(g[c]):
                        continue
                    if arms[b] is not None and arms[b]==arms[c]:
                        yield (u,l,b,c,min(common))


def one(n,i,seed,kind,check=False):
    key=seed+n*100000+i
    w=f"{seed}-{n}-{i:05d}"
    s,rng,_=initialize(dict(n=n,units=n//4,seed=key,role="candidate"))
    g=s.adjacency
    r=dict(kind=kind,block=i//(SIZES[kind]//2),n=n,i=i,world=w,seed=key)
    while s.ticks<4*n and s.attempts<4096 and any(g[v] for v in s.units):
        prev=s.units[:]
        e=law.attempt_step(s,rng) if check else fast_step(s,rng)
        if prev==s.units:
            continue
        j=next(k for k,v in enumerate(prev) if s.units[k]!=v)
        v=s.units[j]
        if len(g[v])<3:
            continue
        p,j=localize(s,v,j)
        choices=list(options(p,j,kind))
        if choices:
            u,l,b,c,w0=stream(w,"pick").choice(choices)
            r.update(state=dump_state(p),actor=j,receiver=l,x=p.units[l],v=v,u=u,b=b,c=c,
                     w=w0,options=choices,equal_degree=len(g[b])==len(g[c]))
            break
    return dict(**r,ticks=s.ticks,attempts=s.attempts,end=sha(compact(dump_state(s)).encode()))


SIZES={"extra":512,"degree":3072}
SEEDS={"a":{"extra":309100000000,"degree":309110000000},
       "b":{"extra":309120000000,"degree":309130000000}}


def keys(sample):
    for kind,size in SIZES.items():
        for n in (32,64):
            for i in range(size):
                yield n,i,SEEDS[sample][kind],kind


if __name__=="__main__":
    if not __debug__ or law.DEFAULT_WEIGHTS!=(4,1,2,1):
        raise RuntimeError("UC3 and assertions required")
    d=Path(sys.argv[1])
    d.mkdir(exist_ok=False)
    for sample in SEEDS:
        counts={}
        with gzip.open(d/f"UC5A_{sample}_starts.jsonl.gz","xt") as f:
            for key in keys(sample):
                r=one(*key)
                if "state" in r or r["i"]%256==0:
                    assert compact(r)==compact(one(*key,check=True))
                if "state" in r:
                    k=(r["kind"],r["n"],r["block"])
                    counts[k]=counts.get(k,0)+1
                f.write(compact(r)+"\n")
        print(sample,counts,flush=True)
