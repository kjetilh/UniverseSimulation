"""Independent data check for UC4T local policy, including action and denominator."""
from collections import Counter,defaultdict
from pathlib import Path
import csv
import gzip
import hashlib
import json
import math
import random
import sys


def check(d):
    m=json.loads((d/"UC4T_dir.json").read_text())
    for key,base in (("sources",Path.cwd()),("evidence",d)):
        for f,h in m[key].items():
            assert hashlib.sha256((base/f).read_bytes()).hexdigest()==h
    starts={r["world"]:r for r in map(json.loads,(d/"UC4T_dir_starts.jsonl").read_text().splitlines())}
    assert len(starts)==2048
    seen,totals=set(),defaultdict(Counter)
    for r in csv.DictReader(gzip.open(d/"UC4T_dir_paths.csv.gz","rt")):
        w,mode,side,arm,i = (r[k] for k in ("world","mode","side","arm","rep"))
        key=(w,mode,side,arm,i)
        assert key not in seen and 0<=int(i)<8 and side in ("u","x") and arm in ("swap","undo")
        seen.add(key)
        for k in ("t0","t6","t12","traffic"):
            if mode=="natural":
                totals[w][side+"_"+arm+"_"+k]+=int(r[k])
            else:
                assert mode in ("null","positive") and int(r[k])==int(mode=="positive")
    rows=list(csv.DictReader((d/"UC4T_dir_worlds.csv").open()))
    assert len(rows)==len(totals)==m["pairs"] and len(seen)==96*len(rows)
    hist,counts,by_size=defaultdict(Counter),defaultdict(Counter),defaultdict(Counter)
    ds = defaultdict(lambda:defaultdict(list))
    for row in rows:
        w=row["world"]
        raw=totals.pop(w)
        s=starts[w]
        assert all(int(row[k])==v for k,v in raw.items())
        deg=Counter(v for edge in s["state"]["edges"] for v in edge)
        du,dx=deg[s["u"]]+1,deg[s["x"]]-1
        assert du==int(row["du"]) and dx==int(row["dx"])
        g="lt" if du<dx else "gt" if du>dx else "eq"
        hist[g]["n"]+=1
        action="swap" if g=="lt" else "undo"
        for k in ("t0","t6","t12","traffic"):
            results={}
            for arm in ("swap","undo"):
                results[arm]=raw["u_"+arm+"_"+k]+raw["x_"+arm+"_"+k]
                counts[arm][k]+=results[arm]
            counts["rule"][k]+=results[action]
            if k=="t0":
                for arm in ("undo","swap"):
                    ds[arm][s["n"]].append(results[action]-results[arm])
                    by_size[s["n"]][arm]+=results[arm]//8
                by_size[s["n"]]["rule"]+=results[action]//8
                by_size[s["n"]]["worlds"]+=1
                delta=results["swap"]-results["undo"]
                hist[g]["gain" if delta>0 else "loss" if delta<0 else "tie"]+=1
    assert counts==m["counts"] and not totals
    enough=len(rows)>=240 and min(hist["lt"]["n"],hist["gt"]["n"],by_size[32]["worlds"],by_size[64]["worlds"])>=60
    for arm,test in m["tests"].items():
        if not enough:
            assert test["verdict"]=="insufficient"
            continue
        groups=[ds[arm][n] for n in (32,64)]
        flat=sum(groups,[])
        pos,neg=sum(v>0 for v in flat),sum(v<0 for v in flat)
        prob=min(1,2*sum(math.comb(pos+neg,i) for i in range(max(pos,neg),pos+neg+1))/2**(pos+neg))
        den=16*len(rows)
        rng=random.Random(28122654)
        boot=sorted(sum(g[int(len(g)*rng.random())] for g in groups for _ in g)/den for _ in range(20000))
        assert [pos,flat.count(0),neg]==test["signs"] and prob==test["p"]
        assert sum(flat)/den==test["difference"] and test["interval"]==[boot[249],boot[19749]]
        assert test["verdict"]==("gain" if boot[249]>0 and pos>neg and prob<=.025 else
                                 "loss" if boot[19749]<0 and pos<neg and prob<=.025 else "unresolved")
    return dict(rows=len(seen),verified=True,by_size=by_size,by_degree=hist,counts=counts)


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    print(json.dumps(check(Path(sys.argv[1])),sort_keys=True,indent=2))
