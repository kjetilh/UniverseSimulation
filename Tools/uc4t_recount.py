"""Recompute the UC4T decision, pinned support and paired outcomes from raw rows."""
from collections import Counter, defaultdict
import csv
import gzip
import hashlib
import json
import math
from pathlib import Path
import random
import sys


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def features(r):
    # Count pins on each outside vertex. B and D have one regardless of choice.
    adj = {v:set() for v in r["state"]["nodes"]}
    for a,b in r["state"]["edges"]:
        adj[a].add(b)
        adj[b].add(a)
    u,x,a,b,d = (r[k] for k in "uxabd")
    rest = set(adj)-{u,x}
    degree = {v:len(adj[v])-int(v==d) for v in rest}
    todo = [v for v in rest if degree[v]<2]
    while todo:
        v=todo.pop()
        rest.remove(v)
        for z in adj[v]&rest:
            degree[z]-=1
            if degree[z]==1:
                todo.append(z)
    extra = rest-{a,b,d}
    return dict(support_b=int(b in rest),support_d=int(d in rest),
                extra_u=int(bool(adj[u]&extra)),extra_x=int(bool(adj[x]&extra)))


def recount(d):
    meta = json.loads((d/"UC4T_results.json").read_text())
    audit = json.loads((d/"UC4T_audit.json").read_text())
    assert audit["verified"] and audit["result_sha256"]==digest(d/"UC4T_results.json")
    for key,base in (("sources",Path.cwd()),("evidence",d)):
        for name,h in meta[key].items():
            assert digest(base/name)==h
    starts = {r["world"]:r for r in map(json.loads,(d/"UC4T_starts.jsonl").read_text().splitlines())}
    assert len(starts)==3072
    totals,world,seen = defaultdict(Counter),defaultdict(Counter),set()
    for r in csv.DictReader(gzip.open(d/"UC4T_paths.csv.gz","rt")):
        w,mode,side,arm = (r[k] for k in ("world","mode","side","arm"))
        idx=(w,mode,side,arm,r["rep"])
        assert idx not in seen
        seen.add(idx)
        v = {side+"_"+arm+"_"+k:int(r[k]) for k in ("t0","t6","t12","traffic")}
        assert int(r["traffic"])<=int(r["t12"])<=int(r["t6"])<=int(r["t0"])
        totals[mode].update(v)
        if mode=="natural":
            world[w].update(v)
    assert totals==meta["counts"] and len(seen)==audit["paths"]
    hist,labels = defaultdict(Counter),defaultdict(list)
    diffs = defaultdict(lambda:defaultdict(list))
    rows=list(csv.DictReader((d/"UC4T_worlds.csv").open()))
    assert len(rows)==len(world)==meta["pairs"]
    for r in rows:
        w = r["world"]
        v = world.pop(w)
        f = features(starts[w])
        assert all(int(r[k])==z for k,z in {**f,**v}.items())
        for t in ("t0","t6","t12","traffic"):
            a,b,c,e = (v[p+"_"+t] for p in ("u_swap","u_undo","x_swap","x_undo"))
            diffs[t][r["n"]].append(a+c-b-e)
            du,dx=a-b,c-e
            label = ("gain" if du+dx>0 else "loss" if du+dx<0 else
                     "transfer" if du else "same")
            hist[t][label]+=1
            if t=="t0":
                assert {a,b,c,e}<={0,8}
                hist["matrix"][f"{du//8},{dx//8}"]+=1
                hist["BD"+str(f["support_b"])+str(f["support_d"])][label]+=1
                hist["size"+r["n"]][label]+=1
                labels[label].append((len(starts[w]["state"]["nodes"]),w))
                hist["capacity"][f"{(b+e)//8}_to_{(a+c)//8}"]+=1
    assert not world and hist["matrix"]==Counter(audit["all"]["matrix"])
    for t,out in audit["tests"].items():
        if out["verdict"]=="insufficient":
            assert len(rows)<256 or min(map(len,diffs[t].values()))<80
            continue
        gs=[diffs[t][n] for n in ("32","64")]
        vs=sum(gs,[])
        pos,neg=sum(v>0 for v in vs),sum(v<0 for v in vs)
        p=min(1,2*sum(math.comb(pos+neg,i) for i in range(max(pos,neg),pos+neg+1))/2**(pos+neg))
        den=len(vs)*16
        rng=random.Random(28122654)
        dist=sorted(sum(g[int(rng.random()*len(g))] for g in gs for _ in g)/den for _ in range(20000))
        lo,hi=dist[249],dist[19749]
        assert [pos,vs.count(0),neg]==out["signs"] and p==out["p"] and sum(vs)/den==out["difference"]
        assert [lo,hi]==out["interval"] and (lo>-.02 and hi<.02)==out["within_margin"]
        assert out["verdict"]==("gain" if p<=.025 and pos>neg and lo>0 else
                                "loss" if p<=.025 and pos<neg and hi<0 else "unresolved")
    return dict(verified=True,rows=len(seen),summary=hist,
                examples={k:sorted(v)[:5] for k,v in labels.items()})


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    print(json.dumps(recount(Path(sys.argv[1])),sort_keys=True,indent=2))
