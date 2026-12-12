"""Exploratory checks after opening UC3U. No additional decision gate."""
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean
import csv
import gzip
import json
import math

data = Path(__file__).resolve().parents[1] / "Documentation/Program"
choices = list(map(json.loads,(data/"UC3U_choices.jsonl").read_text().splitlines()))
with (data/"UC3U_worlds.csv").open() as f:
    worlds = list(csv.DictReader(f))
deltas = [float(w["delta"]) for w in worlds]
loo = [mean(deltas[:i]+deltas[i+1:]) for i in range(len(deltas))]
n = sum(x!=0 for x in deltas)
minority = min(sum(x>0 for x in deltas),sum(x<0 for x in deltas))
fates = defaultdict(Counter)
groups = defaultdict(Counter)
degree = []
for c in choices:
    degree.append(Counter(u for edge in c["state"]["edges"] for u in edge))
with gzip.open(data/"UC3U_followups.csv.gz","rt") as f:
    for row in csv.DictReader(f):
        if row["mode"] != "natural":
            continue
        arm = row["anchor_type"]
        fates[row["world"]][arm,row["fate"]] += 1
        i = int(row["choice"])
        groups[i,row["j"]][arm] = (degree[i][int(row["anchor"])],int(row["hit"]))
strata = defaultdict(list)
for pair in groups.values():
    a,x = pair["old"]
    b,y = pair["new"]
    strata["higher" if a>b else "lower" if a<b else "equal"].append(x-y)
print(json.dumps(dict(post_hoc=True, leave_one_world_out=[min(loo),max(loo)],
    two_sided_sign_p=min(1,2*sum(math.comb(n,i) for i in range(minority+1))/2**n),
    start_size={size:mean(float(w["delta"]) for w in worlds if w["n"]==size) for size in ("32","96")},
    fate_deltas={k:mean(2*(v["old",k]-v["new",k])/sum(v.values()) for v in fates.values())
                 for k in ("core","outside","collapse","split")},
    old_neighbor_degree_pooled={k:dict(pairs=len(v),delta=mean(v)) for k,v in strata.items()}),
    indent=2,sort_keys=True))
