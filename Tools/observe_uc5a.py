"""Descriptive fresh worlds, no forced moves or changes to the event stream."""
from collections import Counter
import gzip
import json
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from Tools.sample_uc5a import initialize, law, compact, sha, dump_state


def observe(n,i):
    seed=309140000000+100000*n+i
    h,rng,_=initialize(dict(n=n,units=n//4,seed=seed,role="candidate"))
    g=h.adjacency
    r=dict(n=n,i=i,seed=seed)
    last={}
    events=[]
    while h.ticks<4*n and h.attempts<4096 and any(g[t] for t in h.units):
        e=law.attempt_step(h,rng)
        if not e.changed:
            continue
        j,a,t,c=e.unit_index,e.source,e.target,e.carried
        events.append([j,e.kind,a,t,c])
        if e.kind=="cut" and j in last:
            v,u,b,idx=last[j]
            if (a,t)==(u,v) and b in g[u]:
                r.update(slide=idx,cut=len(events)-1,actor=j,u=u,b=b,v=v,units=h.units[:])
                break
        last.pop(j,None)
        for l,(v,u,b,idx) in list(last.items()):
            if b not in g.get(u,()) or v not in g.get(u,()):
                del last[l]
        if e.kind=="slide":
            last[j]=(a,t,c,len(events)-1)
    if "slide" in r:
        visits=set(i for i,t in enumerate(h.units) if t==u)
        arrivals=[]
        alive=True
        start=h.attempts
        while len(events)-1-r["cut"]<48 and u in g and any(g[t] for t in h.units):
            assert h.attempts-start<16384
            e=law.attempt_step(h,rng)
            if not e.changed:
                continue
            l,a,t,c=e.unit_index,e.source,e.target,e.carried
            events.append([l,e.kind,a,t,c])
            if l!=j and t==u and l not in visits:
                arrivals.append(dict(receiver=l,step=len(events)-1-r["cut"],inherit=alive and a==b))
                visits.add(l)
            alive &= b in g.get(u,())
        r.update(arrivals=arrivals)
    return dict(**r,events=events if "slide" in r else [],end=sha(compact(dump_state(h)).encode()))


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    d=Path(sys.argv[1])
    counts={}
    path=d/"UC5A_natural.jsonl.gz"
    with gzip.open(path,"xt") as f:
        for n in (32,64):
            c=Counter()
            for i in range(1024):
                r=observe(n,i)
                f.write(compact(r)+"\n")
                c["worlds"]+=1
                if "cut" in r:
                    c["qualified"]+=1
                    c["arrival"]+=bool(r["arrivals"])
                    c["inherit"]+=any(q["inherit"] for q in r["arrivals"])
            counts[n]=c
    verify={}
    for r in map(json.loads,gzip.open(path,"rt")):
        n=r["n"]
        if "cut" in r:
            assert r==observe(n,r["i"])
            j,u,b,v=r["actor"],r["u"],r["b"],r["v"]
            seq=r["events"]
            assert seq[r["slide"]]==[j,"slide",v,u,b] and seq[r["cut"]]==[j,"cut",u,v,None]
            assert all(t[0]!=j for t in seq[r["slide"]+1:r["cut"]])
            for a in r["arrivals"]:
                if a["inherit"]:
                    t=seq[r["cut"]+a["step"]]
                    assert t[0]==a["receiver"]!=j and t[2:4]==[b,u]
    print(counts)
    with (d/"UC5A_natural.json").open("x") as f:
        print(json.dumps(dict(counts=counts,code=sha(Path(__file__).read_bytes()),
                              paths=sha(path.read_bytes())),indent=2),file=f)
