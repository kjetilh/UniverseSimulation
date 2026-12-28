"""Recount both UC4S samples and group the paired outcomes by attachment type."""
import csv
import gzip
from collections import Counter, defaultdict
from pathlib import Path
import hashlib
import json
import math
import random
import sys


def check(d,early):
    stem = "UC4S_early" if early else "UC4S"
    name = stem+(".json" if early else "_results.json")
    meta = json.loads((d/name).read_text())
    for key,base in (("sources",Path.cwd()),("evidence",d)):
        for f,h in meta[key].items():
            assert hashlib.sha256((base/f).read_bytes()).hexdigest()==h
    starts = {r["world"]:r for r in map(json.loads,(d/(stem+"_starts.jsonl")).read_text().splitlines())}
    worlds = {r["world"]:r for r in csv.DictReader((d/(stem+"_worlds.csv")).open())}
    assert len(starts)==meta["screened"] and len(worlds)==meta["pairs"]
    rows,world_totals,counts = set(),defaultdict(Counter),defaultdict(Counter)
    with gzip.open(d/(stem+"_paths.csv.gz"),"rt") as f:
        for r in csv.DictReader(f):
            arm,w,mode = r["arm"],r["world"],r["mode"]
            test = "" if early else r["test"]
            idx = (arm,w,mode,test,r["rep"])
            assert idx not in rows
            rows.add(idx)
            vals = {arm+"_"+k:int(v) for k,v in r.items() if k not in
                    "world test arm mode rep seed ticks attempts trace loss_tick".split()}
            vals[arm+"_paths"]=1
            counts[mode if early else test+"/"+mode].update(vals)
            if mode=="natural":
                world_totals[w].update({(test+"_" if test else "")+k:v for k,v in vals.items()})
            if early:
                survival = [int(r["t"+str(t)]) for t in (0,1,3,6,12,24)]
                assert survival==sorted(survival,reverse=True)
                if mode!="natural":
                    assert survival==[int(mode=="positive")]*6
    assert counts==meta["counts"] and len(rows)==(48 if early else 96)*len(worlds)
    groups = defaultdict(Counter)
    for w,r in worlds.items():
        assert all(int(r[k])==v for k,v in world_totals[w].items())
        s = starts[w]
        degree = Counter(v for e in s["state"]["edges"] for v in e)
        leaf = degree[s["a"]]==1 and degree[s["b"]]>1
        assert not early or leaf
        for name in ("all",r["n"],"leaf" if leaf else "other"):
            c = groups[name]
            c["worlds"]+=1
            c.update(world_totals[w])
            pair = [int(r[("" if early else "fixed_")+arm+("_t0" if early else "_immediate")])//8
                    for arm in ("swap","undo")]
            c["immediate_"+str(pair[0])+str(pair[1])]+=1
            if early:
                assert r["swap_t0"] in ("0","8") and r["undo_t0"] in ("0","8")
    if early:
        for t in ("t0","t6"):
            out=meta["tests"][t]
            groups_n=[[int(r["swap_"+t])-int(r["undo_"+t]) for r in worlds.values() if r["n"]==n]
                      for n in ("32","64")]
            vs=sum(groups_n,[])
            if min(map(len,groups_n))<40 or len(vs)<150:
                assert out==dict(verdict="insufficient")
                continue
            pos,neg=sum(x>0 for x in vs),sum(x<0 for x in vs)
            prob=sum(math.comb(pos+neg,i) for i in range(neg+1))/2**(pos+neg)
            den=8*len(vs)
            rng=random.Random(28122653)
            dist=sorted(sum(g[int(rng.random()*len(g))] for g in groups_n for _ in g)/den for _ in range(20000))
            assert out==dict(difference=sum(vs)/den,p=prob,interval=[dist[499],dist[19499]],
                             signs=[pos,vs.count(0),neg],
                             verdict="supported" if dist[499]>0 and prob<=.025 else "not_demonstrated")
    return dict(rows=len(rows),verified=True,groups=groups)


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    print(json.dumps({k:check(Path(sys.argv[1]),k=="early") for k in ("main","early")},indent=2,sort_keys=True))
