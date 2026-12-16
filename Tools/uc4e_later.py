"""Prospective transport check with a real second unit at a later birth."""
from collections import Counter
import csv
from dataclasses import astuple
import gzip
import hashlib
import json
from pathlib import Path
import random
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from Tools import local_growth_candidate as law
from Tools.run_uc3g import dump_state, restore, compact, sha, sign_test, write_csv
from Tools.run_local_growth_candidate import initialize
from Tools.uc4e import simulate, localize, REPS, MODES
from Tools.verify_uc3g import core

SIZES=(64,96)
ARMS=("free","other","help")


def select(n,i,offset=202612180000,prefix="late"):
    seed=offset+1000*n+i
    name=f"{prefix}{n}-{i:02d}"
    s,rng,_=initialize(dict(run_id=name,n=n,seed=seed,role="candidate",units=n//4))
    log=hashlib.sha256()
    found={}
    while s.attempts<4096 and s.ticks<512 and any(s.adjacency[v] for v in s.units):
        e=law.attempt_step(s,rng)
        log.update((compact(astuple(e))+"\n").encode())
        if not e.changed or e.kind!="bud" or s.ticks<n//2:
            continue
        actor=e.unit_index
        parents=(e.source,e.carried)
        helpers=[j for j,h in enumerate(s.units) if h in parents]
        if not found:
            found["free"]=dict(actor=actor,w=e.born,u=e.source,v=e.carried,state=dump_state(s),
                               world=name+"-free",helper=None)
        if helpers:
            j=helpers[0]
            u=s.units[j]
            found["pair"]=dict(actor=actor,w=e.born,u=u,v=next(v for v in parents if v!=u),
                               state=dump_state(s),world=name+"-pair",helper=j)
            break
    return dict(world=name,n=n,seed=seed,attempts=s.attempts,ticks=s.ticks,
                trace=log.hexdigest(),found=found)


def starts(record):
    if "free" in record["found"]:
        c=record["found"]["free"]
        yield "free",c,restore(c["state"]),None
    if "pair" not in record["found"]:
        return
    c=record["found"]["pair"]
    u,w=c["u"],c["w"]
    parent=restore(c["state"])
    local,_=localize(parent,w,c["actor"])
    base_core=core(local.adjacency,local.adjacency)
    controls=[]
    for arm in ("other","help"):
        state=law.clone_state(parent)
        y=law.apply_event(state,c["helper"],"bud",c["v"] if arm=="other" else w).born
        assert state.units[c["actor"]]==w and len(state.adjacency[w])==2+int(arm=="help")
        view,_=localize(state,w,c["actor"])
        assert core(view.adjacency,view.adjacency)==base_core|{y}
        undo=law.clone_state(state)
        law.apply_event(undo,c["helper"],"collapse",u)
        assert undo.adjacency==parent.adjacency and undo.units==parent.units
        controls.append(dump_state(undo))
        yield arm,c,state,y
    assert controls[0]==controls[1]


def null_case(start,c,y,rep):
    if y is None:
        return simulate(start,c,None,rep,"null")
    # Y is occupied by a second unit, which alone can reverse its birth.
    s=law.clone_state(start)
    local,actor=localize(s,c["w"],c["actor"])
    helper=local.units.index(y)
    first=law.apply_event(local,helper,"collapse",c["u"])
    assert y not in local.adjacency and local.units[actor]==c["w"]
    projected=dict(c,actor=actor)
    row=simulate(local,projected,None,rep,"null")
    assert row["ticks"]==row["collapse"]==1
    row.update(initial_q=len(start.adjacency[c["w"]])-1,third=0 if first.carried==c["w"] else -1,
               flip=1 if first.carried==c["w"] else -1,collapse=2,attempts=2,ticks=2)
    last=law.apply_event(local,actor,"collapse",c["u"])
    row["trace_sha256"]=sha("".join(compact(astuple(e))+"\n" for e in (first,last)).encode())
    return row


def evaluate(out):
    out.mkdir(exist_ok=True,parents=True)
    records=[select(n,i) for n in SIZES for i in range(40)]
    (out/"UC4E_later_births.jsonl").write_text("".join(compact(r)+"\n" for r in records))
    rows=[]
    for mode in MODES:
        for rec in records:
            for a,c,s,y in starts(rec):
                for rep in range(REPS):
                    events=[]
                    if mode=="null":
                        row=null_case(s,c,y,rep)
                    else:
                        row=simulate(s,c,y,rep,mode,events)
                    if mode!="natural":
                        assert all((row[f"state{h}"]=="core")==bool(row[f"used{h}"])==(mode=="positive") for h in (16,48))
                    third=row["third"]
                    before=0<third<=16 and (row["departure"]<0 or third<row["departure"])
                    cause=events[third-1][2] if before else ""
                    if before:
                        assert events[third-1][4]!=c["w"]
                    rows.append(dict(world=rec["world"],arm=a,mode=mode,rep=rep,
                                     external_third=cause,**row))
        print(mode,len(rows),flush=True)
    with gzip.open(out/"UC4E_later_paths.csv.gz","wt",newline="") as stream:
        writer=csv.DictWriter(stream,fieldnames=list(rows[0]),lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    result={}
    for a in ARMS:
        for m in MODES:
            g=[r for r in rows if r["arm"]==a and r["mode"]==m]
            assert len(g)==REPS*sum(("free" if a=="free" else "pair") in rec["found"] for rec in records)
            result[a+"/"+m]=dict(total=len(g),states16=dict(Counter(r["state16"] for r in g)),
                states48=dict(Counter(r["state48"] for r in g)),used16=sum(r["used16"] for r in g),
                used48=sum(r["used48"] for r in g),third16=sum(0<=r["third"]<=16 for r in g),
                external_third=dict(Counter(r["external_third"] for r in g if r["external_third"])))
    diffs=[]
    for rec in records:
        if "pair" not in rec["found"]:
            continue
        group=[r for r in rows if r["world"]==rec["world"] and r["mode"]=="natural"]
        counts=Counter(r["arm"] for r in group if r["state16"]=="core")
        diffs.append(dict(world=rec["world"],n=rec["n"],help=counts["help"],other=counts["other"],
                          delta=(counts["help"]-counts["other"])/REPS))
    write_csv(out/"UC4E_later_worlds.csv",diffs)
    strata=[[r["delta"] for r in diffs if r["n"]==n] for n in SIZES]
    rng=random.Random(16122026)
    total=len(diffs)
    boot=sorted(sum(sum(rng.choices(g,k=len(g))) for g in strata if g)/total for _ in range(20000))
    pos=sum(r["delta"]>0 for r in diffs)
    neg=sum(r["delta"]<0 for r in diffs)
    p=sign_test(pos,neg)
    censored=sum(r["state48"]=="cap" for r in rows)
    verdict=("insufficient" if total<40 or censored else "supported" if boot[499]>0 and p<=0.05 else "not_demonstrated")
    analysis=dict(worlds=total,by_size=[len(g) for g in strata],censored=censored,verdict=verdict,
                  difference=sum(r["delta"] for r in diffs)/total,interval=[boot[499],boot[19499]],
                  signs=[pos,total-pos-neg,neg],p=p)
    sources=["Tools/uc4e_later.py","Tools/uc4e.py","Documentation/Program/UC4E_extension.md"]
    output=dict(metrics=result,analysis=analysis,sources={s:sha((ROOT/s).read_bytes()) for s in sources})
    (out/"UC4E_later.json").write_text(json.dumps(output,indent=2,sort_keys=True)+"\n")
    print(analysis,flush=True)


if __name__=="__main__":
    evaluate(Path(sys.argv[1]))
