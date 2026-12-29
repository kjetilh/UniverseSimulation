"""Calibrate and measure UC4Z on the registered pairs."""
import csv
import gzip
import json
from collections import Counter
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from Tools.sample_uc4z import ROOT, sha, compact
from Tools.uc4y_walk import run as follow, metrics, REPS
from Tools.sample_uc4z import restore, branch, profile, component, capacity
from Tools.uc4w_stats import test

ARMS=("shared","separate")


def run(h,r,i,goal=None):
    return follow(h,dict(r,world="UC4Z/"+r["world"]),i,goal)


def pair(r):
    p=restore(r["state"])
    j,u,v,x=(r[k] for k in ("actor","u","v","x"))
    a,b=(branch(p,j,u,r[k]) for k in ARMS)
    assert a.units==b.units and profile(a)==profile(b)
    assert {k:len(t) for k,t in a.adjacency.items()}=={k:len(t) for k,t in b.adjacency.items()}
    w,=a.adjacency[u]&a.adjacency[x]
    for h in (a,b):
        g=h.adjacency
        assert g[u]&g[x]=={w} and not {x,v}&g[u] and v in g[x] and h.units[j]==v
        assert capacity(g,u,x)==2 and len(component(g,u))==len(g)
        assert (x in component({k:t-{w} for k,t in g.items() if k!=w},u))==(h is b)
    return a,b


def load(d):
    rows=[]
    seen=set()
    for r in map(json.loads,gzip.open(d/"UC4Z_starts.jsonl.gz","rt")):
        n,i=r["n"],r["i"]
        assert n in (32,64) and 0<=i<8192 and r["block"]==i//4096
        assert r["world"]==f"z{n}-{i:04d}" and r["world"] not in seen
        assert r["seed"]==309070000000+100000*n+i
        seen.add(r["world"])
        if "state" in r:
            rows.append(r)
    assert len(seen)==16384 and rows
    return rows


def main(d):
    cases=[(r,pair(r)) for r in load(d)]
    refs={}
    rows=[]
    n=len(cases)*REPS
    with gzip.open(d/"UC4Z_paths.jsonl.gz","xt") as f:
        def emit(r,goal,i,paths):
            f.write(compact(dict(world=r["world"],goal=goal,i=i,paths=paths))+"\n")
        for goal in range(4):
            counts=Counter()
            for r,bases in cases:
                paths=[run(s,r,0,goal) for s in bases]
                for i in range(REPS):
                    emit(r,goal,i,paths)
                    for arm,path in zip(ARMS,paths):
                        m=metrics(path)
                        for k in range(1,4):
                            assert m[f"hit{k}"]==m[f"forced{k}"]==m[f"strict{k}"]==int(k<=goal)
                            counts[f"{arm}{k}"]+=m[f"hit{k}"]
            refs[goal]=counts
        for k in (2,3):
            for a,b in [(0,3),(3,0),(3,3)]:
                assert refs[a][f"separate{k}"]-refs[b][f"shared{k}"]==n*((a>b)-(a<b))
        print("References",refs,flush=True)
        for r,bases in cases:
            c=Counter()
            for i in range(REPS):
                paths=[run(s,r,i) for s in bases]
                emit(r,None,i,paths)
                for arm,path in zip(ARMS,paths):
                    c.update({arm+"_"+k:v for k,v in metrics(path).items()})
            rows.append(dict(world=r["world"],n=r["n"],block=r["block"],**c))
    with (d/"UC4Z_worlds.csv").open("x",newline="") as f:
        wr=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n")
        wr.writeheader()
        wr.writerows(rows)
    gates={k:test([dict(row,delta=(row["separate_"+k]-row["shared_"+k])/REPS) for row in rows])
           for k in ("hit2","hit3")}
    totals={key:sum(row[key] for row in rows) for key in c}
    src=[Path(p.__file__) for key,p in list(sys.modules.items())
         if key.startswith("Tools.") and getattr(p,"__file__",None)]
    src+=[Path(__file__).resolve()]+[ROOT/f"Documentation/Program/UC4Z_{k}.md" for k in ("sampling","protocol")]
    out=dict(worlds=len(rows),per_arm=n,tests=gates,totals=totals,references=refs,
             sources={str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in src},
             files={p.name:sha(p.read_bytes()) for p in d.glob("UC4Z_*")})
    (d/"UC4Z_results.json").write_text(json.dumps(out,indent=2,sort_keys=True)+"\n")
    print(gates,totals,flush=True)


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    main(Path(sys.argv[1]))
