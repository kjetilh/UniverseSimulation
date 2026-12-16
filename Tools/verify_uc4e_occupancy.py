"""Replay the final cohort without relying on the trial's setup or summary."""
from collections import Counter
from pathlib import Path
import csv
import gzip
import json
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from Tools import local_growth_candidate as law
from Tools.run_uc3g import restore, compact
from Tools.verify_uc4e import project, replay
from Tools.verify_uc4e_later import extract


def verify(folder):
    schedule={f"occ{n}-{i:02d}":(n,i) for n in (64,96) for i in range(40)}
    starts={}
    for line in (folder/"UC4E_occ_births.jsonl").read_text().splitlines():
        r=json.loads(line)
        n,i=schedule.pop(r["world"])
        # The run label is metadata. Replay the selected tree with the fresh seed.
        found=extract(r,n,i,202612200000,"occ")
        if "pair" not in found:
            continue
        c=found["pair"]
        w,j=c["w"],c["helper"]
        base=restore(c["state"])
        original=law.edge_set(base)
        for arm,endpoint in (("single",base.next_node_id),("double",w)):
            s=law.clone_state(base)
            y=law.apply_event(s,j,"bud",w).born
            law.apply_event(s,j,"bud",w)
            law.apply_event(s,j,"collapse",endpoint)
            assert law.edge_set(s)==original|{(w,y),(c["u"],y)}
            assert s.units[j]==endpoint and s.units[c["actor"]]==w
            assert s.units.count(w)==1+int(arm=="double")
            assert len(s.adjacency[w])==3
            starts[r["world"],arm]=(c,s,y)
    assert not schedule
    expected={(name,arm,mode,str(rep)) for name,arm in starts
              for mode in ("natural","collapse","no_collapse") for rep in range(8)}
    counts=Counter()
    with gzip.open(folder/"UC4E_occ_paths.csv.gz","rt") as f:
        for row in csv.DictReader(f):
            key=tuple(row[k] for k in ("world","arm","mode","rep"))
            expected.remove(key)
            c,s,y=starts[key[:2]]
            w=c["w"]
            mode=row["mode"]
            if mode=="collapse":
                test=law.clone_state(s)
                moves=json.loads(row["forced_moves"])
                for i,kind,target,removed in moves:
                    e=law.apply_event(test,i,kind,target)
                    assert e.removed==removed
                assert w not in test.adjacency and len(moves)==int(row["collapse"])<=16
            else:
                actor=sum(h in project(s,w).adjacency for h in s.units[:c["actor"]])
                if mode=="no_collapse":
                    row["mode"]="positive"
                replay(project(s,w),actor,y,c,row)
            counts[mode]+=1
    assert not expected
    print(compact(dict(verified=True,prefixes=80,starts=len(starts),paths=sum(counts.values()),by_mode=counts)))


if __name__=="__main__":
    verify(Path(sys.argv[1]))
