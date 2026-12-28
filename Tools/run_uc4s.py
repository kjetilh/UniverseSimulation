"""UC4S. Paired returns, common cut and next spontaneous local loss."""
from collections import Counter
import csv
from dataclasses import astuple
import gzip
import hashlib
import json
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from Tools.uc4s_select import find, profile, core, law, localize, compact
from Tools.run_uc3g import restore, sha, write_csv, sign_test
from Tools.run_uc4p import active_core

TESTS = ("fixed", "free")
ARMS = ("swap", "undo")
KEYS = "hit continuous immediate intact final strict late loss isolated cut collapse".split()


def setup(r):
    u,x,a,b,d = (r[k] for k in "uxabd")
    base,j = localize(restore(r["state"]),u,r["actor"])
    states = {}
    for arm,carried in zip(ARMS,(b,a)):
        s = law.clone_state(base)
        law.apply_event(s,j,"slide",u,carried)
        assert s.units[j]==u and d in s.adjacency[u] and x in s.adjacency[u]
        states[arm] = (s,j,s.units.index(d),carried)
    l,h = (p[0] for p in states.values())
    assert core(l)==core(h) and {u,x}<=core(l)
    assert l.units==h.units and profile(l)==profile(h)
    assert {v:len(ns) for v,ns in l.adjacency.items()}=={v:len(ns) for v,ns in h.adjacency.items()}
    diff = set(law.edge_set(l)) ^ set(law.edge_set(h))
    assert diff=={tuple(sorted((v,w))) for v in (u,x) for w in (a,b)}
    return states


def path(start,u,x,test,mode,seed):
    base,j,k,carried = start
    s = law.clone_state(base)
    rng = random.Random(seed)
    digest = hashlib.sha256()
    attempts = tick = loss = late = immediate = 0
    kind = "none"
    intact = continuous = True
    while (tick-loss if loss else tick)<24 and any(s.adjacency[v] for v in s.units):
        if attempts==16384:
            raise RuntimeError("Attempt cap")
        if not tick and (mode!="natural" or test=="fixed"):
            e = law.apply_event(s,k,"cut",u)
        elif mode=="natural":
            e = law.attempt_step(s,rng)
        elif mode=="null":
            e = law.apply_event(s,j,"bud",x) if tick%2 else law.apply_event(s,j,"collapse",u)
        elif tick<=3:
            e = law.apply_event(s,j,("bud","bud","collapse")[tick-1],x if tick==1 else u)
        else:
            e = law.apply_event(s,j,"slide",x if tick%2==0 else u,carried)
        digest.update((compact(astuple(e))+"\n").encode())
        attempts += 1
        if not e.changed:
            continue
        tick += 1
        intact &= u in s.adjacency.get(x,())
        if continuous:
            continuous = intact and {u,x}<=core(s)
        if not loss and e.kind in ("cut","collapse") and {u,x}.intersection((e.source,e.target,e.carried)):
            loss,kind = tick,e.kind
            immediate = int(intact and {u,x}<=active_core(s))
        if loss and tick-loss>12 and {e.source,e.target}=={u,x}:
            late = 1
    end = int(loss>0 and tick==loss+24)
    final = int(end and intact and {u,x}<=active_core(s))
    hit = final*late
    return dict(attempts=attempts,ticks=tick,trace=digest.hexdigest(),loss_tick=loss,
                loss=int(bool(loss)),cut=int(kind=="cut"),collapse=int(kind=="collapse"),
                isolated=int(not any(s.adjacency[v] for v in s.units)),immediate=immediate,
                intact=int(end and intact),continuous=int(final and continuous),final=final,
                late=late,hit=hit,strict=int(hit and continuous))


def infer(rows,test):
    groups = [[r[test+"_swap_hit"]-r[test+"_undo_hit"] for r in rows if r["n"]==n] for n in (32,64)]
    ds = sum(groups,[])
    if min(map(len,groups))<100 or len(ds)<256:
        return dict(verdict="insufficient")
    p,m = sum(x>0 for x in ds),sum(x<0 for x in ds)
    prob = sign_test(p,m)
    rng = random.Random(28122653)
    den = len(ds)*8
    dist = sorted(sum(sum(rng.choices(g,k=len(g))) for g in groups)/den for _ in range(20000))
    return dict(difference=sum(ds)/den,interval=[dist[499],dist[19499]],signs=[p,ds.count(0),m],
                p=prob,verdict="supported" if prob<=.025 and dist[499]>0 else "not_demonstrated")


def run(folder):
    if not __debug__:
        raise RuntimeError("Assertions required")
    folder.mkdir(exist_ok=False)
    records = [find(n,i) for n in (32,64) for i in range(384)]
    (folder/"UC4S_starts.jsonl").write_text("".join(compact(r)+"\n" for r in records))
    pairs = [(r,setup(r)) for r in records if "state" in r]
    sizes = Counter(r["n"] for r,_ in pairs)
    print("pairs",sizes,flush=True)
    counts,worlds = {},{}
    with gzip.open(folder/"UC4S_paths.csv.gz","wt",newline="") as out:
        writer = None
        for mode in ("null","positive","natural"):
            for test in TESTS:
                c = Counter()
                for r,states in pairs:
                    w = r["world"]
                    world = worlds.setdefault(w,dict(world=w,n=r["n"],ticks=r["ticks"]))
                    for arm,start in states.items():
                        totals = Counter()
                        for rep in range(8):
                            seed = int(sha(f"UC4S/{w}/{test}/{mode}/{rep}".encode())[:16],16)
                            obs = path(start,r["u"],r["x"],test,mode,seed)
                            if mode!="natural":
                                assert obs["hit"]==int(mode=="positive") and obs["intact"]
                            row = dict(world=w,test=test,arm=arm,mode=mode,rep=rep,seed=seed,**obs)
                            if writer is None:
                                writer = csv.DictWriter(out,fieldnames=list(row),lineterminator="\n")
                                writer.writeheader()
                            writer.writerow(row)
                            totals.update({arm+"_"+k:obs[k] for k in KEYS})
                            totals[arm+"_paths"] += 1
                        c.update(totals)
                        if mode=="natural":
                            world.update({test+"_"+k:v for k,v in totals.items()})
                assert c["swap_paths"]==c["undo_paths"]==8*len(pairs)
                counts[test+"/"+mode] = dict(c)
                print(test,mode,c["swap_hit"],c["undo_hit"],flush=True)
    rows = list(worlds.values())
    write_csv(folder/"UC4S_worlds.csv",rows)
    sources = [ROOT/"Documentation/Program/UC4S_protocol.md",Path(__file__).resolve(),
               ROOT/"Tools/verify_uc4s.py"]+[Path(m.__file__) for k,m in sys.modules.items()
               if (k.startswith("Tools.") or k=="relational_universe_sim") and getattr(m,"__file__",None)]
    result = dict(screened=len(records),pairs=len(rows),sizes=sizes,separated=True,censored=0,
                  counts=counts,tests={test:infer(rows,test) for test in TESTS},
                  sources={str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in sources},
                  evidence={p.name:sha(p.read_bytes()) for p in folder.glob("UC4S_*")})
    (folder/"UC4S_results.json").write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
    print(result["tests"],flush=True)


if __name__=="__main__":
    run(Path(sys.argv[1]))
