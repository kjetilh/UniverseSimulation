"""UC4W descriptive checks. Run after the locked analyses. No new gates."""
from collections import Counter,defaultdict
from dataclasses import astuple
from pathlib import Path
import gzip
import json
import random
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from Tools.uc4w_measure import law,stream,probe
from Tools.uc4u_observe import localize,restore,sha,compact
from Tools.uc4v_hazard import weight
from Tools.uc4w_routes import routes
from Tools.uc4u_observe import live


def bypass(s,z):
    a,b,tests=z
    for t in tests:
        todo=[a]
        seen=set(todo)
        for v in todo:
            for w in s.adjacency[v]:
                if w in seen or {v,w}=={a,b} or {v,w}==set(t):
                    continue
                seen.add(w)
                todo.append(w)
        if b not in seen:
            return False
    return True


def initial(r,m,arm,kind):
    s,j=localize(restore(r["state"]),r["u"],r["actor"])
    law.apply_event(s,j,"slide",r["u"],r["chosen"] if arm=="swap" else r["a"])
    if kind=="R":
        u,x,d=r["u"],r["x"],r["d"]
        actor=m["R"]["actor"]
        source,t=m["R"]["cut"]
        assert s.units[actor]==source
        law.apply_event(s,actor,"cut",t)
        z=(u,x,[(d,u),(d,x)])
        assert probe(s,z,True)==m["R"]["after"]
    else:
        h,v,t=m["S"]
        z=(h,v,[(v,t)])
        assert probe(s,z,True)==0
    return s,z


def bud_probability(s,z,r):
    # Sum the exact first-success bud hazard, using the original UC3 weights.
    total=Counter()
    den=weight(s)
    goal=2**len(z[2])-1
    for i,h in enumerate(s.units):
        for a in sorted(s.adjacency[h]):
            t=law.clone_state(s)
            law.apply_event(t,i,"bud",a)
            if probe(t,z,True)==goal:
                edge={h,a}
                key="center" if edge=={r["u"],r["x"]} else "triangle" if r["d"] in edge and edge & {r["u"],r["x"]} else "B" if r["chosen"] in edge and edge & {r["u"],r["x"]} else "A" if r["a"] in edge and edge & {r["u"],r["x"]} else "other"
                total["bud_p_sum"]+=1/(den*len(s.adjacency[h]))
                total["p_"+key]+=1/(den*len(s.adjacency[h]))
    return total


def examine(d,pre):
    def path(s):
        return d/(pre+s)
    meta=json.loads(path("cases.json").read_bytes())
    starts={r["world"]:r for b in (0,1) for r in map(json.loads,path(f"{b}_starts.jsonl").open()) if "chosen" in r}
    assert starts.keys()==meta.keys()
    tally=defaultdict(Counter)
    worlds=defaultdict(lambda:defaultdict(Counter))
    cache={}
    events={}
    for row in map(json.loads,gzip.open(path("paths.jsonl.gz"))):
        if row["mode"]!="free":
            continue
        w,k,i=row["world"],row["kind"],row["i"]
        r=starts[w]
        for obs,arm in zip(row["paths"],("undo","swap")):
            label=k+"_"+arm
            key=w,label
            c=tally[label]
            q=worlds[k][w]
            if key not in cache:
                base,z=cache[key]=initial(r,meta[w],arm,k)
                c["worlds"]+=1
                c.update(bud_probability(base,z,r))
            base,z=cache[key]
            c["trials"]+=1
            first=obs["first"]
            target=3 if k=="R" else 1
            seq=obs["seq"]
            if len(seq)>=12 and seq[11]==target:
                c["at12"]+=1
                q[arm+"_at12"]+=1
            if not first:
                continue
            c["hit"]+=1
            c["first"+str(first)]+=1
            c["at1"]+=int(first==1)
            event=obs["detail"]["event"]
            if event[1]=="bud":
                c["buds"]+=1
                c["bud_at1"]+=int(first==1)
                q[arm+"_bud"]+=1
            rng=stream(w,f"{k}/{i}")
            s=law.clone_state(base)
            bypass_seen=False
            steps=[]
            trace=[]
            for _ in range(obs["attempts"]):
                e=law.attempt_step(s,rng)
                trace.append(astuple(e))
                if not e.changed:
                    continue
                steps.append(astuple(e))
                if len(steps)<=12 and probe(s,z,True)==target and bypass(s,z):
                    if not bypass_seen:
                        c["bypass_ever"]+=1
                        q[arm+"_bypass"]+=1
                        bypass_seen=True
                if len(steps)!=first:
                    continue
                assert list(steps[-1])==event and probe(s,z,True)==target
                c["bypass_first"]+=int(bypass(s,z))
                if k=="R" and e.kind=="bud":
                    edge={e.source,e.carried}
                    if edge & {r["u"],r["x"]} and r["chosen"] in edge:
                        c["bud_B"]+=1
                    if r["chosen"] in edge:
                        c["touch_B"]+=1
                if k=="R" and r["d"] in s.units:
                    outcomes=[]
                    for y in z[:2]:
                        p=law.clone_state(s)
                        law.apply_event(p,p.units.index(r["d"]),"cut",y)
                        outcomes.append(live(p,*z[:2]))
                    c["legal_hits"]+=all(outcomes)
                    assert all(outcomes)
                if k=="S" and obs["detail"]["occupied"]:
                    v,t=z[2][0]
                    outcomes=[]
                    for y,e2 in ((v,t),(t,v)):
                        if y not in s.units:
                            continue
                        p=law.clone_state(s)
                        law.apply_event(p,p.units.index(y),"cut",e2)
                        outcomes.append(live(p,*z[:2]))
                    c["legal_hits"]+=any(outcomes)
                    c["all_legal"]+=all(outcomes)
                if e.kind!="bud":
                    continue
                p=law.clone_state(s)
                # Collapse back to the source on a copy. This restores the actor too.
                law.apply_event(p,e.unit_index,"collapse",e.source)
                score=probe(p,z,True)
                assert score==(seq[first-2] if first>1 else probe(base,z,True))
                c["stays_after_undo"]+=int(score==target)
                c["on_target_edge"]+=int({e.source,e.carried}==set(z[:2]))
                if (label not in events and first>=2 and seq[first-1:first+2]==[target]*3
                        and {e.source,e.carried}==set(z[:2])):
                    events[label]=dict(world=w,i=i,first=first,seq=seq,event=event,
                                       u=r["u"],x=r["x"],d=r["d"],probe=z,case=meta[w].get(k))
            assert sha(compact(trace).encode())==obs["trace"]
    for label,c in tally.items():
        c["bud_p"]=c["bud_p_sum"]/c["worlds"]
        for tag in ("center","A","B","triangle","other"):
            c["p_"+tag]=c["p_"+tag]/c["worlds"]
    for k in ("R","S"):
        for w,v in meta.items():
            if k in v:
                worlds[k][w]["selected"]=1
    diagnostic={}
    for k,ws in worlds.items():
        for m in ("at12","bud","bypass"):
            g=[[] for _ in range(4)]
            for w,c in sorted(ws.items()):
                j=2*meta[w]["block"]+int(meta[w]["n"]==64)
                g[j].append((c["swap_"+m]-c["undo_"+m])/32)
            rng=random.Random(29122641)
            draws=sorted(sum(sum(rng.choices(v,k=len(v))) for v in g if v)/len(ws) for _ in range(20000))
            diagnostic[k+"_"+m]=dict(diff=sum(map(sum,g))/len(ws),interval=[draws[249],draws[19749]])
    decomposition={}
    for k,ws in worlds.items():
        pieces=Counter()
        for w in sorted(ws):
            pair=[cache[w,k+"_"+arm][0] for arm in ("undo","swap")]
            pieces.update(routes(pair,cache[w,k+"_swap"][1]))
        for arm in ("swap","undo"):
            total=sum(v for name,v in pieces.items() if name.endswith("_"+arm))
            assert abs(total-tally[k+"_"+arm]["bud_p_sum"])<1e-11
        decomposition[k]={name:v/len(ws) for name,v in pieces.items()}
    if "w32-0015" in meta:
        w="w32-0015"
        case={}
        for arm in ("swap","undo"):
            base,z=cache[w,"R_"+arm]
            s=law.clone_state(base)
            event=law.apply_event(s,0,"bud",11)
            case[arm]=dict(before=probe(base,z),after=probe(s,z),bypass=bypass(s,z),event=astuple(event),
                           edges=sorted(law.edge_set(base)),units=base.units)
        events["illustration"]=case
    return dict(summary=tally,examples=events,exploratory=diagnostic,first_bud=decomposition)


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Use assertions")
    folder=Path(sys.argv[1])
    print(json.dumps([examine(folder,n) for n in ("UC4W_","UC4W_rep_")],indent=2,sort_keys=True))
