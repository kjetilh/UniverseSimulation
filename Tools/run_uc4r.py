"""Prospective equal-age comparison of a remnant leaf and a core neighbour."""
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
from Tools import local_growth_candidate as law
from Tools.run_local_growth_candidate import initialize
from Tools.run_uc3g import compact, dump_state, restore, sha, sign_test, write_csv
from Tools.uc4e import localize
from Tools.run_uc4p import active_core, even_nodes
from Tools.local_growth_observer import _region

REPS = 16
SIZES = (32, 64)
ARMS = ("leaf", "core")
KEYS = ("pre", "post", "end", "y_core", "y_hit", "x_hit", "total", "old", "added", "lost", "edge")


def select(n, i):
    world = f"r{n}-{i:03d}"
    seed = 202612280000 + 1000*n + i
    s, rng, _ = initialize(dict(n=n, seed=seed, units=n//4, role="candidate", run_id=world))
    history = hashlib.sha256()
    rec = dict(world=world, n=n, seed=seed)
    pending = {}
    core = set()
    while s.ticks < 3*n and s.attempts < 4096 and any(s.adjacency[h] for h in s.units):
        e = law.attempt_step(s, rng)
        history.update((compact(astuple(e))+"\n").encode())
        if not e.changed:
            continue
        g = s.adjacency
        old, core = core, set(_region(g, set(g))["core_nodes"])
        pending = {x:p for x,p in pending.items() if g.get(x) == {p[1]}}
        for x in old - core:
            if len(g.get(x, ())) != 1:
                continue
            u, = g[x]
            # A slide can introduce a new edge carried-target at the loss tick.
            if u in old and not (e.kind == "slide" and {e.target, e.carried} == {u,x}):
                pending[x] = s.ticks, u
        hosts = Counter(s.units)
        options = [(loss,x,u,v) for x,(loss,u) in pending.items() if u in core and hosts[u]
                   for v in g[u] & core if len(g[v]) % 2 and hosts[v] == hosts[x]]
        if options:
            loss, x, u, v = min(options)
            rec.update(x=x, u=u, v=v, loss=loss, actor=s.units.index(u), state=dump_state(s))
            break
    return dict(**rec, ticks=s.ticks, attempts=s.attempts, trace=history.hexdigest())


def setup(rec):
    x, u, v = (rec[k] for k in ("x", "u", "v"))
    base, a = localize(restore(rec["state"]), u, rec["actor"])
    pre = active_core(base)
    assert base.adjacency[x] == {u} and {u,v} <= pre and x not in pre
    assert base.units.count(x) == base.units.count(v) and len(base.adjacency[v]) % 2
    pair = {}
    for arm, anchor, other in (("leaf", x, v), ("core", v, x)):
        s = law.clone_state(base)
        y = law.apply_event(s, a, "bud", anchor).born
        assert active_core(s) == pre | {anchor,y}
        pair[arm] = (s,a,y,other,pre)
    one, two = (p[0] for p in pair.values())
    assert len(even_nodes(one)) == len(even_nodes(two))
    assert one.units == two.units and law.edge_set(one) ^ law.edge_set(two) == {(x,y),(v,y)}
    return pair


def path(rec, start, rep, mode):
    s0,a,y,other,pre = start
    s = law.clone_state(s0)
    x, u = rec["x"], rec["u"]
    post = len(active_core(s))
    seed = int(sha(f"UC4R/{rec['world']}/{rep}/{mode}".encode())[:16],16)
    rng = random.Random(seed)
    digest = hashlib.sha256()
    t = attempts = 0
    intact = True
    traffic = set()
    while t < 48 and any(s.adjacency[h] for h in s.units):
        if attempts == 16384:
            raise RuntimeError("Attempt cap reached")
        if mode == "natural":
            e = law.attempt_step(s, rng)
        elif mode == "null" or t < 2:
            e = (law.apply_event(s, a, "bud", u) if t % 2 == 0 else
                 law.apply_event(s, a, "collapse", y if mode == "null" else u))
        else:
            e = law.apply_event(s, a, "slide", u if t % 2 else y, other)
        attempts += 1
        digest.update((compact(astuple(e))+"\n").encode())
        if not e.changed:
            continue
        t += 1
        intact &= u in s.adjacency.get(x, ())
        if e.kind in ("bud", "collapse"):
            traffic.discard(e.carried)
        if t > 24:
            traffic.update((e.source, e.target))
    final = active_core(s)
    hits = final & even_nodes(s) & traffic
    assert t == 48 or not final
    return dict(seed=seed, ticks=t, attempts=attempts, trace=digest.hexdigest(),
                pre=len(pre), post=post, end=len(final), y_core=int(y in final), y_hit=int(y in hits),
                x_hit=int(x in hits), total=len(hits), old=len(pre & hits), added=len(hits - pre),
                lost=len(pre - hits), edge=int(intact))


def test(rows, k):
    groups = [[(r["leaf_"+k] - r["core_"+k])/REPS for r in rows if r["n"] == n] for n in SIZES]
    ds = sum(groups, [])
    m = len(ds)
    if not m:
        return dict(verdict="insufficient")
    pos, neg = sum(x > 0 for x in ds), sum(x < 0 for x in ds)
    p = sign_test(pos, neg)
    rng = random.Random(28122026)
    boot = sorted(sum(sum(rng.choices(g, k=len(g))) for g in groups if g)/m for _ in range(20000))
    return dict(difference=sum(ds)/m, interval=[boot[499],boot[19499]], p=p, signs=[pos,m-pos-neg,neg],
                verdict="insufficient" if m < 128 else
                        "supported" if boot[499] > 0 and p <= .025 else "not_demonstrated")


def run(out):
    if not __debug__:
        raise RuntimeError("Assertions required")
    out.mkdir(exist_ok=False)
    records = [select(n,i) for n in SIZES for i in range(256)]
    (out/"UC4R_starts.jsonl").write_text("".join(compact(r)+"\n" for r in records))
    starts = [(r,setup(r)) for r in records if "state" in r]
    print("Eligible",len(starts),flush=True)
    if not starts:
        raise RuntimeError("No pairs, no hypothesis test")
    worlds, counts = [], {}
    with gzip.open(out/"UC4R_paths.csv.gz", "wt", newline="") as stream:
        writer = None
        for mode in ("null","positive","natural"):
            summary = Counter()
            for rec, pair in starts:
                world = dict(world=rec["world"], n=rec["n"], hosts=rec["state"]["units"].count(rec["x"]),
                             delay=rec["ticks"]-rec["loss"])
                for arm, start in pair.items():
                    tally = Counter()
                    for rep in range(REPS):
                        row = dict(world=rec["world"], arm=arm, rep=rep, mode=mode,
                                   **path(rec,start,rep,mode))
                        if mode != "natural":
                            assert row["y_hit"] == int(bool(row["total"])) == int(mode == "positive")
                        if writer is None:
                            writer = csv.DictWriter(stream, fieldnames=list(row), lineterminator="\n")
                            writer.writeheader()
                        writer.writerow(row)
                        tally.update({k:row[k] for k in KEYS})
                        summary[arm+"_paths"] += 1
                        summary[arm+"_stops"] += int(row["ticks"] < 48)
                    for k in KEYS:
                        world[arm+"_"+k] = tally[k]
                        summary[arm+"_"+k] += tally[k]
                if mode == "natural":
                    worlds.append(world)
            assert summary["leaf_paths"] == summary["core_paths"] == len(starts)*REPS
            counts[mode] = dict(summary)
            print(mode, counts[mode], flush=True)
    write_csv(out/"UC4R_worlds.csv",worlds)
    tests = {k:test(worlds,k) for k in ("y_hit","total")}
    sources = [ROOT/"Documentation/Program/UC4R_protocol.md", Path(__file__).resolve(),
               ROOT/"Tools/verify_uc4r.py"] + [Path(m.__file__) for k,m in sys.modules.items()
               if (k.startswith("Tools.") or k == "relational_universe_sim") and getattr(m,"__file__",None)]
    data = dict(worlds=len(starts), sizes=dict(Counter(r["n"] for r in worlds)),
                tests=tests, counts=counts, separated=True, censored=0,
                sources={str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in sources},
                evidence={p.name:sha(p.read_bytes()) for p in out.glob("UC4R_*")})
    (out/"UC4R_results.json").write_text(json.dumps(data, sort_keys=True, indent=2)+"\n")
    print(compact(tests))


if __name__ == "__main__":
    run(Path(sys.argv[1]))
