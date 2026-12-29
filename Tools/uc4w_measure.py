"""Same paired probes for known references and unforced UC3 histories."""
from collections import Counter,deque
from Tools.sample_uc4w import stream
from Tools.uc4u_observe import law,active_cores,classify,profile,core,original
from Tools.verify_uc4s import profile as verify_profile


def retained(s,a,b,remove=()):
    # Restrict to the component of a and peel leaves by degree queue.
    g=s.adjacency
    if b not in g.get(a,()):
        return False
    todo=[a]
    adj={}
    while todo:
        v=todo.pop()
        if v in adj:
            continue
        ns=set(g[v])
        for l,r in remove:
            if l==v:
                ns.discard(r)
            if r==v:
                ns.discard(l)
        adj[v]=ns
        todo.extend(ns-adj.keys())
    if not set(s.units).intersection(adj):
        return False
    q=deque(v for v in adj if len(adj[v])<2)
    while q:
        v=q.popleft()
        if v in (a,b):
            return False
        for t in adj.pop(v):
            adj[t].remove(v)
            if len(adj[t])==1:
                q.append(t)
    return True


def independent(s,a,b,remove=()):
    g={k:set(ns) for k,ns in s.adjacency.items()}
    for l,r in remove:
        if l in g and r in g:
            g[l].discard(r)
            g[r].discard(l)
    if b not in g.get(a,()):
        return False
    h=law.GrowthState(g,list(s.units),s.ticks,s.attempts,s.next_node_id)
    keep=active_cores(h)
    return a in keep and b in keep and keep[a]==keep[b]


def load_pair(r):
    original(r)
    m,starts=classify(r)
    assert r["chosen"] in set(m["fav"]) & set(m["matched"])
    pair=[starts[b][0] for b in (r["a"],r["chosen"])]
    j=starts[r["a"]][1]
    assert starts[r["chosen"]][1]==j and pair[0].units==pair[1].units
    assert verify_profile(pair[0])==verify_profile(pair[1])
    return pair,j


def probe(s,z,check=False):
    a,b,tests=z
    g=s.adjacency
    if any(t not in g.get(v,()) for v,t in tests):
        return -1
    fn=independent if check else retained
    if not fn(s,a,b):
        return -1
    return sum(1<<i for i,edge in enumerate(tests) if fn(s,a,b,[edge]))


def prepare(r):
    pair,j=load_pair(r)
    u,x,a,b,d=[r[k] for k in ("u","x","a","chosen","d")]
    w=r["world"]
    z=(u,x,[(d,u),(d,x)])
    before=[probe(s,z) for s in pair]
    assert before==[probe(s,z,True) for s in pair]
    assert before[0] in (0,1,2) and before[1]==3
    meta=dict(before=before)
    plans={}
    valid=[]
    counts=Counter()
    for i,v in enumerate(pair[0].units):
        if j==i or (v==d and pair[0].units.count(d)==1):
            continue
        for t in sorted(pair[0].adjacency[v]&pair[1].adjacency[v]):
            if {v,t}<={u,x,d}:
                continue
            post=[]
            for s in pair:
                p=law.clone_state(s)
                law.apply_event(p,i,"cut",t)
                post.append(p)
            scores=[probe(p,z) for p in post]
            assert scores==[probe(p,z,True) for p in post]
            counts[str(scores)]+=1
            if scores[0]==scores[1] and scores[0] in (0,1,2):
                valid.append((i,t))
    meta.update(cuts=counts,valid=valid)
    if valid:
        i,t=stream(w,"R").choice(valid)
        post=[law.clone_state(s) for s in pair]
        for p in post:
            law.apply_event(p,i,"cut",t)
        v=pair[0].units[i]
        meta["R"]=dict(actor=i,cut=[v,t],after=probe(post[0],z),
                       match=core(post[0])==core(post[1]) and profile(post[0])==profile(post[1]))
        plans["R"]=(post,z,j)
    triples=[]
    weak=[]
    for h in sorted((u,x)):
        for v in sorted((pair[0].adjacency[h]&pair[1].adjacency[h])-{u,x,d,a,b}):
            for t in sorted((pair[0].adjacency[v]&pair[1].adjacency[v])-{u,x,d,a,b}):
                z=(h,v,[(v,t)])
                scores=[probe(p,z) for p in pair]
                assert scores==[probe(p,z,True) for p in pair]
                if min(scores)<0:
                    continue
                triples.append([h,v,t,*scores])
                if scores==[0,0]:
                    weak.append((h,v,t))
    meta["triples"]=triples
    if weak:
        h,v,t=stream(w,"S").choice(weak)
        meta["S"]=[h,v,t]
        plans["S"]=(pair,(h,v,[(v,t)]),j)
    return plans,meta


def controls(s,z,j,pos):
    h,v,_=z
    p=law.clone_state(s)
    actions=[]
    def step(kind,t):
        actions.append(law.apply_event(p,j,kind,t))
        return probe(p,z)
    seq=[]
    if p.units[j]!=h:
        if pos:
            seq.extend([step("bud",h),step("bud",h),step("collapse",h)])
        else:
            seq.append(step("cut",h))
    seq.append(step("bud" if pos else "cut",v))
    return seq,actions


def first(seq,target):
    for t,m in enumerate(seq,1):
        if m==-1 or t>12:
            break
        if m==target:
            return t
    return 0
