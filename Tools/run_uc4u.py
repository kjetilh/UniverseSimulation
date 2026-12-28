"""Observe spontaneous returns, then estimate within-world retention conditional on the move."""
from collections import Counter
import gzip
import json
from pathlib import Path
import random
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from Tools.uc4u_observe import law, compact, sha, original, classify, draw, seed, path, restore, project
from Tools.uc4u_analysis import analyze

PROGRAM=ROOT/"Documentation/Program"
INPUTS=[PROGRAM/f"UC4T_{p}starts.jsonl" for p in ("","dir_")]


def trials(r,m,starts,mode):
    w=r["world"]
    if mode=="natural":
        base,rng=original(r)
        for i in range(-1,128):
            if i>=0:
                rng=random.Random(seed(w,"free",i))
            rng2=random.Random()
            rng2.setstate(rng.getstate())
            choice,h=draw(base,r,rng)
            check,t=draw(base,r,rng2,True)
            assert choice==check and t==h
            b=choice["b"]
            info={}
            if b!=-1:
                assert project(h,r["u"])==starts[b][0] or (
                    project(h,r["u"]).adjacency==starts[b][0].adjacency and
                    project(h,r["u"]).units==starts[b][0].units)
                if m["F"]:
                    info=path(r,starts[b],b,"free",rng,False)
                    assert info==path(r,starts[b],b,"free",rng2,True)
            yield dict(world=w,mode=mode,kind="choice",rep=i,fav=int(b in m["fav"]),b=b,choice_attempts=choice["attempts"],choice_trace=choice["trace"],**info)
    else:
        b=m["fav"][0] if mode=="positive" and m["F"] else m["A"]
        h=restore(r["state"])
        e=law.apply_event(h,r["actor"],"slide",r["u"],b)
        assert e.target==r["u"] and e.unit_index==r["actor"] and e.carried==b
        assert (b in m["fav"])==(mode=="positive" and bool(m["F"]))
        for i in range(-1,128):
            yield dict(world=w,mode=mode,kind="choice",rep=i,b=b,fav=int(b in m["fav"]),attempts=1)
    if m["F"]:
        for b,start in starts.items():
            for i in range(16):
                if mode=="natural" or i==0:
                    stream=seed(w,"pair",i)
                    obs=path(r,start,b,mode,random.Random(stream),False)
                    assert obs==path(r,start,b,mode,random.Random(stream),True)
                    if mode!="natural":
                        assert (obs["last"]==24)==bool(obs["pattern12"])==(mode=="positive")
                        if mode=="positive" and b==m["A"]:
                            assert set(obs["pattern12"])==set(starts)-{b}
                yield dict(world=w,mode=mode,kind="pair",rep=i,b=b,fav=int(b in m["fav"]),**obs)


def run(d,fresh=None):
    if not __debug__:
        raise RuntimeError("Assertions required")
    if fresh is None:
        d.mkdir(exist_ok=False)
    inputs = INPUTS if fresh is None else [fresh]
    records=[r for f in inputs for r in map(json.loads,f.read_text().splitlines())]
    assert len(records)==5120 and len({r["world"] for r in records})==5120
    cases=[]
    for r in records:
        if "state" in r:
            m,starts=classify(r)
            cases.append((r,m,starts))
    if fresh is None:
        assert len(cases)==875
    (d/"UC4U_choices.jsonl").write_text("".join(compact(m)+"\n" for _,m,_ in cases))
    print("worlds",len(cases),"with opportunity",sum(bool(m["F"]) for _,m,_ in cases),flush=True)
    with gzip.open(d/"UC4U_paths.jsonl.gz","wt") as out:
        for mode in ("null","positive","natural"):
            ct=Counter()
            for r,m,starts in cases:
                for row in trials(r,m,starts,mode):
                    out.write(compact(row)+"\n")
                    ct[row["kind"]]+=1
            print(mode,dict(ct),flush=True)
    prefix="UC4U_"
    if fresh is not None:
        prefix="UC4U_rep_"
    sources=(INPUTS if fresh is None else [PROGRAM/"UC4U_replication.md",ROOT/"Tools/replicate_uc4u.py"])+[PROGRAM/"UC4U_protocol.md",Path(__file__).resolve()]+[
        Path(mod.__file__) for name,mod in sys.modules.items()
        if (name.startswith("Tools.") or name=="relational_universe_sim") and getattr(mod,"__file__",None)]
    result=analyze(d,len(cases))
    if fresh is not None:
        for suffix in ('choices.jsonl','paths.jsonl.gz','worlds.csv'):
            (d/('UC4U_'+suffix)).rename(d/(prefix+suffix))
    result.update(sources={str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in sources},
                  evidence={p.name:sha(p.read_bytes()) for p in d.glob("UC4U_*")})
    (d/(prefix+"results.json")).write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
    print(result["tests"],flush=True)


if __name__=="__main__":
    run(Path(sys.argv[1]))
