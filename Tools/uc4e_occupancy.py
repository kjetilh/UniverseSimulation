"""Extra paired test: move the helper while keeping every edge fixed."""
from collections import Counter
import csv
import gzip
import json
from pathlib import Path
import random
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from Tools.run_uc3g import restore, compact, sha, sign_test, write_csv
from Tools.uc4e import law, visit, simulate, REPS
from Tools.uc4e_later import select, SIZES


def paired(c):
    w,u,j=c["w"],c["u"],c["helper"]
    parent=restore(c["state"])
    y=law.apply_event(parent,j,"bud",w).born
    a,b=law.clone_state(parent),law.clone_state(parent)
    visit(a,j,w,y)
    visit(b,j,w,w)
    assert a.adjacency==b.adjacency and a.next_node_id==b.next_node_id
    assert [i for i in range(len(a.units)) if a.units[i]!=b.units[i]]==[j]
    assert a.units.count(w)==1 and b.units.count(w)==2 and len(a.adjacency[w])==3
    return y,{"single":a,"double":b}


def forced(start,c,y,arm):
    s=law.clone_state(start)
    j,w,u=c["helper"],c["w"],c["u"]
    moves=[]
    if arm=="double":
        moves.extend([(j,"bud",y),(j,"collapse",y)])
    moves.extend([(j,"collapse",u),(c["actor"],"collapse",u)])
    trace=[]
    for i,kind,target in moves:
        effect=law.apply_event(s,i,kind,target)
        trace.append([i,kind,target,effect.removed])
        if w not in s.adjacency:
            assert effect.removed==w and len(trace)==len(moves)
            return len(trace),compact(trace)
    raise AssertionError("Missing forced collapse")


def run(out):
    out.mkdir(exist_ok=False)
    records=[select(n,i,202612200000,"occ") for n in SIZES for i in range(40)]
    (out/"UC4E_occ_births.jsonl").write_text("".join(compact(r)+"\n" for r in records))
    rows=[]
    for mode in ("no_collapse","collapse","natural"):
        for rec in records:
            if "pair" not in rec["found"]:
                continue
            c=rec["found"]["pair"]
            y,arms=paired(c)
            for a,s in arms.items():
                for rep in range(REPS):
                    row=dict(world=rec["world"],arm=a,mode=mode,rep=rep)
                    if mode=="collapse":
                        t,trace=forced(s,c,y,a)
                        assert 0<t<=16
                        row.update(collapse=t,forced_moves=trace)
                    else:
                        obs=simulate(s,c,y,rep,"positive" if mode=="no_collapse" else mode)
                        if mode=="no_collapse":
                            assert obs["collapse"]==-1 and obs["ticks"]==48
                        row.update(obs)
                    rows.append(row)
        print(mode,len(rows),flush=True)
    with gzip.open(out/"UC4E_occ_paths.csv.gz","wt",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=sorted(set().union(*(r.keys() for r in rows))),lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    worlds=[]
    for rec in records:
        if "pair" not in rec["found"]:
            continue
        hits={}
        for a in ("single","double"):
            group=[r for r in rows if r["world"]==rec["world"] and r["mode"]=="natural" and r["arm"]==a]
            assert len(group)==REPS
            hits[a]=sum(0<r["collapse"]<=16 for r in group)
        worlds.append(dict(world=rec["world"],n=rec["n"],**hits,delta=(hits["double"]-hits["single"])/REPS))
    write_csv(out/"UC4E_occ_worlds.csv",worlds)
    metrics={}
    for a in ("single","double"):
        for m in ("no_collapse","collapse","natural"):
            group=[r for r in rows if r["arm"]==a and r["mode"]==m]
            assert len(group)==len(worlds)*REPS
            info=dict(total=len(group),collapse16=sum(0<r["collapse"]<=16 for r in group))
            if m=="natural":
                for h in (16,48):
                    info[f"state{h}"]=dict(Counter(r[f"state{h}"] for r in group))
                    info[f"used{h}"]=sum(r[f"used{h}"] for r in group)
                info["collapse_before_flip16"]=sum(0<r["collapse"]<=16 and r["flip"]<0 for r in group)
            metrics[a+"/"+m]=info
    strata=[[w["delta"] for w in worlds if w["n"]==n] for n in SIZES]
    n=len(worlds)
    rng=random.Random(16122026)
    boot=sorted(sum(sum(rng.choices(g,k=len(g))) for g in strata if g)/n for _ in range(20000))
    pos=sum(w["delta"]>0 for w in worlds)
    neg=sum(w["delta"]<0 for w in worlds)
    p=sign_test(pos,neg)
    caps=sum(r.get("state48")=="cap" for r in rows)
    verdict=("insufficient" if n<40 or caps else "supported" if boot[499]>0 and p<=.05 else "not_demonstrated")
    summary=dict(metrics=metrics,worlds=n,by_size=list(map(len,strata)),censored=caps,
                 delta=sum(w["delta"] for w in worlds)/n,interval=[boot[499],boot[19499]],
                 signs=[pos,n-pos-neg,neg],p=p,verdict=verdict,passes_six=verdict=="supported" and p<=.05/6)
    summary["sources"]={p:sha((ROOT/p).read_bytes()) for p in (
        "Tools/uc4e_occupancy.py","Tools/uc4e_later.py","Tools/uc4e.py","Documentation/Program/UC4E_occupancy.md")}
    (out/"UC4E_occ.json").write_text(json.dumps(summary,indent=2,sort_keys=True)+"\n")
    print(compact(summary))


if __name__=="__main__":
    run(Path(sys.argv[1]))
