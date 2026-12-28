"""Paired alternative cuts on the two sides of a matched return."""
from collections import Counter
from dataclasses import astuple
import csv
import gzip
import hashlib
import json
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from Tools.run_uc4s import setup, law, active_core, compact, sha, write_csv, sign_test
from Tools.uc4s_select import alternatives, initialize, dump_state

SIDES = ("u", "x")
KEYS = ("t0", "t6", "t12", "traffic")


def select(n, i):
    seed = 309014000000 + 10000*n + i
    r = dict(world=f"t{n}-{i:04d}", n=n, seed=seed)
    s, rng, _ = initialize(dict(n=n, seed=seed, units=n//4, role="candidate"))
    pick = random.Random(seed+10**10)
    h = hashlib.sha256()
    g = s.adjacency
    while s.ticks < 4*n and s.attempts < 4096 and any(g[v] for v in s.units):
        e = law.attempt_step(s, rng)
        h.update((compact(astuple(e))+"\n").encode())
        if not e.changed or e.kind!="slide" or len(g[e.carried])!=1:
            continue
        u,x = e.source,e.target
        ds = sorted(g[u] & g[x] & set(s.units))
        if ds:
            bs = [b for b,_ in alternatives(s,e) if len(g[b])>1]
            if bs:
                r.update(u=u,x=x,a=e.carried,b=pick.choice(bs),d=pick.choice(ds),
                         actor=e.unit_index,state=dump_state(s))
                break
    return dict(**r,ticks=s.ticks,attempts=s.attempts,trace=h.hexdigest())


def path(r, start, side, mode, seed):
    base,j,k,c = start
    s = law.clone_state(base)
    u,x = r["u"],r["x"]
    rng = random.Random(seed)
    digest = hashlib.sha256()
    def step(actor,*action):
        e = law.apply_event(s,actor,*action) if action else law.attempt_step(s,rng)
        digest.update((compact(astuple(e))+"\n").encode())
        return e
    if mode!="natural":
        step(j,"bud",x)
        if mode=="positive":
            step(j,"bud",u)
            step(j,"collapse",u)
        else:
            step(j,"collapse",u)
            step(j,"cut",x)
    step(k,"cut",r[side])
    traffic = False
    t = 0
    alive = True
    last = -1
    while True:
        if alive:
            alive = u in s.adjacency.get(x,()) and {u,x} <= active_core(s)
            if alive:
                last = t
        if t==12 or not any(s.adjacency[v] for v in s.units):
            break
        if s.attempts-base.attempts >= 16384:
            raise RuntimeError("attempt cap")
        if mode=="natural":
            e = step(None)
        elif mode=="positive":
            e = step(j,"slide",u if t%2 else x,c)
        elif t%2:
            e = step(j,"collapse",x)
        else:
            e = step(j,"bud",r["a"] if c==r["b"] else r["b"])
        if e.changed:
            t += 1
            if t>6 and {e.source,e.target}=={u,x}:
                traffic = True
    return dict(trace=digest.hexdigest(),attempts=s.attempts-base.attempts,ticks=t,
                last=last,t0=int(last>=0),t6=int(last>=6),t12=int(last==12),
                traffic=int(last==12 and traffic))


def support(r,undo):
    # Peel once while retaining U,X. D has one pin after either damage.
    u,x,a,b,d = (r[k] for k in "uxabd")
    adj = {v:set(ns) for v,ns in undo.adjacency.items()}
    adj[u].remove(d)
    adj[d].remove(u)
    fixed = {u,x}
    keep = set(adj)
    while True:
        remove = {v for v in keep-fixed if len(adj[v]&keep)<2}
        if not remove:
            break
        keep -= remove
    other = keep - fixed - {a,b,d}
    return dict(support_b=int(b in keep),support_d=int(d in keep),
                extra_u=int(bool(adj[u]&other)),extra_x=int(bool(adj[x]&other)))


def predict(features,arm,side):
    b,d,u,x = (features[k] for k in ("support_b","support_d","extra_u","extra_x"))
    ok_u = u or (b and arm=="swap") or (d and side=="x")
    ok_x = x or (b and arm=="undo") or (d and side=="u")
    return int(ok_u and ok_x)


def deltas(row,k):
    return tuple(row[f"{side}_swap_{k}"]-row[f"{side}_undo_{k}"] for side in SIDES)


def calibrate(controls):
    outcomes = {}
    for label,positive in (("equal",set()),("gain",{"u_swap","x_swap"}),
                           ("cost",{"u_undo","x_undo"}),("transfer",{"u_swap","x_undo"})):
        rows = []
        for w in controls["null"]:
            row = {}
            for k in controls["null"][w]:
                source = "positive" if k.rsplit("_",1)[0] in positive else "null"
                row[k] = controls[source][w][k]
            rows.append(row)
        expect = {"equal":(0,0),"gain":(8,8),"cost":(-8,-8),"transfer":(8,-8)}[label]
        for k in KEYS:
            assert all(deltas(row,k)==expect for row in rows)
        outcomes[label] = dict(worlds=len(rows),per_world=list(expect),net=sum(expect)/16)
    return outcomes


def run(folder):
    if not __debug__:
        raise RuntimeError("Use assertions")
    folder.mkdir(exist_ok=False)
    records = [select(n,i) for n in (32,64) for i in range(1536)]
    (folder/"UC4T_starts.jsonl").write_text("".join(compact(r)+"\n" for r in records))
    pairs = [(r,setup(r)) for r in records if "state" in r]
    print("eligible",Counter(r["n"] for r,_ in pairs),flush=True)
    counts,by_mode = {},{}
    with gzip.open(folder/"UC4T_paths.csv.gz","wt",newline="") as f:
        writer = None
        for mode in ("null","positive","natural"):
            if mode=="natural":
                controls = calibrate(by_mode)
            totals = Counter()
            worlds = {}
            for r,states in pairs:
                w = r["world"]
                sums = Counter()
                for side in SIDES:
                    for arm,start in states.items():
                        for rep in range(8):
                            seed = int(sha(f"UC4T/{w}/{side}/{rep}".encode())[:16],16)
                            obs = path(r,start,side,mode,seed)
                            if mode!="natural":
                                assert all(obs[k]==int(mode=="positive") for k in KEYS)
                            row = dict(world=w,mode=mode,side=side,arm=arm,rep=rep,seed=seed,**obs)
                            if writer is None:
                                writer = csv.DictWriter(f,fieldnames=list(row),lineterminator="\n")
                                writer.writeheader()
                            writer.writerow(row)
                            sums.update({f"{side}_{arm}_{k}":obs[k] for k in KEYS})
                totals.update(sums)
                if mode=="natural":
                    features = support(r,states["undo"][0])
                    for side in SIDES:
                        for arm in states:
                            assert sums[f"{side}_{arm}_t0"]==8*predict(features,arm,side)
                    worlds[w] = dict(world=w,n=r["n"],**features,**sums)
                else:
                    worlds[w] = sums
            counts[mode] = totals
            by_mode[mode] = worlds
            print(mode,dict(totals),flush=True)
    write_csv(folder/"UC4T_worlds.csv",list(worlds.values()))
    sources = [ROOT/"Documentation/Program/UC4T_protocol.md",Path(__file__).resolve(),
               ROOT/"Tools/verify_uc4t.py"]+[Path(m.__file__) for k,m in sys.modules.items()
               if (k.startswith("Tools.") or k=="relational_universe_sim") and getattr(m,"__file__",None)]
    data = dict(screened=len(records),pairs=len(pairs),counts=counts,separated=True,
                calibration=controls,censored=0,support_verified=len(pairs)*4,
                sources={str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in sources},
                evidence={p.name:sha(p.read_bytes()) for p in folder.glob("UC4T_*")})
    (folder/"UC4T_results.json").write_text(json.dumps(data,indent=2,sort_keys=True)+"\n")


if __name__=="__main__":
    run(Path(sys.argv[1]))
