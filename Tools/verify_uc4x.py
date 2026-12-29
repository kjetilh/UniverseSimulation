"""Replay all free histories, reconstruct successful moves with independent edge sets."""
from collections import defaultdict, Counter
import csv
import gzip
import json
import math
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from Tools.run_uc4x import starts, ARMS, MODES, REPS, trial, injured, test, sha
from Tools.sample_uc4x import law, one, compact


def edge(a,b):
    return tuple(sorted([a,b]))


def connect(edges,a,b):
    seen={a}
    todo=[a]
    for v in todo:
        for p,q in edges:
            if p==v or q==v:
                t=q if p==v else p
                if t not in seen:
                    todo.append(t)
                    seen.add(t)
    return b in seen


def reconstruct(base,r,z,j=None,ban=None):
    u,x=r["u"],r["x"]
    edges,units,nodes,y=base
    edges,units,nodes=edges.copy(),units.copy(),nodes.copy()
    ends={u,x}
    events=z["events"]
    assert len(events)<=48 and len(events)<=z["attempts"]<=16384
    histories=[[v] for v in units]
    stop=None if connect(edges,u,x) else "split"
    for i,kind,v,t,c in events:
        assert not stop and v==units[i]
        if kind=="bud":
            assert y==t and y not in nodes and edge(v,c) in edges
            nodes.add(y)
            edges.update([edge(v,y),edge(c,y)])
            y+=1
        else:
            assert edge(v,t) in edges
            if kind=="cut":
                edges.remove(edge(v,t))
            elif kind=="collapse":
                assert units.count(v)==1 and edge(t,c) in edges
                assert {e for e in edges if v in e}=={edge(v,t),edge(v,c)}
                edges.difference_update([edge(v,t),edge(v,c)])
                nodes.remove(v)
            else:
                assert kind=="slide" and t!=c and edge(t,c) not in edges
                edges.remove(edge(v,c))
                edges.add(edge(t,c))
        units[i]=t
        h=histories[i]
        h.append(t)
        if not ends<=nodes:
            stop="endpoint"
        elif edge(u,x) in edges or (ban is not None and edge(u,ban) in edges):
            stop="restored"
        elif (i==j or j is None) and t in ends:
            prev=[idx for idx,val in enumerate(h[:-1]) if val in ends]
            if prev and h[prev[-1]]!=t:
                stop="hit"
                route=h[prev[-1]:]
                assert z["actor"]==i and z["route"]==route and len(route)>=3
                assert z["standing"]==all(edge(a,b) in edges for a,b in zip(route,route[1:]))
                assert z["newborn"]==(max(route)>=r["state"]["next_node_id"])
    if not stop:
        if len(events)==48:
            stop="limit"
        else:
            assert all(not set(e).intersection(units) for e in edges)
            stop="isolated"
    assert z["stop"]==stop
    return edges,units,nodes,y


def audit_path(r,state,t,free):
    s,j,k=state
    u,x,d=r["u"],r["x"],r["d"]
    init=(set(law.edge_set(s)),s.units,set(s.adjacency),s.next_node_id)
    a=t["first"]
    after=reconstruct(init,r,a,j)
    edges,units,nodes,y=after
    c=Counter()
    c["first_"+a["stop"]]+=1
    c["steps"]+=len(a["events"])
    if a["stop"]!="hit":
        assert set(t)=={"first"}
        return c
    c["first"]+=1
    for key,val in dict(hit12=len(a["events"])<=12,hit24=len(a["events"])<=24,
                        standing=a["standing"],new1=a["newborn"],two=len(a["route"])==3,
                        viaD=a["route"]==[x,d,u]).items():
        c[key]+=int(val)
    c["arrived_"+a["events"][-1][1]]+=1
    v=a["route"][-2]
    if edge(v,u) not in edges:
        assert set(t)=={"first"}
        return c
    assert t["cut"]==[j,u,v] and units[j]==u
    c["cut"]+=1
    if free:
        reconstruct(after,r,t["sham"])
        c["sham"]+=int(t["sham"]["stop"]=="hit")
    units[j]=v
    edges.remove(edge(u,v))
    b=t["next"]
    reconstruct(after,r,b,ban=v)
    c["next_"+b["stop"]]+=1
    c["linked"]+=int(connect(edges,x,u))
    c["steps"]+=len(b["events"])
    if b["stop"]=="hit":
        c["second"]+=1
        c["same"]+=int(b["actor"]==j)
        c["new2"]+=int(b["newborn"])
        c["second_standing"]+=int(b["standing"])
        c["new_after_cut"]+=int(max(b["route"])>=y)
        c["both_standing"]+=int(b["standing"] and a["standing"])
        c["also_sham"]+=c["sham"]
        c["arrive2_"+b["events"][-1][1]]+=1
    return c


def check(folder):
    result=json.loads((folder/"UC4X_results.json").read_bytes())
    for d,key in ((ROOT,"sources"),(folder,"files")):
        for file,digest in result[key].items():
            assert sha((d/file).read_bytes())==digest
    records={r["world"]:r for r in starts(folder)}
    states={}
    for w,r in records.items():
        assert compact(one(r["n"],int(w.split("-")[1]),True))==compact(r)
        states[w]=injured(r)
        for h,_,_ in states[w]:
            es=set(law.edge_set(h))
            u,x,d=r["u"],r["x"],r["d"]
            assert connect(es,u,x)
            for v in (u,x):
                assert not connect(es-{edge(d,v)},u,x)
    seen=set()
    tallies=defaultdict(Counter)
    refs=defaultdict(Counter)
    samples=[]
    with gzip.open(folder/"UC4X_paths.jsonl.gz","rt") as f:
        for line in f:
            p=json.loads(line)
            w,m,i=p["world"],p["mode"],p["i"]
            assert 0<=i<REPS and (w,m,i) not in seen and len(p["paths"])==2
            seen.add((w,m,i))
            for arm,t,state in zip(ARMS,p["paths"],states[w]):
                r=records[w]
                assert t==trial(state,r,i,m)
                c=audit_path(r,state,t,m=="free")
                if m=="free":
                    tallies[w,arm].update(c)
                    if c["both_standing"]:
                        samples.append((len(t["first"]["events"])+len(t["next"]["events"]),w,i,arm))
                else:
                    assert (c["first"],c["second"])==MODES[m]
                    for key in ("first","second"):
                        refs[m][arm+"_"+key]+=c[key]
                    refs[m][arm]+=1
    assert refs==result["references"] and len(seen)==len(records)*4*REPS
    rows=list(csv.DictReader((folder/"UC4X_worlds.csv").open()))
    assert len(rows)==len(records) and {v["world"] for v in rows}==set(records)
    for row in rows:
        w=row["world"]
        for key,value in row.items():
            if key!="world":
                arm,_,suffix=key.partition("_")
                assert int(value)==(tallies[w,arm][suffix] if suffix else records[w][key])
    details={arm:sum((tallies[w,arm] for w in records),Counter()) for arm in ARMS}
    for key,v in result["totals"].items():
        arm,suffix=key.split("_",1)
        assert v==details[arm][suffix]
    for key in ("first","second"):
        delta=[dict(block=r["block"],n=r["n"],delta=(tallies[w,"swap"][key]-tallies[w,"undo"][key])/REPS)
               for w,r in records.items()]
        val=test(delta)
        assert result["tests"][key]==val
        p,m=[sum(row["delta"]*sign>0 for row in delta) for sign in (1,-1)]
        assert min(1,2*sum(math.comb(m+p,z) for z in range(min(p,m)+1))/2**(m+p))==val["p"]
    return dict(verified=True,worlds=len(records),paired_rows=len(seen),details=details,
                examples=sorted(samples)[:8],observer_sha256=sha(Path(__file__).read_bytes()),
                results_sha256=sha((folder/"UC4X_results.json").read_bytes()))


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    print(json.dumps(check(Path(sys.argv[1])),indent=2,sort_keys=True))
