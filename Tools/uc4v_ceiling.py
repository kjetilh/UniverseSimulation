"""Post-hoc diagnostic: distinguish lack of room from lack of movement."""
from collections import Counter,defaultdict
from dataclasses import astuple
import gzip
import json
from pathlib import Path
import random
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from Tools.sample_uc4v import seed
from Tools.uc4u_observe import law,classify,sha,compact
from Tools.uc4v_hazard import weight,score,moves


def probe(s,u,x,old):
    ds=sorted(s.adjacency[u]&s.adjacency[x]&set(s.units))
    stats=Counter()
    if not ds:
        return stats
    cache={}
    for i,h in enumerate(s.units):
        if h not in (u,x):
            continue
        y=x if h==u else u
        for c in s.adjacency[h]-old:
            if len(s.adjacency[c])!=1:
                continue
            p=4/(weight(s)*len(moves(s,i)))
            a=law.clone_state(s)
            law.apply_event(a,i,"slide",y,c)
            back=moves(a,i)
            q=p*4/(weight(a)*len(back)*len(ds))
            for target,e in back:
                if target!=h or e==c or e in old:
                    continue
                b=law.clone_state(a)
                law.apply_event(b,i,"slide",h,e)
                for d in ds:
                    if d not in cache:
                        cache[d]=score(s,h,y,d)
                    before=cache[d]
                    after=score(b,h,y,d)
                    stats[f"{before}{after}"]+=q
                    stats["any"]+=q
                    if before<2:
                        stats["room"]+=q
                    if after==2:
                        stats["full"]+=q
                    if after>before:
                        stats["gain"]+=q
                    if after<before:
                        stats["loss"]+=q
    return stats


def run(folder,i):
    f=lambda k:folder/f"UC4V_{i}_{k}"
    selected={r["world"]:r for r in map(json.loads,f("starts.jsonl").open()) if "chosen" in r}
    counts=Counter()
    totals=defaultdict(Counter)
    checked=0
    last=None
    for row in map(json.loads,gzip.open(f("paths.jsonl.gz"))):
        w=row["world"]
        r=selected[w]
        u,x,b,a,d=(r[k] for k in ("u","x","chosen","a","d"))
        if w!=last:
            last=w
            _,states=classify(r)
            counts["worlds"]+=1
            for arm,k in (("swap",b),("undo",a)):
                counts[arm+str(score(states[k][0],u,x,d))]+=1
        m=min(len(row[j]["q"]) for j in ("swap","undo"))
        counts["common"]+=m
        for arm,k in (("swap",b),("undo",a)):
            rng=random.Random(seed(w,row["i"]))
            s=law.clone_state(states[k][0])
            obs=row[arm]
            events=[]
            t=0
            for _ in range(obs["attempts"]):
                if t<m and (not events or events[-1][0]) and obs["q"][t][5]>0:
                    diag=probe(s,u,x,{a,b})
                    assert abs(diag["gain"]-obs["q"][t][2])<1e-13
                    totals[w,arm].update(diag)
                    checked+=1
                event=law.attempt_step(s,rng)
                events.append(astuple(event))
                t+=int(event.changed)
            assert sha(compact(events).encode())==obs["trace"]
            totals[w,arm]["m"]+=m
    out={}
    for arm in ("swap","undo"):
        avg=Counter()
        for w in selected:
            terms=totals[w,arm]
            for k,v in terms.items():
                if k!="m":
                    avg[k]+=v/terms["m"]/len(selected)
        assert abs(avg["any"]-sum(v for k,v in avg.items() if k.isnumeric()))<1e-13
        means=json.loads(f("results.json").read_bytes())["means"]
        assert abs(avg["gain"]-means[arm+"_rate"])<1e-13
        out[arm]=avg
    return dict(counts=counts,checked=checked,per_common_tick=out)


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    print(json.dumps([run(Path(sys.argv[1]),i) for i in (0,1)],indent=2,sort_keys=True))
