"""New cohort and independent reverse-time audit of actual traffic on the remnant."""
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
sys.path.insert(0,str(ROOT))
from Tools import run_uc4r as first
from Tools import verify_uc4r as replay
from Tools.run_uc4r import law, active_core, even_nodes, sha, compact, write_csv

KEYS = ("x_hit","traversal","return","both","total")


def forward(rec, setup, seed, mode):
    start, a, y, _, _ = setup
    s = law.clone_state(start)
    rng = random.Random(seed)
    x, u, v = (rec[k] for k in ("x","u","v"))
    alive, visitors, ways = True, set(), set()
    digest = hashlib.sha256()
    attempts = t = 0
    while t < 48 and any(s.adjacency[h] for h in s.units):
        if attempts == 16384:
            raise RuntimeError("Attempt cap")
        if mode == "natural":
            e = law.attempt_step(s,rng)
        elif mode == "null":
            e = law.apply_event(s,a,"collapse",y) if t%2 else law.apply_event(s,a,"bud",u)
        elif t < 4:
            e = law.apply_event(s,a,("collapse","bud","bud","collapse")[t], (u,x,u,u)[t])
        else:
            e = law.apply_event(s,a,"slide",u if t%2 else x,v)
        digest.update((compact(astuple(e))+"\n").encode())
        attempts += 1
        if not e.changed:
            continue
        t += 1
        alive &= x in s.adjacency.get(u, ())
        if e.kind in ("bud","collapse"):
            visitors.discard(e.carried)
            if e.carried == x:
                ways.clear()
        if t > 24:
            visitors.update((e.source,e.target))
            if {e.source,e.target} == {u,x}:
                ways.add(e.source)
    hits = active_core(s) & even_nodes(s) & visitors
    linked = alive and x in hits and bool(ways)
    return dict(attempts=attempts,ticks=t,trace=digest.hexdigest(),x_hit=int(x in hits),
                traversal=int(linked),both=int({x,y} <= hits),total=len(hits),
                **{"return":int(linked and len(ways)==2)})


def reverse(start, mode, seed):
    base, a, x, u, y, spare, _, _ = start
    s = law.clone_state(base)
    v = spare if x in s.adjacency[y] else next(iter(s.adjacency[y] - {u}))
    plan = ([("collapse",u),("bud",x),("bud",u),("collapse",u)] +
            [("slide",x,v),("slide",u,v)]*22 if mode == "positive" else replay.plan(mode,y,u,spare))
    rng = random.Random(seed)
    log = []
    cuts = []
    digest = hashlib.sha256()
    q = replay.ledger(s)
    while len(log) < 48 and any(s.adjacency[h] for h in s.units):
        assert s.attempts-base.attempts < 16384
        e = law.attempt_step(s,rng) if plan is None else law.apply_event(s,a,*plan[len(log)])
        replay.log(digest,e)
        if e.changed:
            replay.update(q,e,s)
            log.append(e)
            if u not in s.adjacency.get(x,()):
                cuts.append(len(log))
    assert q == replay.ledger(s)
    possible = {h for h in replay.active_cores(s) if q[h]%2 == 0}
    hits, directions = set(), set()
    for e in reversed(log[24:]):
        if e.kind in ("bud","collapse"):
            possible.discard(e.carried)
        if x in possible and not cuts and (e.source,e.target) in ((u,x),(x,u)):
            directions.add(e.target)
        hits |= possible.intersection((e.source,e.target))
    return dict(attempts=s.attempts-base.attempts,ticks=len(log),trace=digest.hexdigest(),
                x_hit=int(x in hits),traversal=int(bool(directions)),both=int(x in hits and y in hits),
                total=len(hits),**{"return":int(len(directions)==2)})


def run(d):
    if not __debug__:
        raise RuntimeError("Assertions required")
    d.mkdir(exist_ok=False)
    pairs, records = [], []
    for n in first.SIZES:
        for i in range(300,460):
            rec = first.select(n,i)
            selected = replay.extract(rec,n,i)
            records.append(rec)
            if selected is None or rec["x"] in rec["state"]["units"]:
                continue
            assert rec["v"] not in rec["state"]["units"]
            for arm,start in first.setup(rec).items():
                pairs.append((rec,arm,start,replay.setup(selected,arm)))
    (d/"UC4R_confirm_starts.jsonl").write_text("".join(compact(r)+"\n" for r in records))
    if not pairs:
        raise RuntimeError("No pairs")
    stages, worlds = {}, {}
    with gzip.open(d/"UC4R_confirm_paths.csv.gz","wt",newline="") as stream:
        writer = None
        for mode in ("null","positive","natural"):
            counts = Counter()
            for rec,arm,start,independent in pairs:
                w = rec["world"]
                world = worlds.setdefault(w,dict(world=w,n=rec["n"]))
                totals = Counter()
                for rep in range(16):
                    seed = int(sha(f"UC4R/{w}/{rep}/{mode}".encode())[:16],16)
                    obs = forward(rec,start,seed,mode)
                    if not rep or mode == "natural":
                        audit = reverse(independent,mode,seed)
                    assert obs == audit
                    if mode != "natural":
                        assert obs["x_hit"] == obs["traversal"] == int(mode=="positive")
                    row = dict(world=w,arm=arm,rep=rep,mode=mode,seed=seed,**obs)
                    if writer is None:
                        writer = csv.DictWriter(stream,fieldnames=list(row),lineterminator="\n")
                        writer.writeheader()
                    writer.writerow(row)
                    totals.update({arm+"_"+k:obs[k] for k in KEYS})
                    totals[arm+"_paths"] += 1
                    totals[arm+"_stops"] += int(obs["ticks"] < 48)
                counts.update(totals)
                if mode == "natural":
                    world.update(totals)
            stages[mode] = dict(counts)
            assert counts["leaf_paths"] == counts["core_paths"] == 16*len(worlds)
            print(mode,dict(counts),flush=True)
    rows = list(worlds.values())
    write_csv(d/"UC4R_confirm_worlds.csv",rows)
    tests = {k:first.test(rows,k) for k in ("x_hit","traversal")}
    sources = [ROOT/"Documentation/Program/UC4R_extension.md",Path(__file__).resolve()] + [
        Path(mod.__file__) for k,mod in sys.modules.items()
        if (k.startswith("Tools.") or k=="relational_universe_sim") and getattr(mod,"__file__",None)]
    data = dict(verified=True,screened=len(records),pairs=len(rows),counts=stages,tests=tests,
                sizes=dict(Counter(w["n"] for w in rows)),censored=0,separated=True,
                sources={str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in sources},
                evidence={p.name:sha(p.read_bytes()) for p in d.glob("UC4R_*")})
    (d/"UC4R_confirm.json").write_text(json.dumps(data,sort_keys=True,indent=2)+"\n")
    print(compact(tests))


if __name__ == "__main__":
    run(Path(sys.argv[1]))
