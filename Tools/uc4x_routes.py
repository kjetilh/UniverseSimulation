"""Exploratory. Trace which changes supplied connectivity at the actual second injury."""
from collections import Counter
from pathlib import Path
import gzip
import json
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from Tools.verify_uc4x import starts, injured, edge, connect, law, ARMS, sha


def explain(base,r,t):
    first=t["first"]
    c=Counter()
    if "cut" not in t:
        return c
    u,x,d=r["u"],r["x"],r["d"]
    j,_,v=t["cut"]
    h=law.clone_state(base)
    edges=set(law.edge_set(h))
    initial=edges.copy()
    route=first["route"]
    active={edge(a,b) for a,b in zip(route,route[1:])}
    c["cut"]=1
    changes=[]
    for tick,(i,kind,a,b,m) in enumerate(first["events"],1):
        assert h.units[i]==a
        e=law.apply_event(h,i,kind,m if kind=="bud" else b,m if kind=="slide" else None)
        assert e.target==b
        edges=set(law.edge_set(h))
        if connect(edges-{edge(u,v)},x,u):
            if not changes:
                changes.append((tick,kind,i))
        else:
            changes=[]
    survives=connect(edges-{edge(u,v)},x,u)
    assert survives==(t["next"]["stop"]!="split")
    win=t["next"]["stop"]=="hit"
    if active<=edges:
        c["intact"]=1
        all_safe=all(connect(edges-{e},u,x) for e in active)
        c["all_safe"]+=int(all_safe)
        c["all_safe_hit"]+=int(all_safe and win)
        c["intact_hit"]+=int(win)
    if survives:
        c["linked"]=1
        c["arrived_intact"]+=int(active<=edges)
        c["outcome_last_hop"]+=int(bool(changes) and changes[0][0]==len(first["events"]))
        c["arrived_broken_hit"]+=int(win and not active<=edges)
        c["hit_last_hop"]+=int(win and bool(changes) and changes[0][0]==len(first["events"]))
        c["different_last"]+=int(v!=d)
        c["old_only"]+=int(connect((edges&initial)-{edge(u,v)},x,u))
        c["via_d"]+=int(route==[x,d,u])
        c["hit"]+=int(win)
        c["hit_diff"]+=int(win and v!=d)
        c["hit_via_d"]+=int(win and route==[x,d,u])
        c["hit_both_standing"]+=int(win and active<=edges and t["next"]["standing"])
        if v==d:
            assert changes
            tick,kind,actor=changes[0]
            c["last_creation_"+kind]+=1
            c["by_first_actor"]+=int(j==actor)
            c["at_arrival"]+=int(tick==len(first["events"]))
            c["hit_from_"+kind]+=int(win)
    return c


def analyze(p):
    data={r["world"]:(r,injured(r)) for r in starts(p)}
    by_arm={a:Counter() for a in ARMS}
    worlds={a:Counter() for a in ARMS}
    examples=[]
    for line in gzip.open(p/"UC4X_paths.jsonl.gz","rt"):
        row=json.loads(line)
        if row["mode"]!="free":
            continue
        r,pair=data[row["world"]]
        for a,s,t in zip(ARMS,pair,row["paths"]):
            c=explain(s[0],r,t)
            by_arm[a].update(c)
            worlds[a][r["world"]]+=c["hit"]
            if c["intact_hit"] or c["hit_via_d"]:
                examples.append([len(t["first"]["events"])+len(t["next"]["events"]),
                                 r["world"],row["i"],a,t["first"]["route"],t["next"]["route"]])
    for a in ARMS:
        by_arm[a]["worlds_with_hits"]=sum(v>0 for v in worlds[a].values())
    return dict(post_hoc=True,arms=by_arm,short_examples=sorted(examples)[:5],
                code=sha(Path(__file__).read_bytes()))


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    print(json.dumps(analyze(Path(sys.argv[1])),indent=2,sort_keys=True))
