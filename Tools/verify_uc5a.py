"""Reconstruct accepted changes without the walker implementation. Also rerun all draws."""
from collections import Counter,defaultdict
import csv
import gzip
import json
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from Tools.run_uc5a import ROOT, SEEDS, ARMS, MODES, REPS, decisions, load, pair, follow, sha, compact
from Tools.sample_uc5a import law, one, capacity
from Tools.verify_uc4x import edge


def recount(r,arm,h,z):
    u,v,k,B,A=(r[x] for x in ("u","v",arm,"receiver","actor"))
    E=set(law.edge_set(h))
    N=set(h.adjacency)
    H=h.units[:]
    y=h.next_node_id
    e=edge(k,u)
    assert E==({tuple(sorted(t)) for t in r["state"]["edges"]}-{edge(v,u),edge(v,k)})|{e}
    assert H==r["state"]["units"] and A!=B and H[B]==r["x"]
    hist=[E.copy()]
    events=z["events"]
    assert len(events)<=48 and len(events)<=z["attempts"]<=16384
    for i,kind,a,t,c in events:
        assert u in N and H[B]!=u and H[i]==a
        if kind=="bud":
            assert t==y and t not in N and edge(a,c) in E
            N.add(t)
            y+=1
            E.update([edge(a,t),edge(c,t)])
        else:
            assert edge(a,t) in E
            if kind=="slide":
                assert edge(t,c) not in E and t!=c
                E.remove(edge(a,c))
                E.add(edge(t,c))
            elif kind=="cut":
                E.remove(edge(a,t))
            else:
                assert kind=="collapse" and H.count(a)==1 and edge(t,c) in E
                assert {q for q in E if a in q}=={edge(a,t),edge(a,c)}
                E.difference_update([edge(a,t),edge(a,c)])
                N.remove(a)
        H[i]=t
        hist.append(E.copy())
    hit=H[B]==u
    stop="hit" if hit else "limit" if len(events)==48 else "gone" if u not in N else "isolated"
    if stop=="isolated":
        assert all(not set(p)&set(H) for p in E)
    assert stop==z["stop"]
    via=hit and events[-1][2]==k
    old=all(e in g for g in hist[:-1])
    m=dict(hit=hit,inherit=via and old,restored=via and not old,
           no_repair=hit and all(edge(u,v) not in g for g in hist),
           no_actor=hit and all(t[0]!=A for t in events),
           within12=hit and len(events)<=12,within24=hit and len(events)<=24)
    assert m==z["metrics"]
    return {k:int(v) for k,v in m.items()}


def verify(d,s):
    prefix=f"UC5A_{s}_"
    result=d/(prefix+"results.json")
    res=json.loads(result.read_bytes())
    for root,key in ((ROOT,"sources"),(d,"files")):
        for file,hash0 in res[key].items():
            assert sha((root/file).read_bytes())==hash0
    cases={}
    for r in load(d,s):
        assert compact(one(r["n"],r["i"],SEEDS[s][r["kind"]],r["kind"],True))==compact(r)
        cases[r["world"]]=(r,pair(r))
    assert len(cases)==res["worlds"]
    seen=set()
    totals=defaultdict(Counter)
    refs=defaultdict(Counter)
    cached={}
    for row in map(json.loads,gzip.open(d/(prefix+"paths.jsonl.gz"),"rt")):
        w,m,i=row["world"],row["mode"],row["i"]
        r,bases=cases[w]
        assert m in MODES and 0<=i<REPS and (w,m,i) not in seen and len(row["paths"])==2
        seen.add((w,m,i))
        for arm,h,z in zip(ARMS,bases,row["paths"]):
            if m=="free":
                assert z==follow(r,arm,h,i,m)
                obs=recount(r,arm,h,z)
                totals[w].update({arm+"_"+name:v for name,v in obs.items()})
            else:
                key=(w,arm,m)
                if key not in cached:
                    assert z==follow(r,arm,h,i,m)
                    cached[key]=(z,recount(r,arm,h,z))
                stored,obs=cached[key]
                assert stored==z and obs["hit"]==int(m=="positive")
                refs[m][r["kind"]+"_"+arm]+=obs["hit"]
    assert len(seen)==len(cases)*REPS*3 and refs==res["references"]
    rows=[]
    for w,(r,bases) in cases.items():
        a,b=[capacity(h.adjacency,r["x"],r["u"]) for h in bases]
        rows.append(dict(world=w,kind=r["kind"],n=r["n"],block=r["block"],
                         equal=int(r["equal_degree"]),cap_b=a,cap_c=b,**totals[w]))
    assert [{k:str(v) for k,v in r.items()} for r in rows]==list(csv.DictReader((d/(prefix+"worlds.csv")).open()))
    assert decisions(rows)==res["tests"]
    return dict(verified=True,pairs=len(seen),free_pairs=res["per_arm"],worlds=len(cases),
                code=sha(Path(__file__).read_bytes()),results=sha(result.read_bytes()))


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    d=Path(sys.argv[1])
    for s in SEEDS:
        info=verify(d,s)
        with (d/f"UC5A_{s}_audit.json").open("x") as f:
            print(json.dumps(info,indent=2,sort_keys=True),file=f)
        print(s,info,flush=True)
