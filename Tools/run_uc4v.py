"""UC4V matched exposure, fixed-window recurrence and measured references."""
from collections import Counter
from dataclasses import astuple
import gzip
import json
from pathlib import Path
import random
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from Tools.sample_uc4v import seed
from Tools.uc4u_observe import law, active_cores, classify, compact, live, original, sha
from Tools.uc4v_hazard import calibrate, measure
from Tools.uc4v_stats import summarize


def track(s,r,i):
    w=r["world"]
    u,x=r["u"],r["x"]
    old={r["a"],r["chosen"]}
    rng=random.Random(seed(w,i))
    marker=random.Random(seed(w,f"d/{i}"))
    events=[]
    def change():
        for _ in range(16384):
            e=law.attempt_step(s,rng)
            events.append(astuple(e))
            if len(events)>16384:
                raise RuntimeError("attempt limit")
            if e.changed:
                return e
        raise RuntimeError("stalled")
    rows=[]
    hits=[]
    previous=None
    def finish(e):
        if previous and e.kind=="slide" and e.unit_index==previous[0] and e.target==previous[1]:
            k=previous[2].get((e.unit_index,previous[3],e.carried,previous[4]))
            if k is not None:
                hits.append([len(rows)-1,k,e.unit_index,previous[3],e.carried,previous[4]])
    for t in range(24):
        c=active_cores(s)
        ok=x in s.adjacency.get(u,()) and u in c and x in c and c[u]==c[x]
        assert live(s,u,x)==ok
        if not ok:
            assert previous is None
            break
        q,targets,ds=measure(s,(u,x),old)
        e=change()
        finish(e)
        rows.append(q)
        previous=None
        if ds and e.kind=="slide" and {e.source,e.target}=={u,x} and len(s.adjacency[e.carried])==1:
            previous=(e.unit_index,e.source,targets,e.carried,marker.choice(ds))
    if previous:
        finish(change())
    assert rows
    return dict(q=rows,hits=hits,attempts=len(events),trace=sha(compact(events).encode()))


def run(d,batch,cal):
    pre=f"UC4V_{batch}_"
    path=d/(pre+"starts.jsonl")
    records=list(map(json.loads,path.read_text().splitlines()))
    assert len(records)==len({r["world"] for r in records})==5120
    pairs={}
    raw=d/(pre+"paths.jsonl.gz")
    with gzip.open(raw,"xt") as f:
        for idx,r in enumerate(records):
            n=32 if idx<2560 else 64
            index=6100+batch*2560+idx%2560
            assert r["world"]==f"t{n}-{index:04d}" and r["n"]==n and r["seed"]==309014000000+10000*n+index
            if "state" not in r:
                continue
            m,states=classify(r)
            assert r["options"]==sorted(set(m["fav"])&set(m["matched"]))
            if not r["options"]:
                assert "chosen" not in r
                continue
            w=r["world"]
            b=r["chosen"]
            assert b==random.Random(seed(w,"pick")).choice(r["options"])
            original(r)
            group=pairs[w]=[]
            for i in range(64):
                data=[]
                for k in (r["a"],b):
                    start=states[k][0]
                    obs=track(law.clone_state(start),r,i)
                    # Replay exactly the attempted UC3 events from fresh state.
                    h=law.clone_state(start)
                    rng=random.Random(seed(w,i))
                    replay=[astuple(law.attempt_step(h,rng)) for _ in range(obs["attempts"])]
                    assert sha(compact(replay).encode())==obs["trace"]
                    data.append(obs)
                f.write(compact(dict(world=w,i=i,undo=data[0],swap=data[1]))+"\n")
                group.append(data)
    print(batch,"pairs",len(pairs),flush=True)
    out=summarize(pairs,d/(pre+"worlds.csv"))
    sources=[ROOT/"Documentation/Program"/f"UC4V_{k}.md" for k in ("protocol","sampling")]
    sources.append(Path(__file__).resolve())
    sources.extend(Path(m.__file__) for name,m in sys.modules.items() if
                   (name.startswith("Tools.") or name=="relational_universe_sim") and getattr(m,"__file__",None))
    out.update(calibration=cal,screened=len(records),departures=sum("state" in r for r in records),
               sources={str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in sources},
               evidence={p.name:sha(p.read_bytes()) for p in (path,raw,d/(pre+"worlds.csv"))})
    with (d/(pre+"results.json")).open("x") as f:
        json.dump(out,f,indent=2,sort_keys=True)
        f.write("\n")
    print(batch,out["tests"],flush=True)


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Use assertions")
    cal=calibrate()
    print(cal,flush=True)
    for batch in (0,1):
        run(Path(sys.argv[1]),batch,cal)
