"""UC4T independent selection, trajectory audit and paired decisions."""
from collections import Counter, defaultdict
import csv
import gzip
import hashlib
import json
import math
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from Tools.verify_uc4s import law, initialize, log, compact, pack, project, peel, active_cores, profile, sha


def screen(r,n,i):
    seed = 309014000000 + n*10000 + i
    assert r["world"]==f"t{n}-{i:04d}" and (r["seed"],r["n"])==(seed,n)
    rng_pick = random.Random(seed+10000000000)
    s,rng,_ = initialize(dict(n=n,units=n//4,seed=seed,role="candidate"))
    h = hashlib.sha256()
    found = None
    while s.attempts<4096 and s.ticks<4*n and any(s.adjacency[v] for v in s.units):
        e = law.attempt_step(s,rng)
        log(h,e)
        if not e.changed or e.kind!="slide":
            continue
        u,x,a,j = e.source,e.target,e.carried,e.unit_index
        if s.adjacency[a]!={x}:
            continue
        base = project(s,u)
        actor = sum(v in base.adjacency for v in s.units[:j])
        undo = law.clone_state(base)
        law.apply_event(undo,actor,"slide",u,a)
        g = undo.adjacency
        options = sorted({v for v in undo.units if v in g[u] and v in g[x]})
        if not options:
            continue
        common = peel(g)
        assert {u,x}<=common
        valid = {}
        for t,b in law.admissible_moves(base,actor):
            if t!=u or len(g[b])<2:
                continue
            swap = law.clone_state(base)
            law.apply_event(swap,actor,"slide",u,b)
            if profile(swap)!=profile(undo) or peel(swap.adjacency)!=common:
                continue
            assert undo.units==swap.units and all(len(g[v])==len(swap.adjacency[v]) for v in g)
            assert all(g[v]^swap.adjacency[v]==({a,b} if v in (u,x) else
                       {u,x} if v in (a,b) else set()) for v in g)
            valid[b] = swap
        if valid:
            b = rng_pick.choice(sorted(valid))
            d = rng_pick.choice(options)
            assert [r[k] for k in ("u","x","a","b","d","actor")]==[u,x,a,b,d,j]
            assert compact(pack(s))==compact(r["state"])
            found = dict(swap=(valid[b],actor,b),undo=(undo,actor,a))
            break
    assert (r["ticks"],r["attempts"],r["trace"])==(s.ticks,s.attempts,h.hexdigest())
    assert bool(found)==("state" in r)
    return found


def replay(r,start,side,mode,seed):
    base,j,c = start
    s = law.clone_state(base)
    u,x,d = r["u"],r["x"],r["d"]
    rng = random.Random(seed)
    h = hashlib.sha256()
    plan,pre = [],[]
    if mode=="positive":
        pre = [("bud",x),("bud",u),("collapse",u)]
        plan = [("slide",x,c),("slide",u,c)]*6
    if mode=="null":
        spare, = {r["a"],r["b"]}-{c}
        pre = [("bud",x),("collapse",u),("cut",x)]
        plan = [("bud",spare),("collapse",x)]*6
    for op in pre:
        log(h,law.apply_event(s,j,*op))
    log(h,law.apply_event(s,s.units.index(d),"cut",r[side]))
    def survives():
        live = active_cores(s)
        return u in live and x in live and live[u]==live[x] and x in s.adjacency[u]
    state = [survives()]
    events = []
    while len(events)<12 and any(s.adjacency[v] for v in s.units):
        assert s.attempts-base.attempts<16384
        e = law.apply_event(s,j,*plan[len(events)]) if plan else law.attempt_step(s,rng)
        log(h,e)
        if e.changed:
            events.append((e.source,e.target))
            state.append(survives())
    last = next((i for i,b in enumerate(state) if not b),len(state))-1
    used = (u,x) in events[6:] or (x,u) in events[6:]
    return dict(trace=h.hexdigest(),attempts=s.attempts-base.attempts,ticks=len(events),last=last,
                t0=int(state[0]),t6=int(len(state)>6 and all(state[:7])),
                t12=int(len(state)==13 and all(state)),traffic=int(last==12 and used))


def score(rows,key):
    def delta(r,side):
        return r[side+"_swap_"+key]-r[side+"_undo_"+key]
    groups = [[delta(r,"u")+delta(r,"x") for r in rows if r["n"]==n] for n in (32,64)]
    vs = sum(groups,[])
    if len(vs)<256 or min(map(len,groups))<80:
        return dict(verdict="insufficient")
    pos,neg = sum(v>0 for v in vs),sum(v<0 for v in vs)
    p = min(1,2*sum(math.comb(pos+neg,k) for k in range(min(pos,neg)+1))/2**(pos+neg))
    rng = random.Random(28122654)
    den = 16*len(vs)
    dist = sorted(sum(sum(rng.choices(g,k=len(g))) for g in groups)/den for _ in range(20000))
    lo,hi = dist[249],dist[19749]
    verdict = "unresolved"
    if p<=.025 and pos>neg and lo>0:
        verdict = "gain"
    if p<=.025 and pos<neg and hi<0:
        verdict = "loss"
    return dict(verdict=verdict,difference=sum(vs)/den,interval=[lo,hi],p=p,
                within_margin=lo>-.02 and hi<.02,signs=[pos,vs.count(0),neg],
                by_side={s:sum(delta(r,s) for r in rows)*2/den for s in ("u","x")})


def classify(rows):
    table = Counter({f"{a},{b}":0 for a in (-1,0,1) for b in (-1,0,1)})
    capacity = Counter()
    totals = Counter()
    for r in rows:
        a,b,c,d = (r[k+"_t0"] for k in ("u_swap","u_undo","x_swap","x_undo"))
        assert {a,b,c,d}<={0,8}
        table[f"{(a-b)//8},{(c-d)//8}"] += 1
        capacity[f"swap_{(a+c)//8}"] += 1
        capacity[f"undo_{(b+d)//8}"] += 1
        totals.update({k:v for k,v in r.items() if k[:2] in ("u_","x_")})
    return dict(n=len(rows),matrix=table,capacity=capacity,counts=totals)


def audit(folder):
    if not __debug__:
        raise RuntimeError("Assertions required")
    m = json.loads((folder/"UC4T_results.json").read_text())
    for group,root in (("sources",ROOT),("evidence",folder)):
        for f,v in m[group].items():
            assert sha((root/f).read_bytes())==v
    records = list(map(json.loads,(folder/"UC4T_starts.jsonl").read_text().splitlines()))
    assert len(records)==m["screened"]==3072
    cases = {}
    for i,r in enumerate(records):
        start = screen(r,32 if i<1536 else 64,i%1536)
        if start:
            cases[r["world"]] = r,start
    assert len(cases)==m["pairs"] and m["support_verified"]==4*len(cases)
    print("matched",len(cases),flush=True)
    cache,seen,totals,counts = {},set(),defaultdict(Counter),defaultdict(Counter)
    with gzip.open(folder/"UC4T_paths.csv.gz","rt") as f:
        for row in csv.DictReader(f):
            w,side,arm,mode = (row[k] for k in ("world","side","arm","mode"))
            i = int(row["rep"])
            key = (w,side,arm,mode,i)
            assert key not in seen and 0<=i<8 and side in ("u","x") and mode in ("positive","null","natural")
            seen.add(key)
            r,starts = cases[w]
            seed = int(sha(f"UC4T/{w}/{side}/{i}".encode())[:16],16)
            assert seed==int(row["seed"])
            if mode=="natural" or key[:-1] not in cache:
                obs = replay(r,starts[arm],side,mode,seed)
                if mode!="natural":
                    cache[key[:-1]] = obs
            else:
                obs = cache[key[:-1]]
            assert all(row[k]==str(v) for k,v in obs.items())
            values = {side+"_"+arm+"_"+k:obs[k] for k in ("t0","t6","t12","traffic")}
            counts[mode].update(values)
            if mode=="natural":
                totals[w].update(values)
            else:
                assert set(values.values())=={int(mode=="positive")}
    assert len(seen)==96*len(cases) and counts==m["counts"] and m["separated"] and not m["censored"]
    assert {k:v["net"] for k,v in m["calibration"].items()}==dict(equal=0,gain=1,cost=-1,transfer=0)
    with (folder/"UC4T_worlds.csv").open() as f:
        rows = [dict(world=r["world"],**{k:int(v) for k,v in r.items() if k!="world"}) for r in csv.DictReader(f)]
    assert [r["world"] for r in rows]==list(cases)
    for r in rows:
        w = r["world"]
        assert cases[w][0]["n"]==r["n"] and all(r[k]==v for k,v in totals[w].items())
    report = dict(verified=True,screened=len(records),paths=len(seen),natural_replays=32*len(cases),
                  reference_replays=len(cache),all=classify(rows),
                  by_size={n:classify([r for r in rows if r["n"]==n]) for n in (32,64)},
                  by_support={f"{b},{d}":classify([r for r in rows if (r["support_b"],r["support_d"])==(b,d)])
                              for b in (0,1) for d in (0,1)},
                  tests={k:score(rows,k) for k in ("t0","t6")},
                  result_sha256=sha((folder/"UC4T_results.json").read_bytes()))
    (folder/"UC4T_audit.json").write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
    print(report["tests"],flush=True)


if __name__=="__main__":
    audit(Path(sys.argv[1]))
