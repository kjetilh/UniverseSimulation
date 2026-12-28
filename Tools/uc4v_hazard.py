"""UC4V two-success probability at a living start, with independent checks."""
from collections import Counter
from Tools.uc4u_observe import law, active_cores, support, predict


def weight(s):
    g=s.adjacency
    value=0
    for h in s.units:
        ns=g[h]
        if not ns:
            continue
        value+=2
        if any(ns-{n}-g[n] for n in ns):
            value+=4
        if len(ns)==2 and s.units.count(h)==1:
            a,b=ns
            value+=2*(a in g[b])
    ref=sum(2*bool(g[h])+4*bool(law.admissible_moves(s,i))+
            2*bool(law._collapse_neighbors(s,h)) for i,h in enumerate(s.units))
    assert value==ref
    return value


def score(graph,u,x,d):
    result=0
    for v in (u,x):
        h=law.clone_state(graph)
        law.apply_event(h,h.units.index(d),"cut",v)
        keep=active_cores(h)
        result+=int(x in h.adjacency[u] and u in keep and x in keep and keep[u]==keep[x])
    return result


def moves(s,i):
    g=s.adjacency
    ns=g[s.units[i]]
    opts={(t,b) for t in ns for b in ns-g[t]-{t}}
    assert opts==set(law.admissible_moves(s,i))
    return opts


def measure(s,ends,old):
    # q[0..2] by novelty, q[3] positive, q[4] null, q[5] fresh leaf departure.
    g=s.adjacency
    u,x=ends
    ds=sorted(g[u]&g[x]&set(s.units))
    q=[0.0]*6
    targets={}
    if not ds:
        return q,targets,ds
    z=None
    for i,h in enumerate(s.units):
        if h not in ends:
            continue
        y=x if h==u else u
        leaves=sorted(a for a in g[h] if len(g[a])==1)
        if not leaves:
            continue
        if z is None:
            z=weight(s)
        out=moves(s,i)
        p=4/(z*len(out))
        for c in leaves:
            assert (y,c) in out
            if c not in old:
                q[5]+=p
            after=law.clone_state(s)
            law.apply_event(after,i,"slide",y,c)
            back=moves(after,i)
            den=weight(after)*len(back)
            options=sorted(e for t,e in back if t==h)
            assert c in options
            scores={}
            for e in [c]+[v for v in options if v!=c]:
                r=law.clone_state(after)
                law.apply_event(r,i,"slide",h,e)
                scores[e]=[score(r,h,y,d) for d in ds]
                if e==c:
                    assert r.adjacency==s.adjacency and r.units==s.units
                else:
                    for j,d in enumerate(ds):
                        f=support(dict(u=h,x=y,a=c,b=e,d=d),s)
                        for arm,k in (("undo",c),("swap",e)):
                            assert scores[k][j]==sum(predict(f,arm,side) for side in ("u","x"))
            for j,d in enumerate(ds):
                good=[e for e in options if scores[e][j]>scores[c][j]]
                fresh=[e for e in good if c not in old and e not in old]
                # Null returns c. Positive forces a favorable fresh E if feasible.
                for pos,choice in ((4,c),(3,fresh[0] if fresh else c)):
                    ok=choice not in old and c not in old and scores[choice][j]>scores[c][j]
                    q[pos]+=p*int(ok)/len(ds)
                for e in good:
                    k=len({c,e}-old)
                    targets[(i,c,e,d)]=k
                    q[k]+=p*(4/den)/len(ds)
    assert q[4]==0 and 0<=q[2]<=q[3]+1e-14 and q[3]<=q[5]+1e-14
    assert sum(q[:3])<=1+1e-14
    return q,targets,ds


def calibrate():
    results={}
    for pos in (False,True):
        edges=[(0,1),(1,2),(2,0),(0,3),(1,4),(4,5),(6,1)]+([(5,6)] if pos else [])
        s=law.make_state(range(7),edges,[0,2])
        for old in ({7,8},{3,4}):
            q,opts,_=measure(s,(0,1),old)
            if not pos:
                assert not opts and sum(q[:5])==0
            elif 3 in old:
                assert sorted(opts.values())==[0,1] and q[2]==0
            else:
                assert sorted(opts.values())==[2,2] and abs(q[2]-1/225)<1e-12
                assert abs(q[3]-.1)<1e-12
            results[f"{int(pos)}-{int(3 in old)}"]=q
    return results
