"""Paired recipient trials and calibrated decision statistics."""
from collections import Counter
import csv
import gzip
import json
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from Tools.sample_uc5a import (ROOT, keys, stream, law, SEEDS, SIZES, compact, sha,
                              restore, branch, component, profile, capacity)
from Tools.uc4w_stats import test

ARMS=("b","c")
REPS=32
MODES=("null","positive","free")


def pair(r):
    p=restore(r["state"])
    j,l,v,u,x,w,b,c=(r[t] for t in ("actor","receiver","v","u","x","w","b","c"))
    g=p.adjacency
    assert j!=l and (p.units[j],p.units[l])==(v,x)
    assert len({v,u,x,w,b,c})==6 and not {u,v}&g[x] and w in g[x]&g[u]
    assert b in g[x] and {b,c}<=g[v]-g[u]
    assert (c in g[x])==(r["kind"]=="degree")
    assert r["kind"]=="extra" or len(g[b])<len(g[c])
    assert (len(g[b])==len(g[c]))==r["equal_degree"]
    arms=[branch(p,j,u,k) for k in (b,c)]
    assert profile(arms[0])==profile(arms[1])
    for h,k in zip(arms,(b,c)):
        a=h.adjacency
        assert h.units==p.units and len(component(a,u))==len(g)
        assert k in a[u] and not {k,u}&a[v] and x not in a[u]
        assert a[x]==g[x] and a[x]&a[u]==g[x]&(g[u]|{k})
        assert all(len(a[t])==len(g[t])-2*int(t==v) for t in g)
    return arms


def load(d,s):
    rows=map(json.loads,gzip.open(d/f"UC5A_{s}_starts.jsonl.gz","rt"))
    for r,(n,i,seed,kind) in zip(rows,keys(s),strict=True):
        assert (r["n"],r["i"],r["seed"],r["kind"])==(n,i,seed+n*100000+i,kind)
        assert r["world"]==f"{seed}-{n}-{i:05d}" and r["block"]==i//(SIZES[kind]//2)
        if "state" in r:
            yield r


def follow(r,arm,base,i,mode):
    h=law.clone_state(base)
    j,l,v,u,x,w,k=(r[t] for t in ("actor","receiver","v","u","x","w",arm))
    g=h.adjacency
    rng=stream(r["world"],i)
    start=h.attempts
    events=[]
    alive=True
    repaired=again=False
    stop="limit"
    while len(events)<48:
        if u not in g:
            stop="gone"
            break
        if not any(g[t] for t in h.units):
            stop="isolated"
            break
        if h.attempts-start>=16384:
            raise RuntimeError("unresolved")
        if mode=="free":
            e=law.attempt_step(h,rng)
        elif mode=="positive":
            e=law.apply_event(h,l,"cut",u if events else w)
        elif mode=="null":
            e=(law.apply_event(h,j,"collapse",v) if len(events)%2 else
               law.apply_event(h,j,"bud",min(g[v])))
        else:
            raise ValueError(mode)
        if not e.changed:
            continue
        actor,a,t=e.unit_index,e.source,e.target
        events.append([actor,e.kind,a,t,e.carried])
        again |= actor==j
        repaired |= v in g.get(u,())
        if actor==l and t==u:
            stop="hit"
            break
        alive &= k in g.get(u,())
    hit=stop=="hit"
    m=dict(hit=hit,inherit=hit and alive and a==k,restored=hit and not alive and a==k,
           no_repair=hit and not repaired,no_actor=hit and not again,
           within12=hit and len(events)<=12,within24=hit and len(events)<=24)
    return dict(events=events,attempts=h.attempts-start,stop=stop,metrics={k:int(z) for k,z in m.items()})


def decisions(rows):
    return {kind:test([dict(r,delta=(r["b_hit"]-r["c_hit"])/REPS)
                       for r in rows if r["kind"]==kind]) for kind in SIZES}


def run(d,s):
    cases=[(r,pair(r)) for r in load(d,s)]
    prefix=f"UC5A_{s}_"
    rows=[]
    refs={}
    with gzip.open(d/(prefix+"paths.jsonl.gz"),"xt") as f:
        def emit(r,i,mode,paths):
            f.write(compact(dict(world=r["world"],i=i,mode=mode,paths=paths))+"\n")
        for mode in MODES[:2]:
            counts=Counter()
            for r,bases in cases:
                paths=[follow(r,a,h,0,mode) for a,h in zip(ARMS,bases)]
                for i in range(REPS):
                    emit(r,i,mode,paths)
                    for a,t in zip(ARMS,paths):
                        m=t["metrics"]
                        assert m["hit"]==int(mode=="positive") and not m["inherit"]
                        counts[r["kind"]+"_"+a]+=m["hit"]
            refs[mode]=counts
        for kind in SIZES:
            n=sum(r["kind"]==kind for r,_ in cases)*REPS
            assert n>0
            for ia,a in enumerate(MODES[:2]):
                for ib,b in enumerate(MODES[:2]):
                    assert refs[a][kind+"_b"]-refs[b][kind+"_c"]==n*(ia-ib)
        print(s,refs,flush=True)
        for r,bases in cases:
            c=Counter()
            for i in range(REPS):
                paths=[follow(r,a,h,i,"free") for a,h in zip(ARMS,bases)]
                emit(r,i,"free",paths)
                for a,t in zip(ARMS,paths):
                    c.update({a+"_"+k:m for k,m in t["metrics"].items()})
            caps=[capacity(h.adjacency,r["x"],r["u"]) for h in bases]
            rows.append(dict(world=r["world"],kind=r["kind"],n=r["n"],block=r["block"],
                             equal=int(r["equal_degree"]),cap_b=caps[0],cap_c=caps[1],**c))
    with (d/(prefix+"worlds.csv")).open("x",newline="") as f:
        wr=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n")
        wr.writeheader()
        wr.writerows(rows)
    tests=decisions(rows)
    src=[Path(p.__file__) for key,p in list(sys.modules.items())
         if key.startswith("Tools.") and getattr(p,"__file__",None)]
    src+=[Path(__file__).resolve()]+[ROOT/f"Documentation/Program/UC5A_{k}.md" for k in ("sampling","protocol")]
    out=dict(worlds=len(rows),per_arm=len(rows)*REPS,tests=tests,references=refs,
             sources={str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in src},
             files={p.name:sha(p.read_bytes()) for p in d.glob(prefix+"*")})
    (d/(prefix+"results.json")).write_text(json.dumps(out,indent=2,sort_keys=True)+"\n")
    print(s,tests,flush=True)


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    for sample in SEEDS:
        run(Path(sys.argv[1]),sample)
