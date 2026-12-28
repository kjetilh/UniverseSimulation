"""UC4U law-based observers. The injury oracle works exclusively on copies."""
from collections import Counter
from dataclasses import astuple
import hashlib
import random
from Tools.run_uc4s import law, active_core, compact, sha, restore, localize, profile, core
from Tools.verify_uc4s import project, active_cores, log, pack, initialize
from Tools.run_uc4t import predict, support

TIMES = (1,6,12,24)


def seed(w,mode,i):
    return int(sha(f"UC4U/{w}/{mode}/{i}".encode())[:16],16)


def original(r):
    s,rng,_ = initialize(dict(n=r["n"],units=r["n"]//4,role="candidate",seed=r["seed"]))
    h=hashlib.sha256()
    for _ in range(r["attempts"]):
        e=law.attempt_step(s,rng)
        log(h,e)
    assert compact(pack(s))==compact(r["state"]) and h.hexdigest()==r["trace"]
    assert (e.source,e.target,e.carried,e.unit_index)==tuple(r[k] for k in ("u","x","a","actor"))
    return s,rng


def live(s,u,x):
    return x in s.adjacency.get(u,()) and {x,u}<=active_core(s)


def classify(r):
    s=restore(r["state"])
    u,x,a,j,d=(r[k] for k in ("u","x","a","actor","d"))
    g=s.adjacency
    moves=law.admissible_moves(s,j)
    opts=[b for t,b in moves if t==u]
    assert set(opts)==g[x]-g[u]-{u} and a in opts
    z=sum(4*bool(law.admissible_moves(s,i))+2*bool(g[v])+2*bool(law._collapse_neighbors(s,v))
          for i,v in enumerate(s.units))
    manual=0
    for v in s.units:
        ns=g[v]
        manual+=2*bool(ns)+4*any(l!=m and l not in g[m] for l in ns for m in ns)
        if len(ns)==2 and s.units.count(v)==1:
            l,m=ns
            manual+=2*int(l in g[m])
    assert z==manual
    starts,scores,matched={},{},[]
    for b in [a]+sorted(set(opts)-{a}):
        h,k=localize(law.clone_state(s),u,j)
        law.apply_event(h,k,"slide",u,b)
        assert live(h,u,x)
        starts[b]=(h,k)
        scores[b]=0
        for v in (u,x):
            t=law.clone_state(h)
            law.apply_event(t,t.units.index(d),"cut",v)
            scores[b]+=int(live(t,u,x))
        if b!=a:
            undo=starts[a][0]
            f=support(dict(r,b=b),undo)
            for arm,opt in (("undo",a),("swap",b)):
                assert scores[opt]==sum(predict(f,arm,side) for side in ("u","x"))
            if len(g[b])>1 and core(h)==core(undo) and profile(h)==profile(undo):
                matched.append(b)
    assert r["b"] in matched
    fav=[b for b in opts if scores[b]>scores[a]]
    return dict(world=r["world"],n=r["n"],M=len(moves),Z=z,A=a,F=len(fav),K=len(opts),
                scores=scores,matched=matched,fav=fav),starts


def draw(s,r,rng,reverse=False):
    j,u=r["actor"],r["u"]
    h=law.clone_state(s)
    digest=hashlib.sha256()
    for i in range(16384):
        e=law.attempt_step(h,rng)
        if reverse:
            log(digest,e)
        else:
            digest.update((compact(astuple(e))+"\n").encode())
        if e.changed:
            if reverse:
                is_return=(h.units[j]==u and e.kind=="slide" and e.source==r["x"])
            else:
                is_return=(e.unit_index==j and e.kind=="slide" and e.target==u)
            return dict(b=e.carried if is_return else -1,attempts=i+1,trace=digest.hexdigest()),h
    raise RuntimeError("unresolved choice")


def path(r,start,b,mode,rng,reverse):
    base,j=start
    s=law.clone_state(base)
    u,x,a=(r[k] for k in ("u","x","a"))
    others=sorted(s.adjacency[x]-s.adjacency[u]-{u}) if b==a else [b]
    # With undo, X may also have exclusive neighbours outside the matched set.
    assert others
    pairs={v:((u,a),(x,v)) if b==a else ((x,a),(u,v)) for v in others}
    kept=set(others)
    used=set()
    t=attempts=0
    late=lost=False
    last=0
    digest=hashlib.sha256()
    plan=[]
    if mode=="null":
        plan=[("cut",x)]+[("bud",r["d"]),("collapse",x)]*12
    if mode=="positive":
        plan=[("bud",x),("bud",u),("collapse",u)]+[("bud",x),("collapse",u)]*11
    complete={}
    history=[]
    while t<24 and any(s.adjacency[v] for v in s.units):
        if attempts>=16384:
            raise RuntimeError("unresolved continuation")
        e=law.apply_event(s,j,*plan[t]) if plan else law.attempt_step(s,rng)
        attempts+=1
        if reverse:
            log(digest,e)
        else:
            digest.update((compact(astuple(e))+"\n").encode())
        if not e.changed:
            continue
        t+=1
        g=s.adjacency
        if reverse:
            c=active_cores(s)
            ok=u in c and x in c and c[u]==c[x] and u in g.get(x,())
            edges=law.edge_set(s)
            history.append((ok,edges,e))
            continue
        if last==t-1 and live(s,u,x):
            last=t
        if e.kind in ("cut","collapse") and {u,x}.intersection((e.source,e.target,e.carried)):
            lost=True
        if t>12 and {e.source,e.target}=={u,x}:
            late=True
        for v,es in pairs.items():
            m,n=es[1]
            if not lost and {e.source,e.target}=={m,n} and v not in complete.get("gone",set()):
                used.add(v)
            if n not in g.get(m,()):
                complete.setdefault("gone",set()).add(v)
            if any(q not in g.get(p,()) for p,q in es):
                kept.discard(v)
        if t in TIMES:
            complete[t]=sorted(kept) if last==t else []
    if reverse:
        last=next((i for i,(ok,_,_) in enumerate(history) if not ok),t)
        late=any((e.source,e.target) in ((u,x),(x,u)) for _,_,e in history[12:])
        for v,es in pairs.items():
            left,right=(tuple(sorted(edge)) for edge in es)
            for ok,edges,e in history:
                if e.kind in ("collapse","cut") and {u,x}.intersection((e.source,e.target,e.carried)):
                    break
                if right not in edges:
                    break
                if tuple(sorted((e.source,e.target)))==right:
                    used.add(v)
                    break
            for tick in TIMES:
                if last>=tick and all(left in edges and right in edges for _,edges,_ in history[:tick]):
                    complete.setdefault(tick,[]).append(v)
    return dict(attempts=attempts,ticks=t,trace=digest.hexdigest(),last=last,
                traffic=int(last==24 and late),used=sorted(used),
                **{f"pattern{k}":complete.get(k,[]) for k in TIMES})
