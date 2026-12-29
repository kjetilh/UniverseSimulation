"""Independent cuts, edge rewrites and visits, plus deterministic replay."""
from collections import Counter, defaultdict
import csv
import gzip
from itertools import combinations
import json
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from Tools.verify_uc4y import audit
from Tools.run_uc4z import ROOT, load, pair, run, test, REPS, ARMS, sha
from Tools.sample_uc4z import law, compact, one
from Tools.verify_uc4x import edge, connect


def shortest(E,u,x):
    prev={u:None}
    todo=[u]
    for v in todo:
        for a,b in sorted(E):
            if v in (a,b):
                t=b if v==a else a
                if t not in prev:
                    prev[t]=v
                    todo.append(t)
    if x not in prev:
        return []
    path=[x]
    while path[-1]!=u:
        path.append(prev[path[-1]])
    return path[::-1]


def verify_start(r,bases):
    assert compact(one(r["n"],r["i"],True))==compact(r)
    u,x=r["u"],r["x"]
    w,=bases[0].adjacency[u]&bases[0].adjacency[x]
    obj=dict(w=w)
    for name,s in zip(ARMS,bases):
        E=set(law.edge_set(s))
        assert all(connect(E-{e},u,x) for e in E)
        cut=next((a,b) for a,b in combinations(sorted(E),2) if not connect(E-{a,b},u,x))
        backup=shortest(E-{edge(u,w),edge(w,x)},u,x)
        bypass=shortest({e for e in E if w not in e},u,x)
        assert backup and bool(bypass)==(name=="separate")
        assert name=="separate" or w in backup
        obj[name]=dict(cut=cut,backup=backup,bypass=bypass)
    return obj




def verify(d):
    result=json.loads((d/"UC4Z_results.json").read_bytes())
    for root,key in ((ROOT,"sources"),(d,"files")):
        for file,value in result[key].items():
            assert sha((root/file).read_bytes())==value
    starts={}
    witnesses={}
    for r in load(d):
        bases=pair(r)
        witnesses[r["world"]]=verify_start(r,bases)
        starts[r["world"]]=(r,bases)
    counts=defaultdict(Counter)
    refs=defaultdict(Counter)
    seen=set()
    cached={}
    for row in map(json.loads,gzip.open(d/"UC4Z_paths.jsonl.gz","rt")):
        w,g,i=row["world"],row["goal"],row["i"]
        r,bases=starts[w]
        assert 0<=i<REPS and (w,g,i) not in seen and len(row["paths"])==2
        seen.add((w,g,i))
        for arm,s,path in zip(ARMS,bases,row["paths"]):
            if g is None:
                assert path==run(s,r,i)
                counts[w,arm].update(audit(r,s,path))
            else:
                key=(w,g,arm)
                if key not in cached:
                    assert path==run(s,r,i,g)
                    cached[key]=(path,audit(r,s,path))
                prev,c=cached[key]
                assert prev==path
                for k in (1,2,3):
                    assert c[f"hit{k}"]==int(k<=g)
                    refs[str(g)][arm+str(k)]+=c[f"hit{k}"]
    assert len(seen)==len(starts)*5*REPS and result["references"]==refs
    rows=list(csv.DictReader((d/"UC4Z_worlds.csv").open()))
    assert set(starts)=={r["world"] for r in rows} and len(rows)==len(starts)
    for row in rows:
        w=row["world"]
        for key,val in row.items():
            if key=="world":
                continue
            arm,_,name=key.partition("_")
            assert int(val)==(counts[w,arm][name] if name else starts[w][0][key])
    details={a:sum((counts[w,a] for w in starts),Counter()) for a in ARMS}
    for key,v in result["totals"].items():
        arm,name=key.split("_",1)
        assert v==details[arm][name]
    for k in ("hit2","hit3"):
        rows=[dict(n=r["n"],block=r["block"],delta=(counts[w,"separate"][k]-counts[w,"shared"][k])/REPS)
              for w,(r,_) in starts.items()]
        assert test(rows)==result["tests"][k]
    return dict(verified=True,pairs=len(seen),witnesses=witnesses,details=details,
                code=sha(Path(__file__).read_bytes()),observer=sha((ROOT/"Tools/verify_uc4y.py").read_bytes()),results=sha((d/"UC4Z_results.json").read_bytes()))


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    print(json.dumps(verify(Path(sys.argv[1])),indent=2,sort_keys=True))
