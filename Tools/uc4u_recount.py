"""Independent UC4U aggregation from raw choices, paired paths and frozen code."""
from collections import Counter, defaultdict
import csv
import gzip
import hashlib
import json
import math
from pathlib import Path
import random
import subprocess
import sys

PINS=("b4103ecc17ca7d0342dafd2dfef768174508b2b1","23d9645cec35a14ef4bd2cad16e438209fe20552")
TIMES=(0,1,6,12,24)


def analyze(d,prefix,rev):
    meta=json.loads((d/(prefix+"results.json")).read_text())
    for f,h in meta["evidence"].items():
        assert hashlib.sha256((d/f).read_bytes()).hexdigest()==h
    for f,h in meta["sources"].items():
        assert hashlib.sha256(subprocess.check_output(["git","show",rev+":"+f])).hexdigest()==h
    choices={r["world"]:r for r in map(json.loads,(d/(prefix+"choices.jsonl")).read_text().splitlines())}
    trials=defaultdict(Counter)
    free=defaultdict(lambda:defaultdict(Counter))
    paired=defaultdict(lambda:defaultdict(list))
    seen=set()
    favored=set()
    for row in map(json.loads,gzip.open(d/(prefix+"paths.jsonl.gz"),"rt")):
        w,b,i,mode,kind=(row[k] for k in ("world","b","rep","mode","kind"))
        m=choices[w]
        f=b>=0 and m["scores"][str(b)]>m["scores"][str(m["A"])]
        assert f==row["fav"]
        key=w,i,mode,kind,b if kind=="pair" else None
        assert key not in seen and i in (range(-1,128) if kind=="choice" else range(16))
        seen.add(key)
        if mode!="natural":
            if kind=="choice":
                assert f==(mode=="positive" and m["F"]>0)
            else:
                assert (row["last"]>=12)==bool(row["pattern12"])==(mode=="positive")
            continue
        if kind=="pair":
            paired[w][b].append(row)
            continue
        label="free" if i>=0 else "original"
        trials[label].update(all=1,fav=int(f),matched_fav=int(f and b in m["matched"]),
                             undo=int(b==m["A"]),**{"return":int(b>=0)})
        if f and i>=0:
            favored.add(w)
        if b>=0 and m["F"]:
            for t in TIMES:
                free[label][w]["risk"+str(t)]+=int(row["last"]>=t)
                free[label][w]["fav"+str(t)]+=int(f and row["last"]>=t)
    assert len(seen)==meta["rows"]
    for label,c in trials.items():
        for key,n in c.items():
            assert n==meta["choices"][label][key]
    expected=[4*m["F"]/(m["Z"]*m["M"]) for m in choices.values()]
    risk={w:m for w,m in choices.items() if m["F"]}
    assert paired.keys()==risk.keys()
    groups=defaultdict(list)
    model=Counter()
    strict=defaultdict(list)
    detailed=defaultdict(Counter)
    csvrows={r["world"]:r for r in csv.DictReader((d/(prefix+"worlds.csv")).open())}
    for w,m in risk.items():
        opts=paired[w]
        assert set(opts)==set(map(int,m["scores"])) and all(len(v)==16 for v in opts.values())
        g=free["free"][w]
        for t in TIMES:
            assert int(csvrows[w]["free_risk"+str(t)])==g["risk"+str(t)]
            assert int(csvrows[w]["free_fav"+str(t)])==g["fav"+str(t)]
            for b,paths in opts.items():
                weight=sum(p["last"]>=t for p in paths)/(4*m["Z"]*m["M"])
                model["risk"+str(t)]+=weight
                if b in m["fav"]:
                    model["fav"+str(t)]+=weight
        diffs=[]
        for k in ("core12","pattern12"):
            def hits(c,b):
                return sum(int(r["last"]>=12 if k=="core12" else b in r["pattern12"]) for r in opts[c])
            values=[hits(b,b)-hits(m["A"],b) for b in m["fav"]]
            diff=sum(values)/(16*m["F"])
            assert abs(float(csvrows[w][k])-diff)<1e-12
            diffs.append(diff)
            matched=[v for v,b in zip(values,m["fav"]) if b in m["matched"]]
            if matched:
                strict[k].append(sum(matched)/(16*len(matched)))
        groups[m["n"]].append((diffs[0],diffs[1],g["fav0"],g["risk0"],g["fav12"],g["risk12"]))
        detailed[m["n"]].update(g)
    for k,v in model.items():
        assert abs(v-meta["weighted"][k])<1e-9
    rng=random.Random(28122655)
    draws=[[],[],[]]
    gs=[groups[32],groups[64]]
    for _ in range(20000):
        sample=[g[int(len(g)*rng.random())] for g in gs for _ in g]
        a,b,c,e,f,h=map(sum,zip(*sample))
        draws[0].append(a/len(sample))
        draws[1].append(b/len(sample))
        if e and h:
            draws[2].append(f/h-c/e)
    assert all(len(v)==20000 for v in draws)
    bounds=[]
    for dist in draws:
        dist.sort()
        bounds.append([dist[249],dist[19749]])
    for j,k in enumerate(("core12","pattern12")):
        vs=[r[j] for g in gs for r in g]
        pos,neg=sum(v>0 for v in vs),sum(v<0 for v in vs)
        p=min(1,2*sum(math.comb(pos+neg,i) for i in range(max(pos,neg),pos+neg+1))/2**(pos+neg))
        test=meta["tests"][k]
        if len(vs)<80 or min(map(len,gs))<20:
            assert test["verdict"]=="insufficient"
            continue
        assert [pos,vs.count(0),neg]==test["signs"] and p==test["p"]
        assert abs(test["difference"]-sum(vs)/len(vs))<1e-12
        assert all(abs(v-q)<1e-12 for v,q in zip(bounds[j],test["interval"]))
        lo,hi=bounds[j]
        assert test["verdict"]==("gain" if p<=.025 and pos>neg and lo>0 else
                                  "loss" if p<=.025 and neg>pos and hi<0 else "unresolved")
    g=sum(detailed.values(),Counter())
    for k,v in g.items():
        assert v==meta["choices"]["free"][k]
    free_delta=g["fav12"]/g["risk12"]-g["fav0"]/g["risk0"]
    model_delta=model["fav12"]/model["risk12"]-model["fav0"]/model["risk0"]
    ok=bool(favored and free_delta>0 and model_delta>0 and meta["tests"]["core12"]["verdict"]=="gain")
    assert ok==meta["selection"] and meta["pattern_selection"]==(ok and meta["tests"]["pattern12"]["verdict"]=="gain")
    return dict(verified=True,revision=rev,rows=len(seen),worlds_with_free_favorable=len(favored),
                expected_zero_original=math.prod(1-p for p in expected),
                matched_worlds=len(strict["core12"]),matched_contrasts={k:sum(v)/len(v) for k,v in strict.items()},
                free_by_size=detailed,free_change=free_delta,free_change_ci=bounds[2],
                model_change=model_delta,composition={t:[g["fav"+str(t)]/g["risk"+str(t)],
                    model["fav"+str(t)]/model["risk"+str(t)]] for t in TIMES})


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    j=int(sys.argv[2])
    print(json.dumps(analyze(Path(sys.argv[1]),("UC4U_","UC4U_rep_")[j],PINS[j]),sort_keys=True,indent=2))
