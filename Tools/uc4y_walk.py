"""Repeated transport after an arrival-edge loss. Observations never resample events."""
from Tools.sample_uc4y import law, stream, component, branch, restore, capacity, profile

ARMS=("one","two")
REPS=64
LIMIT=48


def edge(a,b):
    return tuple(sorted((a,b)))


def pair(r):
    p=restore(r["state"])
    j,u,x,v=(r[k] for k in ("actor","u","x","v"))
    a,b=(branch(p,j,u,r[k]) for k in ARMS)
    assert profile(a)==profile(b) and a.units==b.units
    assert {t:len(ns) for t,ns in a.adjacency.items()}=={t:len(ns) for t,ns in b.adjacency.items()}
    for n,h in enumerate((a,b),1):
        g=h.adjacency
        assert h.units[j]==v and v in g[x] and not g[u]&{v,x}
        assert len(g[u]&g[x])==1 and g[u]&g[x]==a.adjacency[u]&a.adjacency[x]
        assert capacity(g,u,x)==n and len(component(g,x))==len(g)
    return a,b


def plan(h,r,phase,goal):
    j,x,u=(r[k] for k in ("actor","x","u"))
    v=h.units[j]
    w,=h.adjacency[x]&h.adjacency[u]
    if phase>goal:
        return [(j,"bud",min(h.adjacency[v])),(j,"collapse",v)]*(LIMIT//2)
    targets=[x,w] if phase==1 else [w,x,w]
    path=[]
    for t in targets:
        path.extend([(j,"bud",t),(j,"collapse",t)])
    y=h.next_node_id+len(targets)
    path.extend([(j,"bud",u),(j,"bud",w),(j,"bud",y),(j,"collapse",y),(j,"slide",u,y+1)])
    return path


def run(base,r,i,goal=None):
    h=law.clone_state(base)
    g=h.adjacency
    u,x=r["u"],r["x"]
    ends={x,u}
    lost={edge(u,r["v"])}
    reopened=False
    phases=[]
    for phase in range(1,4):
        visits={j:[v] for j,v in enumerate(h.units) if v in ends}
        actions=plan(h,r,phase,goal) if goal is not None else None
        rng=stream(r["world"],f"{i}/{phase}")
        start=h.attempts
        events=[]
        z=dict(events=events,stop="limit")
        phases.append(z)
        if x not in component(g,u):
            z["stop"]="split"
        else:
            while len(events)<LIMIT:
                if not any(g[v] for v in h.units):
                    z["stop"]="isolated"
                    break
                if h.attempts-start>=16384:
                    raise RuntimeError("unresolved trajectory")
                e=law.apply_event(h,*actions[len(events)]) if actions else law.attempt_step(h,rng)
                if not e.changed:
                    continue
                j,v,t=e.unit_index,e.source,e.target
                events.append([j,e.kind,v,t,e.carried])
                if not ends<=g.keys():
                    z["stop"]="endpoint"
                    break
                if x in g[u]:
                    z["stop"]="direct"
                    break
                reopened=reopened or any(a in g.get(b,()) for a,b in lost)
                if j in visits:
                    path=visits[j]
                    assert v==path[-1]
                    path.append(t)
                    if t in ends and t!=path[0]:
                        assert len(path)>=3
                        z.update(stop="hit",actor=j,route=path,strict=not reopened)
                        if phase<3:
                            force=v in g[t]
                            assert force==(e.kind=="slide")
                            if force:
                                law.apply_event(h,j,"cut",v)
                            lost.add(edge(v,t))
                            z.update(forced=force,contact=x in component(g,u))
                        break
                if t in ends:
                    visits[j]=[t]
                if e.kind=="cut" and x not in component(g,u):
                    z["stop"]="split"
                    break
        z["attempts"]=h.attempts-start
        if z["stop"]!="hit":
            break
    return phases


def metrics(phases):
    hits=[z for z in phases if z["stop"]=="hit"]
    out={}
    for k in range(1,4):
        ok=len(hits)>=k
        out[f"hit{k}"]=int(ok)
        out[f"strict{k}"]=int(ok and hits[k-1]["strict"])
        out[f"forced{k}"]=int(ok and all(z["forced"] for z in hits[:k-1]))
        out[f"same{k}"]=int(ok and len({z["actor"] for z in hits[:k]})==1)
        if k<3:
            out[f"contact{k}"]=int(ok and hits[k-1]["contact"])
            out[f"cut{k}"]=int(ok and hits[k-1]["forced"])
    return out
