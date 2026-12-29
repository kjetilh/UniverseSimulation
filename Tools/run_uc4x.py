"""UC4X paired transport. All calibration rows precede all free paths."""
from collections import Counter
import csv
import gzip
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from Tools.sample_uc4x import compact, sha
from Tools.uc4x_walk import injured, trial, measures
from Tools.uc4w_stats import test

ARMS=("undo","swap")
MODES={"null":(0,0),"single":(1,0),"positive":(1,1)}
REPS=32


def starts(folder):
    rows=[]
    seen=set()
    with gzip.open(folder/"UC4X_starts.jsonl.gz","rt") as f:
        for r in map(json.loads,f):
            n=r["n"]
            i=r["seed"]-309016000000-n*100000
            assert 0<=i<65536 and n in (32,64) and r["block"]==i//32768
            assert r["world"]==f"x{n}-{i:05d}" and r["world"] not in seen
            seen.add(r["world"])
            if "cut" in r:
                rows.append(r)
    assert len(seen)==131072
    return rows


def write(folder,records):
    references={}
    cases=[(r,injured(r)) for r in records]
    rows=[]
    with gzip.open(folder/"UC4X_paths.jsonl.gz","xt") as f:
        def emit(r,m,i,trials):
            f.write(compact(dict(world=r["world"],mode=m,i=i,paths=trials))+"\n")
        for m,expect in MODES.items():
            refs=Counter()
            for r,pair in cases:
                paths=[trial(s,r,0,m) for s in pair]
                for i in range(REPS):
                    emit(r,m,i,paths)
                    for arm,path,s in zip(ARMS,paths,pair):
                        stats=measures(path,s[1])
                        assert (stats["first"],stats["second"])==expect
                        for key in ("first","second"):
                            refs[arm+"_"+key]+=int(stats[key])
                        refs[arm]+=1
            references[m]=refs
        n=len(cases)*REPS
        for k in ("first","second"):
            for a,b,delta in (("null","positive",-1),("positive","null",1),("positive","positive",0)):
                assert references[a]["swap_"+k]-references[b]["undo_"+k]==delta*n
        print("calibration",references,flush=True)
        for r,pair in cases:
            row={k:r[k] for k in ["world","block","n"]}
            c=Counter()
            for i in range(REPS):
                paths=[trial(s,r,i,"free") for s in pair]
                emit(r,"free",i,paths)
                for arm,path,s in zip(ARMS,paths,pair):
                    for key,v in measures(path,s[1]).items():
                        c[arm+"_"+key]+=int(v)
            rows.append(dict(**row,**c))
    with (folder/"UC4X_worlds.csv").open("x",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    tests={}
    for key in ("first","second"):
        tests[key]=test([dict(row,delta=(row["swap_"+key]-row["undo_"+key])/REPS) for row in rows])
    totals={k:sum(row[k] for row in rows) for k in c}
    paths=[Path(p.__file__) for name,p in list(sys.modules.items())
           if name.startswith("Tools.") and getattr(p,"__file__",None)]
    paths+=[Path(__file__).resolve()]+list((ROOT/"Documentation/Program").glob("UC4X_*.md"))
    digests={str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in paths}
    files={p.name:sha(p.read_bytes()) for p in folder.glob("UC4X_*")}
    result=dict(worlds=len(rows),per_arm=n,tests=tests,totals=totals,references=references,
                sources=digests,files=files)
    (folder/"UC4X_results.json").write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
    print(tests,totals,flush=True)


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    folder=Path(sys.argv[1])
    write(folder,starts(folder))
