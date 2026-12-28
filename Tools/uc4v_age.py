"""Post hoc description of age composition. Keep every matched world's zero rows."""
import json
from collections import Counter
from pathlib import Path
import gzip
import sys


def describe(p):
    out=Counter()
    supports={}
    for row in map(json.loads,gzip.open(p)):
        w=row["world"]
        stats=supports.setdefault(w,Counter())
        for t,qs in enumerate(zip(row["undo"]["q"],row["swap"]["q"])):
            band="first" if t==0 else "early" if t<6 else "late"
            out[band+"_ticks"]+=1
            for arm,q in zip(("undo","swap"),qs):
                k=band+"_"+arm
                out[k+"_open"]+=int(q[2]>0)
                out[k+"_mass"]+=q[2]
                out[k+"_any"]+=sum(q[:3])
                out[k+"_leaf"]+=q[5]
                out[k+"_viable"]+=q[3]
                stats[k]+=q[2]
                stats[arm]+=q[2]
                stats[arm+"_any"]+=sum(q[:3])
                stats["shared"]+=1/2
    for arm in ("undo","swap"):
        for b in ("first","early","late"):
            k=b+"_"+arm
            out[k+"_worlds"]=sum(s[k]>0 for s in supports.values())
        rates=[s[arm]/s["shared"] for s in supports.values()]
        out[arm+"_largest_share"]=max(rates)/sum(rates)
        out[arm+"_all_rate"]=sum(s[arm+"_any"]/s["shared"] for s in supports.values())/len(supports)
        out[arm+"_after_zero"]=sum((s[arm]-s["first_"+arm])/s["shared"] for s in supports.values())/len(supports)
        out[arm+"_initial_contribution"]=sum(s["first_"+arm]/s["shared"] for s in supports.values())/len(supports)
    leave_one=[]
    for omitted in supports:
        leave_one.append(sum((s["swap"]-s["undo"])/s["shared"] for w,s in supports.items() if w!=omitted)/(len(supports)-1))
    out["omit_one_min"]=min(leave_one)
    out["omit_one_max"]=max(leave_one)
    return out


if __name__=="__main__":
    print(json.dumps([describe(Path(sys.argv[1])/f"UC4V_{i}_paths.jsonl.gz") for i in (0,1)],sort_keys=True,indent=2))
