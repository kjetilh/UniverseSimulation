"""UC4S selection. Observe natural departures without drawing any follow-up."""
from dataclasses import astuple
import hashlib
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from Tools import local_growth_candidate as law
from Tools.run_local_growth_candidate import initialize
from Tools.run_uc3g import compact, dump_state
from Tools.uc4e import localize
from Tools.local_growth_observer import _region


def core(s):
    return set(_region(s.adjacency, set(s.adjacency))["core_nodes"])


def profile(s):
    g = s.adjacency
    return [(len(law._collapse_neighbors(s,h)),len(g[h]),
             sum(len(g[h] - g[v])-1 for v in g[h])) for h in sorted(set(s.units))]


def alternatives(s,e):
    u,x,a,j = e.source,e.target,e.carried,e.unit_index
    g = s.adjacency
    opts = g[x] - g[u] - {u,a}
    if not opts:
        return
    p,k = localize(s,u,j)
    h = law.clone_state(p)
    law.apply_event(h,k,"slide",u,a)
    common = core(h)
    if not {u,x} <= common:
        return
    score = profile(h)
    for b in sorted(opts):
        if g[a] - {x,b} == g[b] - {x,a} and s.units.count(a)==s.units.count(b):
            continue
        q = law.clone_state(p)
        law.apply_event(q,k,"slide",u,b)
        if core(q)==common and profile(q)==score:
            yield b,sorted((g[u]-{x}) & set(s.units))


def find(n,i,pilot=False):
    seed = (309012000000 if pilot else 309013000000)+1000*n+i
    name = f"s{n}-{i:04d}"
    rng2 = random.Random(seed+10**10)
    s,rng,_ = initialize(dict(run_id=name,role="candidate",seed=seed,n=n,units=n//4))
    r = dict(n=n,world=name,seed=seed)
    h = hashlib.sha256()
    first = None
    while s.ticks<4*n and s.attempts<4096 and any(s.adjacency[v] for v in s.units):
        e = law.attempt_step(s,rng)
        h.update((compact(astuple(e))+"\n").encode())
        if not e.changed or e.kind!="slide":
            continue
        opts = list(alternatives(s,e))
        if not opts:
            continue
        if first is None:
            first=s.ticks
        b,ds = rng2.choice(opts)
        if ds:
            r.update(u=e.source,x=e.target,a=e.carried,b=b,actor=e.unit_index,
                     d=rng2.choice(ds) if ds else None,state=dump_state(s))
            break
    return dict(**r,first=first,attempts=s.attempts,ticks=s.ticks,trace=h.hexdigest())


if __name__=="__main__":
    for n in (32,64):
        rows = [find(n,i,True) for i in range(96)]
        print(n,sum(r['first'] is not None for r in rows),sum("d" in r for r in rows),
              sum(r["ticks"] for r in rows))
