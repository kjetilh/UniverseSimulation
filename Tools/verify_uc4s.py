"""Independent UC4S selection, event replay, loss detection, observer and test audit."""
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
sys.path.insert(0, str(ROOT))
from Tools import local_growth_candidate as law
from Tools.run_local_growth_candidate import initialize
from Tools.verify_uc3g import pack, component, compact, sha
from Tools.verify_uc4e import project
from Tools.verify_uc4r import peel, log
from Tools.verify_uc4p import active_cores


def profile(s):
    g = s.adjacency
    counts = Counter(s.units)
    def moves(h):
        ns = g[h]
        collapse = 2 if len(ns)==2 and counts[h]==1 and ns<=g[next(iter(ns))]|{next(iter(ns))} else 0
        return len(ns),collapse,sum(v!=w and w not in g[v] for v in ns for w in ns)
    return [moves(h) for h in s.units]


def screen(r,n,i):
    seed = 309013000000+1000*n+i
    assert r["world"]==f"s{n}-{i:04d}" and (r["seed"],r["n"])==(seed,n)
    s,rng,_ = initialize(dict(n=n,units=n//4,seed=seed,role="candidate"))
    select = random.Random(seed+10000000000)
    h = hashlib.sha256()
    first = found = None
    while s.attempts<4096 and s.ticks<4*n and any(s.adjacency[v] for v in s.units):
        old = {v:set(ns) for v,ns in s.adjacency.items()}
        hosts = list(s.units)
        e = law.attempt_step(s,rng)
        log(h,e)
        if not e.changed or e.kind!="slide":
            continue
        u,x,a,j = e.source,e.target,e.carried,e.unit_index
        bs = old[x]-old[u]-{u}
        if not bs:
            continue
        base = project(s,u)
        area = set(base.adjacency)
        actor = sum(v in area for v in s.units[:j])
        undo = law.clone_state(base)
        law.apply_event(undo,actor,"slide",u,a)
        assert undo.adjacency=={v:old[v] for v in area} and undo.units==[v for v in hosts if v in area]
        common = peel(undo.adjacency)
        if not {u,x}<=common:
            continue
        valid = {}
        for b in sorted(bs):
            if old[a]-{u,b}==old[b]-{x,a} and hosts.count(a)==hosts.count(b):
                continue
            swap = law.clone_state(base)
            law.apply_event(swap,actor,"slide",u,b)
            if peel(swap.adjacency)!=common or profile(swap)!=profile(undo):
                continue
            assert swap.units==undo.units and all(len(swap.adjacency[v])==len(old[v]) for v in area)
            assert all(old[v]^swap.adjacency[v]==({a,b} if v in (u,x) else
                       {u,x} if v in (a,b) else set()) for v in area)
            valid[b] = swap
        if valid:
            first = first or s.ticks
            b = select.choice(sorted(valid))
            ds = sorted((old[u]-{a,x}) & set(hosts))
            if ds:
                d = select.choice(ds)
                assert [r[k] for k in ("u","x","a","b","d","actor")]==[u,x,a,b,d,j]
                assert compact(pack(s))==compact(r["state"])
                found = dict(swap=(valid[b],actor,b),undo=(undo,actor,a))
                break
    assert (r["ticks"],r["attempts"],r["first"],r["trace"])==(s.ticks,s.attempts,first,h.hexdigest())
    assert bool(found)==("state" in r)
    return found


def replay(r,start,test,mode,seed):
    base,j,c = start
    s = law.clone_state(base)
    u,x,d = (r[k] for k in "uxd")
    rng = random.Random(seed)
    endpoints = {u,x}
    plan = []
    if mode=="null":
        plan = [("bud",x),("collapse",u)]*12
    elif mode=="positive":
        plan = [("bud",x),("bud",u),("collapse",u)]+[("slide",x,c),("slide",u,c)]*10+[("slide",x,c)]
    digest = hashlib.sha256()
    steps,losses,broken,gaps,live = [],[],[],[],[]
    deadline = 24
    while len(steps)<deadline and any(s.adjacency[v] for v in s.units):
        assert s.attempts-base.attempts<16384
        before = {v:s.adjacency.get(v,set()).copy() for v in endpoints}
        if not steps and (plan or test=="fixed"):
            e = law.apply_event(s,s.units.index(d),"cut",u)
        elif plan:
            e = law.apply_event(s,j,*plan[len(steps)-1])
        else:
            e = law.attempt_step(s,rng)
        log(digest,e)
        if not e.changed:
            continue
        steps.append(e)
        if u not in s.adjacency.get(x,()):
            broken.append(len(steps))
        if not gaps and not endpoints<=peel(s.adjacency):
            gaps.append(len(steps))
        if e.kind in ("cut","collapse") and any(before[v]-s.adjacency.get(v,set()) for v in endpoints):
            if not losses:
                deadline = len(steps)+24
                live.append(int(not broken and endpoints<=active_cores(s).keys()))
            losses.append(len(steps))
    t = losses[0] if losses else 0
    kind = steps[t-1].kind if t else None
    late = any({e.source,e.target}==endpoints for e in steps[t+12:]) if t else False
    intact = not broken and t and len(steps)==deadline
    final = intact and endpoints<=active_cores(s).keys()
    hit = final and late
    return dict(attempts=s.attempts-base.attempts,ticks=len(steps),trace=digest.hexdigest(),
                loss_tick=t,loss=int(bool(t)),cut=int(kind=="cut"),collapse=int(kind=="collapse"),
                isolated=int(all(not s.adjacency[v] for v in s.units)),immediate=sum(live),
                intact=int(intact),continuous=int(final and not gaps),final=int(final),
                late=int(late),hit=int(hit),strict=int(hit and not gaps))


def audit(d):
    if not __debug__:
        raise RuntimeError("Assertions required")
    meta = json.loads((d/"UC4S_results.json").read_text())
    for key,base in (("sources",ROOT),("evidence",d)):
        for p,h in meta[key].items():
            assert sha((base/p).read_bytes())==h
    records = list(map(json.loads,(d/"UC4S_starts.jsonl").read_text().splitlines()))
    assert len(records)==meta["screened"]==768
    cases = {}
    for index,r in enumerate(records):
        starts = screen(r,32 if index<384 else 64,index%384)
        if starts:
            cases[r["world"]] = (r,starts)
    assert len(cases)==meta["pairs"]
    print("prefixes checked",len(cases),flush=True)
    seen,cache = set(),{}
    totals,worlds = defaultdict(Counter),defaultdict(Counter)
    sizes,by_size = Counter(),defaultdict(Counter)
    with gzip.open(d/"UC4S_paths.csv.gz","rt") as f:
        for row in csv.DictReader(f):
            w,test,arm,mode = (row[k] for k in ("world","test","arm","mode"))
            i = int(row["rep"])
            r,starts = cases[w]
            key = w,test,arm,mode,i
            assert key not in seen and 0<=i<8 and test in ("fixed","free") and mode in ("null","positive","natural")
            seen.add(key)
            seed = int(sha(f"UC4S/{w}/{test}/{mode}/{i}".encode())[:16],16)
            assert seed==int(row["seed"])
            if mode=="natural" or key[:-1] not in cache:
                obs = replay(r,starts[arm],test,mode,seed)
                if mode!="natural":
                    cache[key[:-1]] = obs
            else:
                obs = cache[key[:-1]]
            assert all(row[k]==str(v) for k,v in obs.items())
            if mode!="natural":
                assert obs["hit"]==int(mode=="positive") and obs["intact"]==1
            values = {arm+"_"+k:v for k,v in obs.items() if k not in ("trace","ticks","attempts","loss_tick")}
            values[arm+"_paths"] = 1
            totals[test+"/"+mode].update(values)
            if mode=="natural":
                worlds[w].update({test+"_"+k:v for k,v in values.items()})
                by_size[test+"/"+str(r["n"])].update(values)
    assert totals==meta["counts"] and len(seen)==len(cases)*96
    with (d/"UC4S_worlds.csv").open() as f:
        listed = list(csv.DictReader(f))
    assert [r["world"] for r in listed]==list(cases)
    for r in listed:
        w=r["world"]
        assert int(r["n"])==cases[w][0]["n"] and int(r["ticks"])==cases[w][0]["ticks"]
        sizes[r["n"]]+=1
        assert all(int(r[k])==v for k,v in worlds[w].items())
    assert dict(sizes)==meta["sizes"] and meta["separated"] and not meta["censored"]
    for test in ("fixed","free"):
        out = meta["tests"][test]
        vs = [[int(r[test+"_swap_hit"])-int(r[test+"_undo_hit"]) for r in listed if r["n"]==n]
              for n in ("32","64")]
        flat = sum(vs,[])
        if len(flat)<256 or min(map(len,vs))<100:
            assert out==dict(verdict="insufficient")
            continue
        den = len(flat)*8
        pos,neg = sum(v>0 for v in flat),sum(v<0 for v in flat)
        p = sum(math.comb(pos+neg,i) for i in range(neg+1))/2**(pos+neg)
        rng=random.Random(28122653)
        dist=sorted(sum(g[int(len(g)*rng.random())] for g in vs for _ in g)/den for _ in range(20000))
        assert out==dict(difference=sum(flat)/den,interval=[dist[499],dist[19499]],p=p,
                         signs=[pos,flat.count(0),neg],
                         verdict="supported" if dist[499]>0 and p<=.025 else "not_demonstrated")
    result = dict(verified=True,prefixes=len(records),pairs=len(cases),paths=len(seen),
                  natural_replays=len(cases)*32,reference_replays=len(cache),by_size=by_size,
                  tests=meta["tests"],results_sha256=sha((d/"UC4S_results.json").read_bytes()))
    (d/"UC4S_audit.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
    print("verified",len(seen))


if __name__=="__main__":
    audit(Path(sys.argv[1]))
