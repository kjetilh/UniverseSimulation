"""Post hoc controlled comparison of all legal carries at the observed arrival."""
import gzip
import json
from collections import Counter
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from Tools.verify_uc4x import starts, injured, edge, connect, law, ARMS, sha
from Tools.uc4x_walk import linked


def analyze(p):
    data={r["world"]:(r,injured(r)) for r in starts(p)}
    summary={a:Counter() for a in ARMS}
    rows=[]
    for line in gzip.open(p/"UC4X_paths.jsonl.gz","rt"):
        row=json.loads(line)
        if row["mode"]!="free":
            continue
        r,pair=data[row["world"]]
        for arm,(base,j,k),t in zip(ARMS,pair,row["paths"]):
            if "cut" not in t:
                continue
            h=law.clone_state(base)
            u,x=r["u"],r["x"]
            for i,kind,a,b,m in t["first"]["events"][:-1]:
                assert h.units[i]==a
                e=law.apply_event(h,i,kind,m if kind=="bud" else b,m if kind=="slide" else None)
                assert e.target==b
            i,kind,v,b,c=t["first"]["events"][-1]
            assert [i,kind,b]==[j,"slide",u] and h.units[j]==v
            es=set(law.edge_set(h))-{edge(u,v)}
            before=connect(es,x,u)
            choices=[]
            for dest,l in law.admissible_moves(h,j):
                if dest!=u:
                    continue
                q=law.clone_state(h)
                law.apply_event(q,j,"slide",u,l)
                law.apply_event(q,j,"cut",v)
                # A re-created U-X would end the first window before arrival.
                if l==x:
                    continue
                assert x not in q.adjacency[u]
                ok=linked(q,u,x)
                assert ok==connect((es-{edge(v,l)})|{edge(u,l)},x,u)
                choices.append((l,ok))
            after=dict(choices)[c]
            win=t["next"]["stop"]=="hit"
            assert after==(t["next"]["stop"]!="split")
            sensitive=len(set(dict(choices).values()))>1
            z=summary[arm]
            z["cases"]+=1
            z["connected_before"]+=int(before)
            z["connected_after"]+=int(after)
            z["created"]+=int(not before and after)
            z["lost"]+=int(before and not after)
            z["multiple"]+=int(len(choices)>1)
            z["sensitive"]+=int(sensitive)
            z["sensitive_success"]+=int(sensitive and after)
            z["sensitive_failure"]+=int(sensitive and not after)
            z["sensitive_hit"]+=int(sensitive and win)
            z["created_hit"]+=int(win and not before)
            z["created_sensitive_hit"]+=int(win and not before and sensitive)
            z["expected_connected"]+=sum(dict(choices).values())/len(choices)
            rows.append(dict(world=r["world"],i=row["i"],arm=arm,arrival=[v,u,c],before=before,
                             after=after,hit=win,choices=choices))
    return dict(post_hoc=True,arms=summary,rows=rows,code=sha(Path(__file__).read_bytes()))


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    print(json.dumps(analyze(Path(sys.argv[1])),sort_keys=True))
