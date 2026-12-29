"""Independent cuts, edge rewrites and visits, plus deterministic replay."""
from collections import Counter, defaultdict
import csv
import gzip
from itertools import combinations
import json
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from Tools.run_uc4y import ROOT, load, pair, run, test, REPS, ARMS, sha
from Tools.sample_uc4y import law, compact, one
from Tools.verify_uc4x import edge, connect


def verify_start(r,bases):
    assert compact(one(r["n"],r["i"],True))==compact(r)
    u,x=r["u"],r["x"]
    es=[set(law.edge_set(s)) for s in bases]
    for k,E in enumerate(es,1):
        assert connect(E,u,x)
        single=any(not connect(E-{e},u,x) for e in E)
        assert single==(k==1)
        if k==2:
            assert any(not connect(E-{a,b},u,x) for a,b in combinations(sorted(E),2))
    return (any(not connect({e for e in es[1] if v not in e},u,x)
                for v in set(bases[1].adjacency)-{x,u}))


def audit(r,s,phases):
    u,x=r["u"],r["x"]
    ends={u,x}
    E=set(law.edge_set(s))
    H=s.units[:]
    N=set(s.adjacency)
    y=s.next_node_id
    lost={edge(u,r["v"])}
    strict=forced=True
    actors=set()
    totals=Counter()
    assert 1<=len(phases)<=3
    for k,z in enumerate(phases,1):
        histories=[[v] for v in H]
        stop=None if connect(E,u,x) else "split"
        assert len(z["events"])<=48 and len(z["events"])<=z["attempts"]<=16385
        for i,kind,v,t,c in z["events"]:
            assert not stop and H[i]==v
            if kind=="bud":
                assert y==t and y not in N and edge(v,c) in E
                N.add(y)
                y+=1
                E.update([edge(v,t),edge(c,t)])
            else:
                assert edge(v,t) in E
                if kind=="slide":
                    assert t!=c and edge(t,c) not in E
                    E.remove(edge(v,c))
                    E.add(edge(t,c))
                elif kind=="cut":
                    E.remove(edge(v,t))
                else:
                    assert kind=="collapse" and H.count(v)==1 and edge(t,c) in E
                    assert {e for e in E if v in e}=={edge(v,t),edge(v,c)}
                    E.difference_update([edge(v,t),edge(v,c)])
                    N.remove(v)
            H[i]=t
            hist=histories[i]
            prev=[p for p,h in enumerate(hist) if h in ends]
            hist.append(t)
            strict=strict and not E&lost
            if not ends<=N:
                stop="endpoint"
            elif edge(x,u) in E:
                stop="direct"
            elif t in ends and prev and hist[prev[-1]]!=t:
                stop="hit"
                route=hist[prev[-1]:]
                assert len(route)>=3 and z["route"]==route and z["actor"]==i and z["strict"]==strict
                actors.add(i)
                totals[f"hit{k}"]+=1
                totals[f"same{k}"]+=int(len(actors)==1)
                totals[f"strict{k}"]+=int(strict)
                totals[f"forced{k}"]+=int(forced)
                totals[f"new{k}"]+=int(max(route)>=s.next_node_id)
                totals[f"intact{k}"]+=int(all(edge(a,b) in E for a,b in zip(route,route[1:])))
                if k<3:
                    q=edge(v,t)
                    assert z["forced"]==(q in E)
                    if q in E:
                        E.remove(q)
                        H[i]=v
                        totals[f"cut{k}"]+=1
                    else:
                        forced=False
                    lost.add(q)
                    assert z["contact"]==connect(E,u,x)
                    totals[f"contact{k}"]+=int(z["contact"])
            elif kind=="cut" and not connect(E,u,x):
                stop="split"
        if not stop:
            if len(z["events"])==48:
                stop="limit"
            else:
                assert not any(set(e)&set(H) for e in E)
                stop="isolated"
        assert z["stop"]==stop and ((k<len(phases) or k==3) if stop=="hit" else k==len(phases))
        totals[f"{stop}_{k}"]+=1
    return totals


def verify(d):
    result=json.loads((d/"UC4Y_results.json").read_bytes())
    for root,key in ((ROOT,"sources"),(d,"files")):
        for file,value in result[key].items():
            assert sha((root/file).read_bytes())==value
    starts={}
    shared=[]
    for r in load(d):
        bases=pair(r)
        if verify_start(r,bases):
            shared.append(r["world"])
        starts[r["world"]]=(r,bases)
    counts=defaultdict(Counter)
    refs=defaultdict(Counter)
    seen=set()
    cached={}
    for row in map(json.loads,gzip.open(d/"UC4Y_paths.jsonl.gz","rt")):
        w,g,i=row["world"],row["goal"],row["i"]
        r,bases=starts[w]
        assert 0<=i<REPS and (w,g,i) not in seen and len(row["paths"])==2
        seen.add((w,g,i))
        for arm,s,path in zip(ARMS,bases,row["paths"]):
            if g is None:
                assert path==run(s,r,i)
                counts[w,arm].update(audit(r,s,path))
            else:
                key=(w,g,arm)
                if key not in cached:
                    assert path==run(s,r,i,g)
                    cached[key]=(path,audit(r,s,path))
                prev,c=cached[key]
                assert prev==path
                for k in (1,2,3):
                    assert c[f"hit{k}"]==int(k<=g)
                    refs[str(g)][arm+str(k)]+=c[f"hit{k}"]
    assert len(seen)==len(starts)*5*REPS and result["references"]==refs
    rows=list(csv.DictReader((d/"UC4Y_worlds.csv").open()))
    assert set(starts)=={r["world"] for r in rows} and len(rows)==len(starts)
    for row in rows:
        w=row["world"]
        for key,val in row.items():
            if key=="world":
                continue
            arm,_,name=key.partition("_")
            assert int(val)==(counts[w,arm][name] if name else starts[w][0][key])
    details={a:sum((counts[w,a] for w in starts),Counter()) for a in ARMS}
    for key,v in result["totals"].items():
        arm,name=key.split("_",1)
        assert v==details[arm][name]
    for k in ("hit2","hit3"):
        rows=[dict(n=r["n"],block=r["block"],delta=(counts[w,"two"][k]-counts[w,"one"][k])/REPS)
              for w,(r,_) in starts.items()]
        assert test(rows)==result["tests"][k]
    return dict(verified=True,pairs=len(seen),shared_node=shared,details=details,
                code=sha(Path(__file__).read_bytes()),results=sha((d/"UC4Y_results.json").read_bytes()))


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    print(json.dumps(verify(Path(sys.argv[1])),indent=2,sort_keys=True))
