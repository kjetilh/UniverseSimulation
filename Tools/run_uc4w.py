"""UC4W follow-up and calibration. No outcome-dependent pair selection."""
from collections import Counter
from dataclasses import astuple
from pathlib import Path
import gzip
import json
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from Tools.uc4w_measure import law,prepare,first,probe,retained,independent,controls,stream
from Tools.uc4u_observe import compact,sha
from Tools.uc4w_stats import summarize

REPS=32


def run_path(r,arm,z,j,mode,kind,i,removed):
    s=law.clone_state(arm)
    assert s.units[j]==r["u"]
    rng=stream(r["world"],f"{kind}/{i}")
    target=(1<<len(z[2]))-1
    u,x=r["u"],r["x"]
    seq=[]
    alive=[]
    detail={}
    log=[]
    if mode!="free":
        expected,events=controls(arm,z,j,mode=="positive")
    else:
        events=None
    while len(seq)<14 and any(s.adjacency[h] for h in s.units):
        if len(log)>=16384:
            raise RuntimeError("attempt limit")
        if events is not None:
            if len(seq)==len(events):
                break
            e=events[len(seq)]
            actual=law.apply_event(s,e.unit_index,e.kind,e.carried if e.kind=="bud" else e.target)
            assert e==actual
        else:
            e=law.attempt_step(s,rng)
        log.append(astuple(e))
        if not e.changed:
            continue
        value=probe(s,z)
        assert value==probe(s,z,True)
        seq.append(value)
        alive.append(int(retained(s,u,x)))
        if value==target and not detail:
            detail=dict(event=astuple(e),occupied=int(all(any(h in s.units for h in edge) for edge in z[2])),
                        d=int(r["d"] in s.units))
            if kind=="S":
                cuts=z[2]+[(u,x)]
                v=retained(s,z[0],z[1],cuts)
                assert v==independent(s,z[0],z[1],cuts)
                detail.update(without=int(v))
            else:
                l,b=removed
                detail.update(rejoined=int(b in s.adjacency.get(l,())))
        if value<0:
            break
    t=first(seq,target)
    if mode!="free":
        assert seq==expected[:len(seq)]
        assert bool(t)==(mode=="positive")
    else:
        state=law.clone_state(arm)
        again=stream(r["world"],f"{kind}/{i}")
        assert [astuple(law.attempt_step(state,again)) for _ in log]==log
    return dict(seq=seq,center=alive,first=t,detail=detail if t else {},
                attempts=len(log),trace=sha(compact(log).encode()))


def main(d):
    rep=sys.argv[2:]==['rep']
    size=3200 if rep else 2048
    plans={}
    meta={}
    counts={}
    for block in (0,1):
        cases=list(map(json.loads,(d/f"UC4W_{block}_starts.jsonl").read_text().splitlines()))
        assert len(cases)==2*size
        counts[block]=dict(screened=len(cases),possible=sum(bool(r["tried"]) for r in cases),
                           selected=sum("chosen" in r for r in cases))
        for ix,r in enumerate(cases):
            n=32 if ix<size else 64
            i=(4100 if rep else 0)+size*block+ix%size
            w=r["world"]
            assert w==f"w{n}-{i:04d}" and r["seed"]==309015000000+10000*n+i
            if "chosen" in r:
                tests,info=prepare(r)
                meta[w]=dict(block=block,n=n,**info)
                for kind,plan in tests.items():
                    plans[w,kind]=(r,plan,info.get("R",{}).get("cut"))
    print(counts,Counter(k for _,k in plans),flush=True)
    mfile=d/"UC4W_cases.json"
    with mfile.open("x") as f:
        json.dump(meta,f,sort_keys=True,indent=2)
        f.write("\n")
    raw=d/"UC4W_paths.jsonl.gz"
    with gzip.open(raw,"xt") as f:
        for mode in ("null","positive","free"):
            c=Counter()
            for (w,k),(r,(pair,z,j),cut) in plans.items():
                for i in range(REPS):
                    if not i or mode=="free":
                        paths=[run_path(r,s,z,j,mode,k,i,cut) for s in pair]
                    f.write(compact(dict(world=w,mode=mode,kind=k,i=i,paths=paths))+"\n")
                    c[k]+=1
            print(mode,c,flush=True)
    out=summarize(d,meta)
    sources=[ROOT/"Documentation/Program"/f"UC4W_{k}.md" for k in ("protocol","sampling")]
    if rep:
        sources.append(ROOT/'Documentation/Program/UC4W_replication.md')
    sources.append(Path(__file__).resolve())
    sources.extend(Path(m.__file__) for name,m in sys.modules.items() if
                   (name.startswith("Tools.") or name=="relational_universe_sim") and getattr(m,"__file__",None))
    out.update(screen=counts,sources={str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in sources},
               evidence={p.name:sha(p.read_bytes()) for p in d.glob("UC4W_*")})
    with (d/"UC4W_results.json").open("x") as f:
        json.dump(out,f,indent=2,sort_keys=True)
        f.write("\n")
    print(out["tests"])


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Use assertions")
    main(Path(sys.argv[1]))
