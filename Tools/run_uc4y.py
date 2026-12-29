"""Calibrate and measure UC4Y on the registered pairs."""
import csv
import gzip
import json
from collections import Counter
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from Tools.sample_uc4y import ROOT, sha, compact
from Tools.uc4y_walk import run, pair, metrics, ARMS, REPS
from Tools.uc4w_stats import test


def load(d):
    rows=[]
    seen=set()
    for r in map(json.loads,gzip.open(d/"UC4Y_starts.jsonl.gz","rt")):
        n,i=r["n"],r["i"]
        assert n in (32,64) and 0<=i<4096 and r["block"]==i//2048
        assert r["world"]==f"y{n}-{i:04d}" and r["world"] not in seen
        assert r["seed"]==309040000000+100000*n+i
        seen.add(r["world"])
        if "state" in r:
            rows.append(r)
    assert len(seen)==8192 and len(rows)==223
    return rows


def main(d):
    cases=[(r,pair(r)) for r in load(d)]
    refs={}
    rows=[]
    n=len(cases)*REPS
    with gzip.open(d/"UC4Y_paths.jsonl.gz","xt") as f:
        def emit(r,goal,i,paths):
            f.write(compact(dict(world=r["world"],goal=goal,i=i,paths=paths))+"\n")
        for goal in range(4):
            counts=Counter()
            for r,bases in cases:
                paths=[run(s,r,0,goal) for s in bases]
                for i in range(REPS):
                    emit(r,goal,i,paths)
                    for arm,path in zip(ARMS,paths):
                        m=metrics(path)
                        for k in range(1,4):
                            assert m[f"hit{k}"]==m[f"forced{k}"]==m[f"strict{k}"]==int(k<=goal)
                            counts[f"{arm}{k}"]+=m[f"hit{k}"]
            refs[goal]=counts
        for k in (2,3):
            for a,b in [(0,3),(3,0),(3,3)]:
                assert refs[a][f"two{k}"]-refs[b][f"one{k}"]==n*((a>b)-(a<b))
        print("References",refs,flush=True)
        for r,bases in cases:
            c=Counter()
            for i in range(REPS):
                paths=[run(s,r,i) for s in bases]
                emit(r,None,i,paths)
                for arm,path in zip(ARMS,paths):
                    c.update({arm+"_"+k:v for k,v in metrics(path).items()})
            rows.append(dict(world=r["world"],n=r["n"],block=r["block"],**c))
    with (d/"UC4Y_worlds.csv").open("x",newline="") as f:
        wr=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n")
        wr.writeheader()
        wr.writerows(rows)
    gates={k:test([dict(row,delta=(row["two_"+k]-row["one_"+k])/REPS) for row in rows])
           for k in ("hit2","hit3")}
    totals={key:sum(row[key] for row in rows) for key in c}
    src=[Path(p.__file__) for key,p in list(sys.modules.items())
         if key.startswith("Tools.") and getattr(p,"__file__",None)]
    src+=[Path(__file__).resolve()]+[ROOT/f"Documentation/Program/UC4Y_{k}.md" for k in ("sampling","protocol")]
    out=dict(worlds=len(rows),per_arm=n,tests=gates,totals=totals,references=refs,
             sources={str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in src},
             files={p.name:sha(p.read_bytes()) for p in d.glob("UC4Y_*")})
    (d/"UC4Y_results.json").write_text(json.dumps(out,indent=2,sort_keys=True)+"\n")
    print(gates,totals,flush=True)


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    main(Path(sys.argv[1]))
