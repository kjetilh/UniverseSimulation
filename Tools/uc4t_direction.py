"""Prospective application of the degree rule to an independent UC4T cohort."""
from collections import Counter
import csv
import gzip
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from Tools.run_uc4t import KEYS, SIDES, select, setup, path, compact, sha, write_csv, calibrate
from Tools.verify_uc4t import screen, replay, classify


def policy(row):
    return "swap" if row["du"]<row["dx"] else "undo"


def run(d):
    if not __debug__:
        raise RuntimeError("Assertions required")
    d.mkdir(exist_ok=False)
    pairs = {}
    with (d/"UC4T_dir_starts.jsonl").open("w") as f:
        for n in (32,64):
            for i in range(2000,3024):
                r = select(n,i)
                f.write(compact(r)+"\n")
                independent = screen(r,n,i)
                if independent is not None:
                    starts = setup(r)
                    for arm,(s,j,k,c) in starts.items():
                        assert (s,j,c)==independent[arm] and s.units[k]==r["d"]
                    pairs[r["world"]] = (r,starts,independent)
    print("pairs",len(pairs),flush=True)
    by_mode,groups,worlds = {},Counter(),{}
    with gzip.open(d/"UC4T_dir_paths.csv.gz","wt",newline="") as f:
        writer = None
        for mode in ("null","positive","natural"):
            if mode=="natural":
                calibration = calibrate(by_mode)
                for w,row in worlds.items():
                    for selected in (True,False):
                        for side in SIDES:
                            for arm in ("swap","undo"):
                                name = "positive" if (arm==policy(row))==selected else "null"
                                value = by_mode[name][w][side+"_"+arm+"_t0"]
                                assert value==8*int(((row["du"]<row["dx"])==(arm=="swap"))==selected)
            by_mode[mode] = {}
            for w,(r,starts,independent) in pairs.items():
                g = starts["undo"][0].adjacency
                world = worlds.setdefault(w,dict(world=w,n=r["n"],du=len(g[r["u"]]),dx=len(g[r["x"]])))
                sums = Counter()
                for side in SIDES:
                    for arm,start in starts.items():
                        for rep in range(8):
                            seed = int(sha(f"UC4T/{w}/{side}/{rep}".encode())[:16],16)
                            obs = path(r,start,side,mode,seed)
                            if rep==0 or mode=="natural":
                                audit = replay(r,independent[arm],side,mode,seed)
                            assert obs==audit
                            if mode!="natural":
                                assert all(obs[k]==int(mode=="positive") for k in KEYS)
                            row = dict(world=w,mode=mode,side=side,arm=arm,rep=rep,seed=seed,**obs)
                            if writer is None:
                                writer = csv.DictWriter(f,fieldnames=list(row),lineterminator="\n")
                                writer.writeheader()
                            writer.writerow(row)
                            sums.update({side+"_"+arm+"_"+k:obs[k] for k in KEYS})
                by_mode[mode][w] = sums
                if mode=="natural":
                    world.update(sums)
        print("replayed",len(pairs)*32,flush=True)
    rows = list(worlds.values())
    write_csv(d/"UC4T_dir_worlds.csv",rows)
    for r in rows:
        groups["lt" if r["du"]<r["dx"] else "gt" if r["du"]>r["dx"] else "eq"] += 1
    sizes = Counter(r["n"] for r in rows)
    enough = len(rows)>=240 and min(groups["lt"],groups["gt"],sizes[32],sizes[64])>=60
    def result(arm):
        if not enough:
            return dict(verdict="insufficient")
        import math
        import random
        gs = [[sum(r[s+"_"+policy(r)+"_t0"]-r[s+"_"+arm+"_t0"] for s in SIDES)
               for r in rows if r["n"]==n] for n in (32,64)]
        vs = sum(gs,[])
        a,b = sum(x>0 for x in vs),sum(x<0 for x in vs)
        p = min(1,2*sum(math.comb(a+b,k) for k in range(min(a,b)+1))/2**(a+b))
        rng = random.Random(28122654)
        den = 16*len(rows)
        dist = sorted(sum(sum(rng.choices(g,k=len(g))) for g in gs)/den for _ in range(20000))
        lo,hi = dist[249],dist[19749]
        return dict(verdict="gain" if a>b and p<=.025 and lo>0 else
                    "loss" if a<b and p<=.025 and hi<0 else "unresolved",
                    interval=[lo,hi],difference=sum(vs)/den,signs=[a,vs.count(0),b],p=p)
    tests = {arm:result(arm) for arm in ("swap","undo")}
    totals = {a:{k:sum(r[s+"_"+(policy(r) if a=="rule" else a)+"_"+k] for r in rows for s in SIDES)
                 for k in KEYS} for a in ("swap","undo","rule")}
    sources = [ROOT/"Documentation/Program/UC4T_direction.md",Path(__file__).resolve()]+[
        Path(m.__file__) for k,m in sys.modules.items()
        if (k.startswith("Tools.") or k=="relational_universe_sim") and getattr(m,"__file__",None)]
    data = dict(verified=True,screened=2048,pairs=len(rows),sizes=sizes,degrees=groups,counts=totals,
                tests=tests,better_than_both=all(t["verdict"]=="gain" for t in tests.values()),
                separated=True,calibration=calibration,censored=0,all=classify(rows),
                sources={str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in sources},
                evidence={p.name:sha(p.read_bytes()) for p in d.glob("UC4T_*")})
    (d/"UC4T_dir.json").write_text(json.dumps(data,indent=2,sort_keys=True)+"\n")
    print(sizes,groups,totals,tests)


if __name__=="__main__":
    run(Path(sys.argv[1]))
