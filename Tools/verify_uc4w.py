"""Independent UC4W tally from time series, observations and pinned files."""
from collections import Counter,defaultdict
from pathlib import Path
import csv
import json
import gzip
import hashlib
import math
import random
import subprocess
import sys

def recount(d,rep):
    PIN="256cb394579d0a7e37372b7597a3d716249a6d78" if rep else "1543c25aa0417fefc2645f057b48e7ee55dcb9aa"
    prefix="UC4W_rep_" if rep and (d/"UC4W_rep_results.json").exists() else "UC4W_"
    def src(f):
        return d/(prefix+f[5:])
    result=json.loads((src("UC4W_results.json")).read_bytes())
    for f,h in result["sources"].items():
        assert hashlib.sha256(subprocess.check_output(["git","show",PIN+":"+f])).hexdigest()==h
    for f,h in result["evidence"].items():
        assert hashlib.sha256(src(f).read_bytes()).hexdigest()==h
    meta=json.loads((src("UC4W_cases.json")).read_bytes())
    worlds={(r["world"],r["kind"]):r for r in csv.DictReader((src("UC4W_worlds.csv")).open())}
    starts=[r for b in (0,1) for r in map(json.loads,src(f"UC4W_{b}_starts.jsonl").open())]
    assert len(starts)==len({r["seed"] for r in starts})==(12800 if rep else 8192)
    assert {r["world"] for r in starts if "chosen" in r}==meta.keys()
    assert worlds.keys()=={(w,k) for w,v in meta.items() for k in ("R","S") if k in v}
    seen=set()
    subset=defaultdict(set)
    obs=defaultdict(Counter)
    refs=Counter()
    combos=Counter()
    examples={}
    for w,v in meta.items():
        if "R" in v:
            assert v["before"][1]==3 and v["R"]["after"] in (0,1,2)
            if v["R"]["match"]:
                subset["matched"].add(w)
            if v["before"][0] and v["R"]["after"]==0:
                subset["both"].add(w)
            subset["score"+str(int(bool(v["R"]["after"])))].add(w)
        for h,b,c,l,t in v["triples"]:
            combos[str(l)+str(t)]+=1
        if "S" in v:
            assert [*v["S"],0,0] in v["triples"]
    for r in map(json.loads,gzip.open(src("UC4W_paths.jsonl.gz"))):
        w,k,m,i=(r[l] for l in ("world","kind","mode","i"))
        sig=(w,k,m,i)
        assert sig not in seen and (w,k) in worlds and i in range(32) and m in ("free","null","positive")
        seen.add(sig)
        target=3 if k=="R" else 1
        paths=r["paths"]
        common=min(sum(a>=0 for a in p["seq"][:12]) for p in paths)
        center=0
        for l,t in zip(*(p["center"][:12] for p in paths)):
            if not(l and t):
                break
            center+=1
        for arm,p in zip(("undo","swap"),paths):
            v=p["seq"]
            assert 1<=len(v)<=14 and -1 not in v[:-1]
            hit=target in v[:12]
            time=v.index(target)+1 if hit else 0
            assert time==p["first"]
            if m!="free":
                assert hit==(m=="positive")
                refs[k+"_"+m+"_"+arm]+=int(hit)
                continue
            counts=obs[w,k]
            prefix=arm+"_"
            counts[prefix+"hit"]+=hit
            counts[prefix+"hold"]+=bool(hit and v[time-1:time+2]==[target]*3)
            counts[prefix+"joint"]+=bool(hit and time<=common)
            counts[prefix+"center"]+=bool(hit and time<=center)
            counts[prefix+"lost"]+=int(not hit and -1 in v[:12])
            counts[prefix+"time"]+=sum(y>=0 for y in v[:12])
            counts[prefix+"on12"]+=int(len(v)>=12 and v[11]==target)
            if hit:
                for field in ("d","rejoined") if k=="R" else ("without","occupied"):
                    counts[prefix+field]+=p["detail"][field]
                counts[prefix+"by_"+p["detail"]["event"][1]]+=1
                if time>=2 and v[time-1:time+2]==[target]*3 and (k=="S" or not p["detail"]["rejoined"]):
                    examples.setdefault(k+"_"+arm,dict(world=w,rep=i,observation=p))
    assert len(seen)==len(worlds)*96==result["rows"]
    out={}
    for k in ("R","S"):
        group=[w for w,m in worlds if m==k]
        for arm in ("swap","undo"):
            for label in ("positive","null"):
                value=refs[k+"_"+label+"_"+arm]
                assert value==result["references"][k][label+"_"+arm]==len(group)*32*(label=="positive")
        total=Counter()
        gs=[[] for _ in range(4)]
        for w in group:
            c=obs[w,k]
            for label,v in worlds[w,k].items():
                if "_" in label and v:
                    assert c[label]==float(v)*32
            delta=(c["swap_hit"]-c["undo_hit"])/32
            assert float(worlds[w,k]["delta"])==delta
            gs[2*meta[w]["block"]+int(meta[w]["n"]==64)].append(delta)
            total.update(c)
        for label,v in result["means"][k].items():
            assert abs(total[label]/(32*len(group))-v)<1e-12
        values=sum(gs,[])
        n=len(values)
        rng=random.Random(29122641)
        dist=sorted(sum(g[int(len(g)*rng.random())] for g in gs for _ in g)/n for _ in range(20000))
        low,high=dist[249],dist[19749]
        a,b=sum(x>0 for x in values),sum(x<0 for x in values)
        prob=min(1,2*sum(math.comb(a+b,i) for i in range(max(a,b),a+b+1))/2**(a+b))
        blocks=[gs[0]+gs[1],gs[2]+gs[3]]
        sufficient=n>=60 and min(map(len,blocks))>=20 and min(len(gs[i])+len(gs[i+2]) for i in (0,1))>=15
        test=result["tests"][k]
        verdict="insufficient" if not sufficient else (
            "gain" if a>b and prob<=.025 and low>0 and min(map(sum,blocks))>0 else
            "loss" if a<b and prob<=.025 and high<0 and max(map(sum,blocks))<0 else "unresolved")
        assert test["verdict"]==verdict and test["signs"]==[a,n-a-b,b] and test["p"]==prob
        assert [low,high]==test["interval"] and sum(values)/n==test["diff"]
        sub={}
        labels={f"block{i}":[w for w in group if meta[w]["block"]==i] for i in (0,1)}
        if k=="R":
            labels.update(subset)
        for name,ws in labels.items():
            sub[name]=dict(worlds=len(ws),hits=[sum(obs[w,k][arm+"_hit"] for w in ws) for arm in ("swap","undo")])
        out[k]=dict(worlds=n,counts=total,subgroups=sub,verdict=verdict)
    return dict(verified=True,pin=PIN,results=out,rows=len(seen),references=refs,initial_neighbors=combos,
                with_neighbors=sum(bool(v["triples"]) for v in meta.values()),examples=examples)


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Use assertions")
    print(json.dumps(recount(Path(sys.argv[1]),sys.argv[2:]==["rep"]),sort_keys=True,indent=2))
