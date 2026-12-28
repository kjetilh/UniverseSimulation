"""Fresh matched departures in the leaf-out stratum. Two early endpoints."""
from collections import Counter
import csv
from dataclasses import astuple
import gzip
import hashlib
import json
import math
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from Tools.run_uc4s import setup, find, law, active_core, compact, sha, write_csv, sign_test
from Tools.verify_uc4s import screen, active_cores, log

TIMES = (0,1,3,6,12,24)


def observe(r,start,mode,seed,reverse):
    base,j,c = start
    u,x,d = r["u"],r["x"],r["d"]
    s = law.clone_state(base)
    k = s.units.index(d)
    spare = r["b"] if c==r["a"] else r["a"]
    rng = random.Random(seed)
    pre,post = [],[]
    if mode=="null":
        pre = [("bud",x),("collapse",u),("cut",x)]
        post = [("bud",spare),("collapse",x)]*12
    if mode=="positive":
        pre = [("bud",x),("bud",u),("collapse",u)]
        post = [("slide",x,c),("slide",u,c)]*12
    digest = hashlib.sha256()
    def record(e):
        if reverse:
            log(digest,e)
        else:
            digest.update((compact(astuple(e))+"\n").encode())
    for move in pre:
        record(law.apply_event(s,j,*move))
    record(law.apply_event(s,k,"cut",u))
    events,states = [],[]
    intact = True
    while True:
        if reverse:
            live = active_cores(s)
            linked = x in s.adjacency.get(u,())
            active = u in live and x in live and live[x]==live[u]
        else:
            linked = u in s.adjacency.get(x,())
            active = {u,x}<=active_core(s)
        intact &= linked
        states.append(int(active and intact))
        if len(events)==24 or not any(s.adjacency[v] for v in s.units):
            break
        while True:
            if s.attempts-base.attempts>16384:
                raise RuntimeError("Attempt cap")
            e = law.apply_event(s,j,*post[len(events)]) if post else law.attempt_step(s,rng)
            record(e)
            if e.changed:
                events.append(e)
                break
    if reverse:
        first = next((i for i,v in enumerate(states) if not v),len(states))
        survived = {f"t{t}":int(t<first) for t in TIMES}
        late = any((e.source,e.target) in ((u,x),(x,u)) for e in reversed(events[12:]))
    else:
        survived = {f"t{t}":int(len(states)>t and all(states[:t+1])) for t in TIMES}
        late = any({e.source,e.target}=={u,x} for e in events[12:])
    hit = int(len(events)==24 and states[-1] and late)
    return dict(trace=digest.hexdigest(),ticks=len(events),attempts=s.attempts-base.attempts,
                **survived,hit=hit,strict=hit*survived["t24"])


def test(rows,key):
    gs = [[r["swap_"+key]-r["undo_"+key] for r in rows if r["n"]==n] for n in (32,64)]
    vs = sum(gs,[])
    if len(vs)<150 or min(map(len,gs))<40:
        return dict(verdict="insufficient")
    den = 8*len(vs)
    p,m = sum(v>0 for v in vs),sum(v<0 for v in vs)
    prob = sign_test(p,m)
    rng=random.Random(28122653)
    dist=sorted(sum(sum(rng.choices(g,k=len(g))) for g in gs)/den for _ in range(20000))
    return dict(difference=sum(vs)/den,interval=[dist[499],dist[19499]],p=prob,
                signs=[p,vs.count(0),m],
                verdict="supported" if prob<=.025 and dist[499]>0 else "not_demonstrated")


def run(folder):
    if not __debug__:
        raise RuntimeError("Assertions required")
    folder.mkdir(exist_ok=False)
    pairs,records = [],[]
    for n in (32,64):
        for i in range(1000,1512):
            r = find(n,i)
            records.append(r)
            other = screen(r,n,i)
            if other is None:
                continue
            p = other["undo"][0]
            if len(p.adjacency[r["a"]])==1 and len(p.adjacency[r["b"]])>1:
                pairs.append((r,setup(r),other))
    print("matched",len(pairs),flush=True)
    (folder/"UC4S_early_starts.jsonl").write_text("".join(compact(r)+"\n" for r in records))
    counts,worlds = {},{}
    with gzip.open(folder/"UC4S_early_paths.csv.gz","wt",newline="") as f:
        writer = None
        for mode in ("null","positive","natural"):
            totals = Counter()
            for r,starts,other in pairs:
                w = r["world"]
                world = worlds.setdefault(w,dict(world=w,n=r["n"]))
                for arm,(base,j,k,c) in starts.items():
                    assert base==other[arm][0] and base.units[k]==r["d"]
                    acc = Counter()
                    for rep in range(8):
                        seed = int(sha(f"UC4S/{w}/fixed/{mode}/{rep}".encode())[:16],16)
                        obs = observe(r,(base,j,c),mode,seed,False)
                        if rep==0 or mode=="natural":
                            audit = observe(r,other[arm],mode,seed,True)
                        assert obs==audit
                        if mode!="natural":
                            assert obs["t0"]==obs["t6"]==int(mode=="positive")
                        row = dict(world=w,arm=arm,mode=mode,rep=rep,seed=seed,**obs)
                        if writer is None:
                            writer = csv.DictWriter(f,fieldnames=list(row),lineterminator="\n")
                            writer.writeheader()
                        writer.writerow(row)
                        acc.update({arm+"_"+key:v for key,v in obs.items() if key not in ("ticks","attempts","trace")})
                        acc[arm+"_paths"] += 1
                    assert acc[arm+"_t0"] in (0,8)
                    totals.update(acc)
                    if mode=="natural":
                        world.update(acc)
            counts[mode] = dict(totals)
            print(mode,dict(totals),flush=True)
    rows = list(worlds.values())
    write_csv(folder/"UC4S_early_worlds.csv",rows)
    sources = [ROOT/"Documentation/Program/UC4S_extension.md",Path(__file__).resolve()]+[
        Path(m.__file__) for k,m in sys.modules.items()
        if (k.startswith("Tools.") or k=="relational_universe_sim") and getattr(m,"__file__",None)]
    report = dict(screened=len(records),available=sum("state" in r for r in records),pairs=len(rows),
                  sizes=Counter(r["n"] for r in rows),counts=counts,verified=True,censored=0,separated=True,
                  tests={k:test(rows,k) for k in ("t0","t6")},
                  sources={str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in sources},
                  evidence={p.name:sha(p.read_bytes()) for p in folder.glob("UC4S_*")})
    (folder/"UC4S_early.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print(report["tests"])


if __name__=="__main__":
    run(Path(sys.argv[1]))
