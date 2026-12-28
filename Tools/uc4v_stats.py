"""Separate common time and tail, then weight each matched world equally."""
from collections import Counter
import csv
import math
from Tools.uc4u_analysis import test

FIELDS=("repeat","partial","fresh","positive","null","leaf")


def arm(pairs,j,shift=0):
    common=Counter()
    allq=Counter()
    hits=Counter()
    l=m=0
    initial=[]
    for i,p in enumerate(pairs):
        q=p[j]["q"]
        k=min(len(q),len(pairs[(i+shift)%64][1-j]["q"]))
        initial.append(q[0][2])
        l+=len(q)
        m+=k
        for t,row in enumerate(q):
            for name,v in zip(FIELDS,row):
                allq[name]+=v
                if t<k:
                    common[name]+=v
        for t,b,*_ in p[j]["hits"]:
            hits[FIELDS[b]]+=1
            if t<k:
                hits["common_"+FIELDS[b]]+=1
    assert len(set(initial))==1 and len(pairs)==64
    assert allq["null"]==common["null"]==0
    assert allq["positive"]+1e-12>=allq["fresh"]
    d=dict(starts=l,shared=m,life=l/64,first=initial[0],rate=common["fresh"]/m,
           own=allq["fresh"]/l,total=allq["fresh"]/64,
           joint=common["fresh"]/64,extra=(allq["fresh"]-common["fresh"])/64,
           pos_rate=common["positive"]/m,pos_total=allq["positive"]/64)
    for name in FIELDS:
        d[name+"_rate"]=common[name]/m
        d[name+"_sum"]=allq[name]
    for name in FIELDS[:3]:
        d["actual_"+name]=hits[name]
        d["common_actual_"+name]=hits["common_"+name]
    return d


def summarize(groups,file):
    rows=[]
    for w,ps in groups.items():
        row=dict(world=w,n=int(w[1:3]))
        for j,k in enumerate(("undo","swap")):
            d=arm(ps,j)
            # Rotate control only. The same matched lengths apply to both arms.
            d["rotated"]=arm(ps,j,1 if j else -1)["rate"]
            row.update({k+"_"+key:v for key,v in d.items()})
        for key in d:
            row[key]=row["swap_"+key]-row["undo_"+key]
        assert row["shared"]==0
        assert abs(row["total"]-row["joint"]-row["extra"])<1e-12
        rows.append(row)
    with file.open("x",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    means={k:math.fsum(r[k] for r in rows)/len(rows) for k in rows[0] if k not in ("world","n")}
    counts=Counter(r["n"] for r in rows)
    possible=sum(max(r["undo_pos_rate"],r["swap_pos_rate"])>0 for r in rows)
    checks={}
    for key in ("rate","total"):
        a,b=[means[k+"_pos_"+key] for k in ("swap","undo")]
        assert min(a,b)>0
        checks[key]=dict(swap_positive=a,undo_positive=b,swap_null=0,undo_null=0,
                         gain=a,loss=-b,equal=0)
    tests={k:test(rows,k) if possible>=20 else dict(verdict="insufficient") for k in ("rate","total")}
    margin=.1*means["undo_rate"]
    ci=tests["rate"].get("interval",[])
    equivalent=bool(ci and -margin<ci[0] and ci[1]<margin)
    return dict(worlds=len(rows),sizes=counts,means=means,eligible=possible,references=checks,
                tests=tests,margin=margin,equivalent=equivalent,
                lifetime_only=equivalent and means["extra"]>0 and tests["total"]["verdict"]=="gain")
