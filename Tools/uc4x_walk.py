"""UC4X same-actor temporal walks, with a second legal loss at arrival."""
from Tools.sample_uc4x import stream, law, core, probe, verify_profile
from Tools.run_uc4s import setup


def injured(r):
    u,x,d=r["u"],r["x"],r["d"]
    states=setup(r)
    z=u,x,[(d,u),(d,x)]
    out=[]
    for label,expected in (("undo",(1,2)),("swap",(3,))):
        h,j,k,_=states[label]
        assert probe(h,z) in expected and probe(h,z)==probe(h,z,True)
        i,t=r["cut"]
        assert i!=j and {h.units[i],t}-{u,x,d}
        law.apply_event(h,i,"cut",t)
        assert d in h.units and probe(h,z)==probe(h,z,True)==0
        out.append((h,j,h.units.index(d)))
    a,b=(v[0] for v in out)
    assert core(a)==core(b) and verify_profile(a)==verify_profile(b)
    for h,j,k in out:
        law.apply_event(h,j,"cut",x)
        assert h.units[j]==x and h.units[k]==d and {u,x}<=h.adjacency[d]
    assert verify_profile(a)==verify_profile(b) and a.units==b.units
    return out


def linked(s,u,x):
    todo=[u]
    seen={u}
    for v in todo:
        for t in s.adjacency[v]-seen:
            seen.add(t)
            todo.append(t)
    return x in seen


def stages(h,j,k,r,mode,phase):
    u,x,d=r["u"],r["x"],r["d"]
    if mode=="free":
        return None
    if mode=="null" or (mode=="single" and phase):
        return [(j,"bud",x if phase else d),(j,"collapse",d if phase else x)]*24
    y=h.next_node_id
    if not phase:
        return [(k,"bud",x),(k,"cut",d),(k,"bud",u),
                (j,"slide",d,y),(j,"slide",u,y)]
    g=h.units[k]
    return [(j,"slide",x,g),(k,"bud",x),(k,"cut",g),
            (j,"slide",g,y),(j,"slide",u,y)]


def walk(s,j,k,r,rep,mode,phase,ban=None):
    u,x=r["u"],r["x"]
    ends={u,x}
    g=s.adjacency
    plan=stages(s,j,k,r,mode,phase)
    rng=stream(r["world"],("next" if phase else "first")+f"/{rep}")
    tracks={i:[v] for i,v in enumerate(s.units) if v in ends and (phase or i==j)}
    events=[]
    start=s.attempts
    def finish(stop,**fields):
        return dict(stop=stop,events=events,attempts=s.attempts-start,**fields)
    if not linked(s,u,x):
        return finish("split")
    while len(events)<48:
        if not any(g[v] for v in s.units):
            return finish("isolated")
        if s.attempts-start>=16384:
            raise RuntimeError("unresolved")
        e=law.apply_event(s,*plan[len(events)]) if plan else law.attempt_step(s,rng)
        if not e.changed:
            continue
        i,a,b=e.unit_index,e.source,e.target
        events.append([i,e.kind,a,b,e.carried])
        if not ends<=g.keys():
            return finish("endpoint")
        if x in g[u] or (ban is not None and ban in g[u]):
            return finish("restored")
        if i!=j and not phase:
            continue
        tr=tracks.get(i)
        if tr:
            assert tr[-1]==a
            tr.append(b)
            if b in ends and b!=tr[0]:
                assert len(tr)>=3
                return finish("hit",actor=i,route=tr,
                              standing=all(l in g.get(v,()) for l,v in zip(tr,tr[1:])),
                              newborn=any(v>=r["state"]["next_node_id"] for v in tr))
        if b in ends:
            tracks[i]=[b]
    return finish("limit")


def trial(state,r,rep,mode):
    start,j,k=state
    h=law.clone_state(start)
    u,x=r["u"],r["x"]
    first=walk(h,j,k,r,rep,mode,0)
    result=dict(first=first)
    if first["stop"]!="hit":
        return result
    v=first["route"][-2]
    if v not in h.adjacency[u]:
        return result
    if mode=="free":
        result["sham"]=walk(law.clone_state(h),j,k,r,rep,mode,1)
    law.apply_event(h,j,"cut",v)
    result["cut"]=[j,u,v]
    result["next"]=walk(h,j,k,r,rep,mode,1,v)
    return result


def measures(t,j):
    a,b=t["first"],t.get("next",{})
    win=b.get("stop")=="hit"
    hit=a["stop"]=="hit"
    return dict(first=hit,second=win,standing=a.get("standing",False),
                cut=bool(b),linked=bool(b) and b["stop"]!="split",
                sham=t.get("sham",{}).get("stop")=="hit",same=win and b["actor"]==j,
                new1=a.get("newborn",False),new2=b.get("newborn",False),
                second_standing=win and b["standing"],two=hit and len(a["route"])==3,
                hit12=hit and len(a["events"])<=12,hit24=hit and len(a["events"])<=24)
