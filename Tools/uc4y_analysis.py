"""Separate descriptive stage accounting from the two prospective tests."""
from collections import Counter
import csv
import gzip
import json
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from Tools.run_uc4y import ROOT, ARMS, REPS, sha, pair, run
from Tools.sample_uc4y import law


def handoffs(p):
    counts={arm:Counter() for arm in ARMS}
    for row in map(json.loads,gzip.open(p,"rt")):
        if row["goal"] is not None:
            continue
        for arm,phases in zip(ARMS,row["paths"]):
            cnt=counts[arm]
            for k,(left,right) in enumerate(zip(phases,phases[1:]),2):
                if right["stop"]!="hit":
                    continue
                cnt[f"total{k}"]+=1
                actor,kind,v,t,c=left["events"][-1]
                if kind!="slide":
                    continue
                assert left["forced"] and actor==left["actor"]
                cnt[f"slide{k}"]+=1
                link={t,c}
                winner=right["actor"]
                route=right["route"]
                hops=[n for n,e in enumerate(right["events"]) if e[0]==winner][1-len(route):]
                assert [right["events"][n][2] for n in hops]==route[:-1]
                for n,(j,typ,a,b,m) in enumerate(right["events"]):
                    if n in hops and {a,b}==link:
                        cnt[f"used{k}"]+=1
                        cnt[f"other{k}"]+=int(actor!=winner)
                        break
                    if ((typ=="slide" and {a,m}==link) or (typ=="cut" and {a,b}==link)
                            or (typ=="collapse" and a in link)):
                        break
    return counts


def summarize(d,prefix):
    def file(n):
        return d/(prefix+n)
    audit=json.loads(file("audit.json").read_bytes())
    res=json.loads(file("results.json").read_bytes())
    assert audit["verified"] and audit["results"]==sha(file("results.json").read_bytes())
    for fn,h in res["files"].items():
        assert sha(file(fn[5:]).read_bytes())==h
    r={s["world"]:s for s in map(json.loads,gzip.open(file("starts.jsonl.gz"),"rt")) if "state" in s}
    rows={s["world"]:s for s in csv.DictReader(file("worlds.csv").open())}
    assert r.keys()==rows.keys()
    shared=set(audit["shared_node"])
    def group(worlds):
        out={"worlds":len(worlds)}
        for a in ARMS:
            totals={key[len(a)+1:]:sum(int(rows[w][key]) for w in worlds)
                    for key in next(iter(rows.values())) if key.startswith(a+"_")}
            for k in (1,2,3):
                totals[f"worlds{k}"]=sum(int(rows[w][f"{a}_hit{k}"])>0 for w in worlds)
                if k<3:
                    left=totals[f"contact{k}"]
                    totals[f"retain{k}"]=left/totals[f"hit{k}"] if totals[f"hit{k}"] else None
                    totals[f"cross_given_contact{k}"]=totals[f"hit{k+1}"]/left if left else None
            out[a]=totals
        return out
    labels=Counter("one" if v["natural"]==v["one"] else "two" if v["natural"]==v["two"]
                   else "other" for v in r.values())
    out=dict(all=group(r),shared_node=group(shared),separate_nodes=group(r.keys()-shared),
             same_degree=group([w for w,v in r.items() if v["equal_degree"]]),
             multi_actor=group([w for w,v in r.items() if v["hosts"]>=2]),
             natural=labels,blocks=[group([w for w,v in r.items() if v["block"]==i]) for i in (0,1)])
    for key,val in res["totals"].items():
        arm,metric=key.split("_",1)
        assert out["all"][arm][metric]==val
    out["handoffs"]=handoffs(file("paths.jsonl.gz"))
    for a in ARMS:
        for k in (2,3):
            assert out["handoffs"][a][f"total{k}"]==out["all"][a][f"hit{k}"]
    if prefix=="UC4Y_":
        v=r["y64-3144"]
        obj=dict(world=v["world"],i=12,u=v["u"],x=v["x"],v=v["v"])
        for a,h in zip(ARMS,pair(v)):
            obj[a]=dict(edges=sorted(law.edge_set(h)),units=h.units,carry=v[a],phases=run(h,v,12))
        out["example"]=obj
    return out


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    p=ROOT/"Documentation/Program"
    trials=[summarize(p,k) for k in ("UC4Y_","UC4Y_rep_")]
    tests=[json.loads((p/(k+"results.json")).read_bytes())["tests"] for k in ("UC4Y_","UC4Y_rep_")]
    repeated={k:all(t[k]["verdict"]=="gain" for t in tests) for k in ("hit2","hit3")}
    print(json.dumps(dict(samples=trials,replicated=repeated,code=sha(Path(__file__).read_bytes())),
                     sort_keys=True,indent=2))
