"""Post hoc replay of the two realized fresh hits and their cut scores."""
from pathlib import Path
import sys
import random
import json
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from Tools.sample_uc4v import seed
from Tools.uc4u_observe import law,classify
from Tools.uc4v_hazard import score


def examples(d):
    for i in range(2):
        prefix=f"UC4V_{i}_"
        for w,j,arm,t,actor,c,e,dv in json.loads((d/(prefix+'audit.json')).read_bytes())["fresh_hits"]:
            r=next(r for r in map(json.loads,(d/(prefix+'starts.jsonl')).open()) if r['world']==w)
            _,states=classify(r)
            u,x=r["u"],r["x"]
            rng=random.Random(seed(w,j))
            s=law.clone_state(states[r['chosen'] if arm=='swap' else r['a']][0])
            history=[]
            for k in range(t+3):
                ds=s.adjacency[u]&s.adjacency[x]&set(s.units)
                history.append(dict(t=k,scores={l:score(s,u,x,l) for l in ds}))
                if k==t+2:
                    break
                for _ in range(16384):
                    z=law.attempt_step(s,rng)
                    if z.changed:
                        break
                assert z.changed
                if k>=t:
                    assert z.kind=="slide" and z.unit_index==actor and {z.source,z.target}=={u,x}
                    assert z.carried==(c if k==t else e)
                history[-1]["event"]=vars(z)
            assert history[t+2]["scores"][dv]>history[t]["scores"][dv]
            yield dict(world=w,arm=arm,rep=j,from_tick=t,u=u,x=x,a=r["a"],b=r["chosen"],d=dv,history=history)


if __name__=="__main__":
    print(json.dumps(list(examples(Path(sys.argv[1]))),indent=2,sort_keys=True))
