"""Select new UC3 worlds with two real score losses, before measuring transport."""
import gzip
import random
import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from Tools.uc4s_select import alternatives, initialize, dump_state, law, localize, profile, core
from Tools.uc4u_observe import compact, sha, restore
from Tools.uc4w_measure import probe, verify_profile
from Tools.local_change_candidate import _moves_at, _apply_valid_move


def stream(w,tag):
    return random.Random(int(sha(f"UC4X/{w}/{tag}".encode())[:16],16))


def fast_step(s,r):
    # UC3 screening only. Same draws and sorted choices, skip graph-wide validation.
    j=r.randrange(len(s.units))
    v=s.units[j]
    g=s.adjacency
    t=r.randrange(8)
    if t<4:
        choices=_moves_at(s,v)
        if choices:
            x,a=r.choice(choices)
            _apply_valid_move(s,j,x,a)
            return law.StepEvent(True,"slide",j,v,x,a,None,None,"slide")
    else:
        ns=law._collapse_neighbors(s,v) if t in (5,6) else sorted(g[v])
        if ns:
            x=r.choice(ns)
            if t==4:
                y=s.next_node_id
                s.next_node_id+=1
                g[y]={v,x}
                g[v].add(y)
                g[x].add(y)
                x=y
            elif t==7:
                g[v].remove(x)
                g[x].remove(v)
            else:
                for y in g.pop(v):
                    g[y].remove(v)
            s.units[j]=x
            s.ticks+=1
    s.attempts+=1


def candidates(s,e,check):
    g=s.adjacency
    u,x,a=e.source,e.target,e.carried
    ds=sorted(g[u]&g[x]&set(s.units))
    if not ds:
        return
    for b,_ in alternatives(s,e):
        if len(g[b])<2:
            continue
        p,j=localize(s,u,e.unit_index)
        pair=[law.clone_state(p) for _ in range(2)]
        for h,v in zip(pair,(a,b)):
            law.apply_event(h,j,"slide",u,v)
        for d in ds:
            z=(u,x,[(d,u),(d,x)])
            if [probe(h,z,check) for h in pair] not in ([1,3],[2,3]):
                continue
            for i,v in enumerate(pair[0].units):
                if i==j or (v==d and pair[0].units.count(d)==1):
                    continue
                for t in sorted(pair[0].adjacency[v]&pair[1].adjacency[v]):
                    if {v,t}<={u,x,d}:
                        continue
                    post=[law.clone_state(h) for h in pair]
                    for h in post:
                        law.apply_event(h,i,"cut",t)
                    if any(probe(h,z,check)!=0 for h in post):
                        continue
                    if core(post[0])!=core(post[1]) or profile(post[0])!=profile(post[1]):
                        continue
                    for h in post:
                        law.apply_event(h,j,"cut",x)
                    if verify_profile(post[0])==verify_profile(post[1]):
                        yield (d,b,i,t)


def one(n,i,check=False):
    seed=309016000000+n*100000+i
    w=f"x{n}-{i:05d}"
    row=dict(world=w,n=n,seed=seed,block=i//32768)
    s,r,_=initialize(dict(n=n,seed=seed,units=n//4,role="candidate"))
    while s.ticks<4*n and s.attempts<4096 and any(s.adjacency[v] for v in s.units):
        e=law.attempt_step(s,r) if check else fast_step(s,r)
        if not e or not e.changed or e.kind!="slide" or len(s.adjacency[e.carried])!=1:
            continue
        opts=sorted(candidates(s,e,check))
        if opts:
            d,b,k,t=stream(w,"pick").choice(opts)
            row.update(u=e.source,x=e.target,a=e.carried,actor=e.unit_index,d=d,b=b,
                       cut=[k,t],options=opts,state=dump_state(s))
            break
    return dict(**row,ticks=s.ticks,attempts=s.attempts,end=sha(compact(dump_state(s)).encode()))


if __name__=="__main__":
    if not __debug__ or law.DEFAULT_WEIGHTS!=(4,1,2,1):
        raise RuntimeError("Need UC3 and assertions")
    folder=Path(sys.argv[1])
    folder.mkdir(exist_ok=False)
    with gzip.open(folder/"UC4X_starts.jsonl.gz","wt") as f:
        for b in range(2):
            for n in (32,64):
                count=0
                for i in range(b*32768,(b+1)*32768):
                    rec=one(n,i)
                    if "cut" in rec or i%1024==0:
                        assert compact(one(n,i,True))==compact(rec)
                    count+=int("cut" in rec)
                    f.write(compact(rec)+"\n")
                print(b,n,count,flush=True)
