"""UC4Z stage accounting. Only the two registered tests support decisions."""
import csv
import gzip
import json
from collections import Counter
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from Tools.run_uc4z import ROOT, ARMS, sha, pair, run
from Tools.sample_uc4z import law
from Tools.uc4y_walk import edge


def origins(phases, initial, w):
    """Label crossings by whether every traversed edge survived from phase one's start."""
    original=set(initial)
    labels=[]
    for phase in phases:
        if phase["stop"]!="hit":
            break
        route=phase["route"]
        actor=phase["actor"]
        offset=sum(e[0]==actor for e in phase["events"])-(len(route)-1)
        traversed=[]
        for j,kind,u,v,c in phase["events"]:
            if j==actor:
                if offset<=0:
                    assert route[len(traversed):len(traversed)+2]==[u,v]
                    traversed.append(edge(u,v) in original)
                offset-=1
            if kind in ("cut","collapse"):
                original.discard(edge(u,v))
            if kind in ("slide","collapse"):
                original.discard(edge(u,c))
        assert len(traversed)==len(route)-1
        if phase.get("forced"):
            original.discard(edge(*route[-2:]))
        labels.append("W" if w in route else ("old" if all(traversed) else "changed"))
    return labels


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
    ws=audit["witnesses"]
    assert r.keys()==rows.keys()==ws.keys()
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
        for k in ("hit1","hit2","hit3"):
            diffs=[int(rows[w]["separate_"+k])-int(rows[w]["shared_"+k]) for w in worlds]
            out[k+"_signs"]=[sum(d>0 for d in diffs),diffs.count(0),sum(d<0 for d in diffs)]
        return out
    lengths={w:(len(q["shared"]["backup"])-1,len(q["separate"]["backup"])-1,
                len(q["separate"]["bypass"])-1) for w,q in ws.items()}
    out=dict(all=group(r),same_degree=group([w for w,v in r.items() if v["equal_degree"]]),
             same_length=group([w for w,(a,b,c) in lengths.items() if a==b]),
             same_bypass=group([w for w,(a,b,c) in lengths.items() if a==c]),
             shorter=group([w for w,(a,b,c) in lengths.items() if a>b]),
             longer=group([w for w,(a,b,c) in lengths.items() if a<b]),
             lengths=Counter(str(v) for v in lengths.values()),
             blocks=[group([w for w,v in r.items() if v["block"]==i]) for i in (0,1)])
    for key,val in res["totals"].items():
        arm,metric=key.split("_",1)
        assert out["all"][arm][metric]==val
    routes={arm:Counter() for arm in ARMS}
    examples=[]
    initial={w:{a:set(law.edge_set(h)) for a,h in zip(ARMS,pair(v))} for w,v in r.items()}
    for row in map(json.loads,gzip.open(file("paths.jsonl.gz"),"rt")):
        if row["goal"] is not None:
            continue
        w=row["world"]
        W=ws[w]["w"]
        for arm,phases in zip(ARMS,row["paths"]):
            c=routes[arm]
            if len(phases)>=2 and phases[1]["stop"]=="hit":
                labels=origins(phases[:2],initial[w][arm],W)
                c["two_"+("old" if "old" in labels else "changed" if "changed" in labels else "W")]+=1
            passed=False
            always=True
            sequence=""
            for k,z in enumerate(phases,1):
                if z["stop"]!="hit":
                    break
                c[f"hits{k}"]+=1
                passed=passed or W in z["route"]
                always=always and W in z["route"]
                c[f"always{k}"]+=int(always)
                sequence+="W" if W in z["route"] else "O"
                c[sequence]+=1
                c[f"via{k}"]+=int(W in z["route"])
                c[f"never{k}"]+=int(not passed)
                if k==3 and z["strict"] and arm=="separate":
                    examples.append((sum(len(m["route"]) for m in phases),w,row["i"]))
    for arm,c in routes.items():
        for k in range(1,4):
            assert c[f"hits{k}"]==out["all"][arm][f"hit{k}"]
        assert sum(v for k,v in c.items() if len(k)==2 and set(k)<=set("WO"))==c["hits2"]
        assert c["two_W"]==c["WW"] and c["two_old"]+c["two_changed"]+c["two_W"]==c["hits2"]
    assert not routes["shared"]["two_old"]
    out["routes"]=routes
    out["sizes"]={str(n):group([w for w,v in r.items() if v["n"]==n]) for n in (32,64)}
    if examples:
        _,w,i=min(examples)
        v=r[w]
        obj=dict(world=w,i=i,u=v["u"],x=v["x"],v=v["v"],witness=ws[w])
        for a,h in zip(ARMS,pair(v)):
            obj[a]=dict(edges=sorted(law.edge_set(h)),units=h.units,carry=v[a],phases=run(h,v,i))
        out["example"]=obj
    return out


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    p=ROOT/"Documentation/Program"
    prefixes=("UC4Z_","UC4Z_rep_")
    samples=[summarize(p,k) for k in prefixes]
    tests=[json.loads((p/(k+"results.json")).read_bytes())["tests"] for k in prefixes]
    verdict={}
    for k in ("hit2","hit3"):
        values=[t[k]["verdict"] for t in tests]
        verdict[k]=values[0] if values[0]==values[1] and values[0] in ("gain","loss") else "unresolved"
    print(json.dumps(dict(samples=samples,verdict=verdict,code=sha(Path(__file__).read_bytes())),
                     sort_keys=True,indent=2))
