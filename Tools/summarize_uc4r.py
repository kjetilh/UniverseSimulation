"""Recompute UC4R world contrasts from the replayed pairs, plus descriptive checks."""
from collections import defaultdict, Counter
import csv
import gzip
import hashlib
import json
import math
from pathlib import Path
import random
import sys


def summarize(d):
    results = json.loads((d/"UC4R_results.json").read_bytes())
    audit = json.loads((d/"UC4R_audit.json").read_bytes())
    assert audit["verified"] and results["separated"] and results["worlds"] == audit["pairs"]
    for k, h in results["evidence"].items():
        assert hashlib.sha256((d/k).read_bytes()).hexdigest() == h
    for k, h in results["sources"].items():
        assert hashlib.sha256((Path(__file__).resolve().parents[1]/k).read_bytes()).hexdigest() == h
    data = defaultdict(Counter)
    counts = defaultdict(Counter)
    pairs = defaultdict(dict)
    keys = "pre post end y_core y_hit x_hit total old added lost edge".split()
    with gzip.open(d/"UC4R_paths.csv.gz","rt") as f:
        for r in csv.DictReader(f):
            arm, world, mode = r["arm"], r["world"], r["mode"]
            values = {k:int(r[k]) for k in keys}
            counts[mode].update({arm+"_"+k:v for k,v in values.items()})
            counts[mode][arm+"_paths"] += 1
            counts[mode][arm+"_stops"] += int(int(r["ticks"]) < 48)
            assert values["post"] - values["pre"] == 1+(arm=="leaf")
            assert values["total"] == values["added"] + values["old"]
            assert values["pre"] == values["lost"] + values["old"]
            if mode != "natural":
                assert values["y_hit"] == int(values["total"] > 0) == int(mode=="positive")
                continue
            data[world].update({arm+"_"+k:v for k,v in values.items()})
            pairs[world,int(r["rep"])][arm] = values
    assert counts == results["counts"]
    subgroup = defaultdict(Counter)
    groups = defaultdict(list)
    with (d/"UC4R_worlds.csv").open() as f:
        for rec in csv.DictReader(f):
            w = rec["world"]
            a = data.pop(w)
            assert all(a[k] == int(rec[k]) for k in a)
            for key in (rec["n"], "hosts="+rec["hosts"], "delay" if int(rec["delay"]) else "immediate"):
                subgroup[key].update(a)
                subgroup[key]["worlds"] += 1
            groups[int(rec["n"])].append(a)
    assert not data and len(pairs)==16*audit["pairs"]
    for k, test in results["tests"].items():
        diffs = [[w["leaf_"+k]-w["core_"+k] for w in groups[n]] for n in (32,64)]
        flat = sum(diffs, [])
        n = len(flat)
        assert n == audit["pairs"] and sum(flat)/(16*n) == test["difference"]
        pos = sum(v>0 for v in flat)
        neg = sum(v<0 for v in flat)
        p = sum(math.comb(pos+neg,k) for k in range(neg+1))/2**(pos+neg)
        assert p == test["p"] and [pos,n-pos-neg,neg]==test["signs"]
        rng = random.Random(28122026)
        dist = sorted(sum(g[int(len(g)*rng.random())] for g in diffs for _ in g)/(16*n) for _ in range(20000))
        assert [dist[499],dist[19499]] == test["interval"]
        assert test["verdict"] == ("insufficient" if n<128 else "supported"
                                   if dist[499]>0 and p<=.025 else "not_demonstrated")
    discordance = Counter()
    for p in pairs.values():
        assert p["leaf"]["pre"]==p["core"]["pre"]
        discordance[str(p["leaf"]["y_hit"])+str(p["core"]["y_hit"])] += 1
    return dict(verified=True, subgroups=subgroup, joint_y_leaf_core=discordance,
                confirmed=results["tests"])


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    d = Path(sys.argv[1])
    summary = summarize(d)
    (d/"UC4R_summary.json").write_text(json.dumps(summary, sort_keys=True, indent=2)+"\n")
    print(summary["confirmed"])
