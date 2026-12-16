"""Reconstruct predeclared world statistics, then produce descriptive event decompositions."""
from collections import Counter, defaultdict
import csv
import gzip
import hashlib
import json
import math
from pathlib import Path
import random
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from Tools.uc4e import simulate
from Tools.uc4e_occupancy import paired
from Tools.run_uc3g import restore

D=ROOT/"Documentation/Program"
REVS={"confirm":"4a116a7a3adc4e5c21487c76814e93a9ce209bd3",
      "later":"867f4dc84261cb12e78d42007fd031f3252f0780",
      "occ":"8604b9865399af1950ef0ec755d08111e21f0bcf"}


def load(name):
    return json.loads((D/f"UC4E_{name}.json").read_bytes())


def audit():
    proof={}
    for phase,rev in REVS.items():
        report=load(phase)
        for path,digest in report["sources"].items():
            data=subprocess.check_output(["git","-C",str(ROOT),"show",rev+":"+path])
            assert hashlib.sha256(data).hexdigest()==digest
        for name,digest in report.get("evidence",{}).items():
            assert hashlib.sha256((D/name).read_bytes()).hexdigest()==digest
        stem="" if phase=="confirm" else phase+"_"
        with gzip.open(D/f"UC4E_{stem}paths.csv.gz","rt") as f:
            rows=list(csv.DictReader(f))
        batches=defaultdict(Counter)
        for r in rows:
            if r["mode"]!="natural":
                continue
            value=r["state16"]==("collapsed" if phase=="occ" else "core")
            batches[r["world"]][r["arm"]]+=int(value)
        with (D/f"UC4E_{stem}worlds.csv").open() as stream:
            worlds=list(csv.DictReader(stream))
        groups=defaultdict(lambda:defaultdict(list))
        for w in worlds:
            a=batches[w["world"]]
            if phase=="confirm":
                for k in a:
                    assert float(w[k])==a[k]/8
                diffs={"extra":a["three_on"]-a["two_on"],"move":a["two_off"]-a["two_on"],
                       "bare_move":a["bare_off"]-a["bare_on"],
                       "interaction":a["three_on"]+a["two_off"]-a["two_on"]-a["three_off"]}
            elif phase=="later":
                diffs={"delta":a["help"]-a["other"]}
            else:
                diffs={"delta":a["double"]-a["single"]}
            for k,v in diffs.items():
                assert float(w[k])==v/8
                groups[w.get("phase",phase),k][int(w["n"])].append(v)
        for (label,k),by_n in groups.items():
            if phase=="confirm":
                stats=load(label)["tests"][k]
            else:
                stats=report.get("analysis",report)
            diffs=sum(by_n.values(),[])
            pos=sum(v>0 for v in diffs)
            neg=sum(v<0 for v in diffs)
            n=len(diffs)
            assert [pos,n-pos-neg,neg]==stats["signs"]
            p=sum(math.comb(pos+neg,i) for i in range(neg+1))/2**(pos+neg)
            assert p==stats["p"]
            rng=random.Random(16122026)
            boot=sorted(sum(sum(rng.choices(g,k=len(g))) for g in by_n.values())/(8*n) for _ in range(20000))
            assert [boot[499],boot[19499]]==stats["interval"]
            assert sum(diffs)/(8*n)==stats.get("delta",stats.get("difference"))
            if label!="pilot":
                assert stats["verdict"]=="supported" and p<=.05/6 and boot[499]>0
            proof[label+"/"+k]=dict(n=n,p=p,interval=stats["interval"])
    return proof


def cases():
    records={d["world"]:d for d in map(json.loads,(D/"UC4E_occ_births.jsonl").read_text().splitlines())}
    with gzip.open(D/"UC4E_occ_paths.csv.gz","rt") as f:
        rows=[r for r in csv.DictReader(f) if r["mode"]=="natural"]
    sequences={}
    counts=Counter()
    for r in rows:
        is_case=r["world"]=="occ64-05" and r["rep"]=="5"
        if not is_case and not (r["arm"]=="double" and 0<int(r["collapse"])<=16):
            continue
        c=records[r["world"]]["found"]["pair"]
        y,arms=paired(c)
        events=[]
        result=simulate(arms[r["arm"]],c,y,int(r["rep"]),"natural",events)
        assert result["trace_sha256"]==r["trace_sha256"]
        if r["arm"]=="double":
            first=events[result["departure"]-1]
            assert first[4]==c["w"]
            counts[first[2]]+=1
        if is_case:
            sequences[r["arm"]]=dict(world=r["world"],rep=5,w=c["w"],u=c["u"],v=c["v"],y=y,events=events,
                                       state16=r["state16"],state48=r["state48"])
    return dict(first_departure_before_double_collapse=counts,illustration=sequences)


if __name__=="__main__":
    print(json.dumps(dict(revisions=REVS,stats=audit(),exploratory=cases()),indent=2))
