"""Equal-world gates with stratified paired bootstrap."""
from collections import Counter,defaultdict
import csv
import gzip
import json
import math
import random


def test(rows):
    groups=[[r["delta"] for r in rows if (r["block"],r["n"])==(b,n)] for b in (0,1) for n in (32,64)]
    vec=sum(groups,[])
    blocks=[groups[i]+groups[i+1] for i in (0,2)]
    sizes=[groups[i]+groups[i+2] for i in (0,1)]
    assert all(blocks)
    means=[sum(v)/len(v) for v in blocks]
    p,m=sum(v>0 for v in vec),sum(v<0 for v in vec)
    prob=min(1,2*sum(math.comb(p+m,j) for j in range(min(m,p)+1))/2**(p+m))
    rng=random.Random(29122641)
    dist=sorted(sum(sum(rng.choices(g,k=len(g))) for g in groups if g)/len(vec) for _ in range(20000))
    lo,hi=dist[249],dist[19749]
    ok=len(vec)>=60 and min(map(len,blocks))>=20 and min(map(len,sizes))>=15
    verdict="insufficient" if not ok else "gain" if p>m and prob<=.025 and lo>0 and min(means)>0 else (
        "loss" if m>p and prob<=.025 and hi<0 and max(means)<0 else "unresolved")
    return dict(groups=list(map(len,groups)),blocks=means,signs=[p,len(vec)-p-m,m],p=prob,
                diff=sum(vec)/len(vec),interval=[lo,hi],verdict=verdict)


def summarize(d,meta):
    refs=defaultdict(Counter)
    seen=set()
    totals=defaultdict(Counter)
    for r in map(json.loads,gzip.open(d/"UC4W_paths.jsonl.gz","rt")):
        k,w,m,i,z=(r[l] for l in ("kind","world","mode","i","paths"))
        assert (k,w,m,i) not in seen and i in range(32)
        seen.add((k,w,m,i))
        ref=refs[k]
        ref[m]+=1
        if m!="free":
            for arm,t in zip(("undo","swap"),z):
                ref[m+"_"+arm]+=int(t["first"]>0)
            continue
        sums=totals[k,w]
        def until(v,bad):
            return (v+[bad]).index(bad)
        joint=min(until(t["seq"],-1) for t in z)
        center=min(until(t["center"],0) for t in z)
        for a,t in zip(("undo_","swap_"),z):
            seq,h=t["seq"],t["first"]
            hit=bool(h)
            sums[a+"hit"]+=int(hit)
            sums[a+"hold"]+=int(hit and seq[h:h+2]==[seq[h-1]]*2)
            sums[a+"lost"]+=int(not hit and -1 in seq[:12])
            sums[a+"joint"]+=int(hit and h<=joint)
            sums[a+"center"]+=int(hit and h<=center)
            sums[a+"time"]+=min(12,until(seq,-1))
            for v in (("d","rejoined") if k=="R" else ("occupied","without")):
                sums[a+v]+=int(hit and t["detail"][v])
    rows=[]
    out=dict(tests={},references=refs,means={},rows=len(seen))
    for k in ("R","S"):
        block=[]
        c=refs[k]
        n=32*sum(k in v for v in meta.values())
        assert n>0 and c["null"]==c["positive"]==c["free"]==n
        assert c["null_swap"]==c["null_undo"]==0 and c["positive_swap"]==c["positive_undo"]==n
        for label,x,y in (("gain","positive","null"),("same","positive","positive"),("loss","null","positive")):
            c[label]=(c[x+"_swap"]-c[y+"_undo"])/n
        assert [c[l] for l in ("gain","same","loss")]==[1,0,-1]
        for w,v in sorted(meta.items()):
            if k not in v:
                continue
            s=totals[k,w]
            line=dict(kind=k,world=w,n=v["n"],block=v["block"],delta=(s["swap_hit"]-s["undo_hit"])/32)
            line.update({l:s[l]/32 for l in sorted(s)})
            block.append(line)
        rows+=block
        out["means"][k]={l:sum(t[l] for t in block)/len(block) for l in block[0] if "_" in l}
        out["tests"][k]=test(block)
    with (d/"UC4W_worlds.csv").open("x",newline="") as f:
        wr=csv.DictWriter(f,fieldnames=sorted(set().union(*(r.keys() for r in rows))),lineterminator="\n")
        wr.writeheader()
        wr.writerows(rows)
    return out
