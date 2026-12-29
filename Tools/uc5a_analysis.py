"""Aggregate UC5A audit-bound files and describe route use."""
import csv
import gzip
import json
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from Tools.run_uc5a import ROOT, SEEDS, SIZES, load, pair, ARMS, REPS, sha


def flow(g,x,u):
    # Full edge capacity for the descriptive subgroup. The UC4Y helper stops at three.
    residual={v:{q:1 for q in ns} for v,ns in g.items()}
    value=0
    while True:
        parents={x:None}
        todo=[x]
        for a in todo:
            for b,count in residual[a].items():
                if count and b not in parents:
                    parents[b]=a
                    todo.append(b)
        if u not in parents:
            assert sum(len(ns-parents.keys()) for v,ns in g.items() if v in parents)==value
            return value
        b=u
        while b!=x:
            a=parents[b]
            residual[a][b]-=1
            residual[b][a]+=1
            b=a
        value+=1


def summarize(d,s):
    prefix=f"UC5A_{s}_"
    def file(k):
        return d/(prefix+k)
    audit=json.loads(file("audit.json").read_bytes())
    res=json.loads(file("results.json").read_bytes())
    assert audit["verified"] and audit["results"]==sha(file("results.json").read_bytes())
    for root,obj in ((ROOT,res["sources"]),(d,res["files"])):
        for path,value in obj.items():
            assert sha((root/path).read_bytes())==value
    assert audit["code"]==sha((ROOT/"Tools/verify_uc5a.py").read_bytes())
    cases={r["world"]:r for r in load(d,s)}
    rows=list(csv.DictReader(file("worlds.csv").open()))
    assert len(rows)==len(cases)==res["worlds"] and audit["pairs"]==3*REPS*len(rows)
    for row in rows:
        r=cases[row["world"]]
        for arm,h in zip(ARMS,pair(r)):
            value=flow(h.adjacency,r["x"],r["u"])
            assert min(3,value)==int(row["cap_"+arm])
            row["cap_"+arm]=value
    def group(rr):
        out=dict(worlds=len(rr),per_arm=REPS*len(rr))
        for a in ARMS:
            out[a]={key[2:]:sum(int(t[key]) for t in rr) for key in rows[0] if key.startswith(a+"_")}
            out[a]["other"]=out[a]["hit"]-out[a]["inherit"]
        return out
    answer={}
    for kind in SIZES:
        rr=[t for t in rows if t["kind"]==kind]
        answer[kind]=dict(all=group(rr),test=res["tests"][kind],
            equal_degree=group([t for t in rr if t["equal"]=="1"]),
            equal_capacity=group([t for t in rr if t["cap_b"]==t["cap_c"]]),
            sizes={n:group([t for t in rr if t["n"]==str(n)]) for n in (32,64)})
    examples=[]
    for row in map(json.loads,gzip.open(file("paths.jsonl.gz"),"rt")):
        if row["mode"]!="free":
            continue
        r=cases[row["world"]]
        b,c=row["paths"]
        for arm,path in zip(ARMS,(b,c)):
            m=path["metrics"]
            stats=answer[r["kind"]]["all"][arm]
            stats["unchanged_by_A_after_loss"]=stats.get("unchanged_by_A_after_loss",0)+m["no_actor"]*m["inherit"]
        if r["kind"]=="extra" and b["metrics"]["inherit"] and not c["metrics"]["hit"]:
            B=r["receiver"]
            steps=[z[3] for z in b["events"] if z[0]==B]
            if steps==[r["b"],r["u"]] and b["metrics"]["no_actor"]:
                examples.append((len(b["events"]),r["world"],row["i"],row))
    if examples:
        _,w,i,row=min(examples)
        answer["example"]=dict(start=cases[w],trial=row)
    return answer


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    samples=[summarize(ROOT/"Documentation/Program",s) for s in SEEDS]
    verdict={}
    for kind in SIZES:
        a,b=[s[kind]["test"]["verdict"] for s in samples]
        verdict[kind]=a if a==b and a in ("gain","loss") else "unresolved"
    print(json.dumps(dict(samples=samples,verdict=verdict,code=sha(Path(__file__).read_bytes())),
                     indent=2,sort_keys=True))
