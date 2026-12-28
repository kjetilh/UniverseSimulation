"""World-level tests, exact one-step expectations and survival composition."""
from collections import Counter, defaultdict
import csv
import gzip
import json
import math
import random

TIMES=(1,6,12,24)


def test(rows,key):
    gs=[[r[key] for r in rows if r["n"]==n] for n in (32,64)]
    v=sum(gs,[])
    if len(v)<80 or min(map(len,gs))<20:
        return dict(verdict="insufficient")
    p,n=sum(a>0 for a in v),sum(a<0 for a in v)
    prob=min(1,2*sum(math.comb(p+n,i) for i in range(min(p,n)+1))/2**(p+n))
    rng=random.Random(28122655)
    dist=sorted(sum(sum(rng.choices(g,k=len(g))) for g in gs)/len(v) for _ in range(20000))
    lo,hi=dist[249],dist[19749]
    return dict(p=prob,signs=[p,v.count(0),n],interval=[lo,hi],difference=sum(v)/len(v),
                verdict="gain" if p>n and prob<=.025 and lo>0 else
                        "loss" if p<n and prob<=.025 and hi<0 else "unresolved")


def analyze(d,expected=875):
    meta={m["world"]:m for m in map(json.loads,(d/"UC4U_choices.jsonl").read_text().splitlines())}
    counts=defaultdict(Counter)
    free=defaultdict(Counter)
    pairs=defaultdict(lambda:defaultdict(list))
    seen=set()
    refs=defaultdict(Counter)
    weighted=Counter()
    for i in ("original","free"):
        reps=1 if i=="original" else 128
        for alt,k in (("return","K"),("fav","F")):
            ps=[4*m[k]/(m["M"]*m["Z"]) for m in meta.values()]
            counts[i][alt+"_expected"]=sum(ps)*reps
            counts[i][alt+"_sd"]=math.sqrt(sum(p*(1-p) for p in ps)*reps)
    for row in map(json.loads,gzip.open(d/"UC4U_paths.jsonl.gz","rt")):
        w,b,mode,kind,i=(row[k] for k in ("world","b","mode","kind","rep"))
        m=meta[w]
        key=(w,mode,kind,i,b if kind=="pair" else None)
        assert key not in seen
        seen.add(key)
        fav=b in m["fav"]
        assert fav==row["fav"]
        refs[mode][kind]+=1
        if mode!="natural":
            positive=mode=="positive"
            if kind=="pair":
                assert (row["last"]>=12)==bool(row["pattern12"])==positive
                refs[mode]["core"]+=int(row["last"]>=12)
                refs[mode]["pattern"]+=int(bool(row["pattern12"]))
            else:
                assert fav==(positive and bool(m["F"]))
                refs[mode]["favorable"]+=int(fav)
            continue
        if kind=="pair":
            pairs[w][b].append(row)
            continue
        label="original" if i==-1 else "free"
        c=counts[label]
        c["all"]+=1
        if b<0:
            continue
        c["return"]+=1
        c["undo"]+=int(b==m["A"])
        c["fav"]+=int(fav)
        c["matched_fav"]+=int(fav and b in m["matched"])
        if not m["F"]:
            continue
        a=free[w]
        for k in (0,)+TIMES:
            if row["last"]>=k:
                for store in (a,c):
                    prefix=label+"_" if store is a else ""
                    store[prefix+f"risk{k}"]+=1
                    store[prefix+f"fav{k}"]+=int(fav)
        if fav:
            c["fav_pattern12"]+=int(bool(row["pattern12"]))
            c["fav_traffic"]+=row["traffic"]
            c["fav_used"]+=int(bool(row["used"]))
    assert len(meta)==expected and len(pairs)==sum(m["F"]>0 for m in meta.values())
    assert all(refs[k]["choice"]==129*len(meta) and refs[k]["pair"]==sum(
        16*m["K"] for m in meta.values() if m["F"]) for k in ("null","positive","natural"))
    assert refs["positive"]["core"]==refs["positive"]["pattern"]==refs["positive"]["pair"]
    assert refs["null"]["core"]==refs["null"]["pattern"]==0
    calibration={}
    for label,arms in (("equal",("positive","positive")),("gain",("positive","null")),
                       ("loss",("null","positive"))):
        values=[(refs[arms[0]][k]-refs[arms[1]][k])/refs["positive"]["pair"] for k in ("core","pattern")]
        assert values==[{"equal":0,"gain":1,"loss":-1}[label]]*2
        calibration[label]=values
    rows=[]
    for w,opts in pairs.items():
        m=meta[w]
        assert len(opts)==m["K"] and all(len(v)==16 for v in opts.values())
        good=m["fav"]
        weight=4/(m["M"]*m["Z"]*16)
        for b,traces in opts.items():
            for k in (0,)+TIMES:
                survivors=sum(t["last"]>=k for t in traces)
                weighted["risk"+str(k)]+=weight*survivors
                if b in good:
                    weighted["fav"+str(k)]+=weight*survivors
        result=dict(world=w,n=m["n"],choices=m["K"],fav=m["F"],matched=sum(b in m["matched"] for b in good))
        for label,control in (("fav",False),("undo",True)):
            samples=[(b,t) for b in good for t in opts[m["A"] if control else b]]
            for k in TIMES:
                result[label+"_core"+str(k)]=sum(t["last"]>=k for _,t in samples)/len(samples)
                result[label+"_pattern"+str(k)]=sum(b in t["pattern"+str(k)] for b,t in samples)/len(samples)
            result[label+"_traffic"]=sum(t["traffic"] for _,t in samples)/len(samples)
            result[label+"_used"]=sum(b in t["used"] for b,t in samples)/len(samples)
        for k in ("core12","pattern12"):
            result[k]=result["fav_"+k]-result["undo_"+k]
        result.update({f"free_{name}{k}":free[w][f"free_{name}{k}"] for k in (0,)+TIMES for name in ("risk","fav")})
        rows.append(result)
    with (d/"UC4U_worlds.csv").open("w",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    means={k:sum(r[k] for r in rows)/len(rows) for k in rows[0] if k.startswith(("fav_","undo_"))}
    tests={k:test(rows,k) for k in ("core12","pattern12")}
    def enriched(c):
        return bool(c["risk12"] and c["fav12"]*c["risk0"]>c["fav0"]*c["risk12"])
    ok=bool(counts["free"]["fav"] and tests["core12"]["verdict"]=="gain" and
            enriched(counts["free"]) and enriched(weighted))
    return dict(verified=True,screened=5120,departures=len(meta),opportunities=len(rows),
                sizes=Counter(r["n"] for r in rows),alternatives=sum(m["K"] for m in meta.values()),
                favorable=sum(m["F"] for m in meta.values()),rows=len(seen),references=refs,
                calibration=calibration,choices=counts,weighted=weighted,means=means,tests=tests,
                selection=ok,pattern_selection=ok and tests["pattern12"]["verdict"]=="gain")
