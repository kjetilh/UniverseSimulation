"""Post-hoc overlap. Separate experiments share some initial return states."""
import csv
import json
from pathlib import Path
import random
import sys


def overlap(d,pre):
    worlds={(r["world"],r["kind"]):r for r in csv.DictReader((d/(pre+"worlds.csv")).open())}
    meta=json.loads((d/(pre+"cases.json")).read_bytes())
    ws=sorted(w for w,v in meta.items() if "R" in v and "S" in v)
    g=[[] for _ in range(4)]
    for w in ws:
        v=meta[w]
        g[v["block"]*2+int(v["n"]==64)].append(tuple(float(worlds[w,k]["delta"]) for k in ("R","S")))
    pairs=sum(g,[])
    def sample(vs):
        a,b=zip(*vs)
        x,y=sum(a)/len(vs),sum(b)/len(vs)
        return x,y,sum((p-x)*(q-y) for p,q in vs)/len(vs)
    rng=random.Random(29122641)
    bounds=[sorted(col) for col in zip(*(sample(sum((rng.choices(v,k=len(v)) for v in g),[])) for _ in range(20000)))]
    return dict(worlds=len(ws),R_and_S_and_covariance=sample(pairs),
                intervals=[[a[249],a[19749]] for a in bounds],R_positive_S_negative=sum(x>0 and y<0 for x,y in pairs))


if __name__=="__main__":
    print(json.dumps([overlap(Path(sys.argv[1]),pre) for pre in ("UC4W_","UC4W_rep_")],indent=2))
