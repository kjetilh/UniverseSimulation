"""Recount UC4V world-level rates and exposure from per-start observations."""
from collections import Counter
import csv
import gzip
import hashlib
import json
import math
from pathlib import Path
import random
import subprocess
import sys

PIN="c64269bd0f0cd77e80b3bda7a8166ca469ff95bd"


def verify(d,n):
    name=f"UC4V_{n}_"
    result=json.loads((d/(name+"results.json")).read_bytes())
    for f,h in result["sources"].items():
        assert hashlib.sha256(subprocess.check_output(["git","show",PIN+":"+f])).hexdigest()==h
    for f,h in result["evidence"].items():
        assert hashlib.sha256((d/f).read_bytes()).hexdigest()==h
    starts=[json.loads(x) for x in (d/(name+"starts.jsonl")).read_bytes().splitlines()]
    assert len(starts)==5120 and len(set(i["seed"] for i in starts))==5120
    chosen={r["world"]:r for r in starts if "chosen" in r}
    worlds={r["world"]:r for r in csv.DictReader((d/(name+"worlds.csv")).open())}
    assert worlds.keys()==chosen.keys()
    pairs={w:{} for w in worlds}
    for p in map(json.loads,gzip.open(d/(name+"paths.jsonl.gz"))):
        ps=pairs[p["world"]]
        assert p["i"]==len(ps)
        ps[p["i"]]=p
    counts=Counter()
    values={32:[],64:[]}
    positive=0
    means=Counter()
    actual=[]
    refs=Counter()
    for w,ps in pairs.items():
        assert len(ps)==64
        r=chosen[w]
        diffs=[]
        world=worlds[w]
        a=[]
        ref=False
        for arm in ("undo","swap"):
            rows=[p[arm] for p in ps.values()]
            flat=[z for p in rows for z in p["q"]]
            joint=[z for p in ps.values() for z,_ in zip(p[arm]["q"],p["undo" if arm=="swap" else "swap"]["q"])]
            assert all(0< len(t["q"])<=24 for t in rows)
            assert all(len(z)==6 and z[4]==0 and 0<=z[2]<=z[3]+1e-14 for z in flat)
            ref|=any(z[3]>0 for z in joint)
            for k,window,den in (("rate",joint,len(joint)),("total",flat,64)):
                for idx,name_ref in ((3,"positive"),(4,"null")):
                    refs[k+"_"+arm+"_"+name_ref]+=math.fsum(z[idx] for z in window)/(den*len(pairs))
            total=math.fsum(z[2] for z in flat)
            common=math.fsum(z[2] for z in joint)
            stats=dict(rate=common/len(joint),total=total/64,life=len(flat)/64,
                       extra=(total-common)/64,joint=common/64,own=total/len(flat),
                       first=flat[0][2],pos_rate=math.fsum(z[3] for z in joint)/len(joint),
                       pos_total=math.fsum(z[3] for z in flat)/64)
            for k,v in stats.items():
                key=arm+"_"+k
                assert abs(float(world[key])-v)<1e-12
                means[key]+=v/len(pairs)
            a.append(stats)
            counts[arm+"_starts"]+=len(flat)
            counts[arm+"_common"]+=len(joint)
            counts[arm+"_expected"]+=total
            counts[arm+"_positive_worlds"]+=int(total>0)
            counts[arm+"_fresh_openings"]+=sum(t[2]>0 for t in flat)
            counts[arm+"_common_openings"]+=sum(t[2]>0 for t in joint)
            for i,t in enumerate(rows):
                for tick,k,actor,c,e,dv in t["hits"]:
                    assert k==len({c,e}-{r["a"],r["chosen"]}) and t["q"][tick][k]>0
                    counts[arm+str(k)]+=1
                    if k==2:
                        actual.append([w,i,arm,tick,actor,c,e,dv])
                        if tick<min(len(ps[i][m]["q"]) for m in ("undo","swap")):
                            counts[arm+"_common_actual"]+=1
        positive+=ref
        for k in ("rate","total","life"):
            diffs.append(a[1][k]-a[0][k])
        values[r["n"]].append(diffs)
    for k,v in means.items():
        assert abs(result["means"][k]-v)<1e-11
    assert result["eligible"]==positive
    assert counts["undo_common"]==counts["swap_common"]
    assert min(means[a+"_"+k] for a in ("undo","swap") for k in ("pos_total","pos_rate"))>0
    for k in ("rate","total"):
        measured={s:refs[k+"_"+s] for s in ("swap_positive","swap_null","undo_positive","undo_null")}
        measured.update(gain=measured["swap_positive"]-measured["undo_null"],
                        equal=measured["swap_null"]-measured["undo_null"],
                        loss=measured["swap_null"]-measured["undo_positive"])
        assert measured["gain"]>measured["equal"]==0>measured["loss"]
        assert all(abs(v-result["references"][k][key])<1e-12 for key,v in measured.items())
    groups=[values[n] for n in (32,64)]
    rng=random.Random(28122655)
    dist=[[],[],[]]
    for _ in range(20000):
        sample=[g[int(rng.random()*len(g))] for g in groups for _ in g]
        for col,data in zip(dist,zip(*sample)):
            col.append(sum(data)/len(sample))
    checks={}
    for j,k in enumerate(("rate","total","life")):
        dist[j].sort()
        lo,hi=dist[j][249],dist[j][19749]
        v=[x[j] for g in groups for x in g]
        p,m=sum(x>0 for x in v),sum(x<0 for x in v)
        prob=min(1,2*sum(math.comb(m+p,l) for l in range(max(m,p),m+p+1))/2**(m+p))
        decision="gain" if lo>0 and p>m and prob<=.025 else "loss" if hi<0 and m>p and prob<=.025 else "unresolved"
        checks[k]=dict(signs=[p,len(v)-p-m,m],p=prob,interval=[lo,hi],diff=sum(v)/len(v))
        if k=="life":
            continue
        test=result["tests"][k]
        if positive<20 or len(v)<80 or min(map(len,groups))<20:
            assert test["verdict"]=="insufficient"
        else:
            assert test["verdict"]==decision and test["signs"]==checks[k]["signs"] and test["p"]==prob
            assert abs(lo-test["interval"][0])<1e-12 and abs(hi-test["interval"][1])<1e-12
            assert abs(test["difference"]-checks[k]["diff"])<1e-12
    ci=result["tests"]["rate"].get("interval",[])
    margin=.1*means["undo_rate"]
    eq=bool(ci and ci[0]>-margin and ci[1]<margin)
    assert eq==result["equivalent"] and result["lifetime_only"]==(
        eq and means["swap_extra"]>means["undo_extra"] and result["tests"]["total"]["verdict"]=="gain")
    return dict(verified=True,lock=PIN,counts=counts,tests_and_descriptive_life=checks,
                fresh_hits=actual,worlds=len(worlds),eligible=positive)


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    print(json.dumps(verify(Path(sys.argv[1]),int(sys.argv[2])),indent=2,sort_keys=True))
