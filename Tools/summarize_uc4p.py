"""Recompute the four UC4P decisions from verified counts and describe scope."""
from collections import Counter, defaultdict
import csv
import gzip
from hashlib import sha256
import json
import math
from pathlib import Path
from random import Random
import sys


def summarize(out):
    result = json.loads((out/"UC4P_results.json").read_text())
    audit = json.loads((out/"UC4P_audit.json").read_text())
    assert audit["verified"] and result["controls_separated"] and audit["sha256"] == result["evidence"]
    for path, digest in audit["sha256"].items():
        assert sha256((out/path).read_bytes()).hexdigest() == digest
    summaries = defaultdict(Counter)
    strata = defaultdict(Counter)
    armed = defaultdict(dict)
    totals = defaultdict(Counter)
    with gzip.open(out/"UC4P_paths.csv.gz", "rt") as handle:
        for r in csv.DictReader(handle):
            key = r["arm"], r["mode"]
            totals[key]["paths"] += 1
            totals[key]["stopped"] += int(int(r["ticks"]) < 48)
            if r["mode"] != "natural":
                for k in ("w_hit", "direct_count", "union_count", "all_count"):
                    assert int(r[k]) == int(r["mode"] == "positive")
    for a in ("free", "other", "help", "double"):
        assert {totals[a, mode]["paths"] for mode in ("positive", "null", "natural")} == {16*audit["starts"][a]}
    with (out/"UC4P_worlds.csv").open() as handle:
        for r in csv.DictReader(handle):
            arm = r.pop("arm")
            world = r.pop("world")
            n, odd = int(r.pop("n")), int(r.pop("v_odd"))
            values = Counter({k:int(v) for k,v in r.items()})
            values.update(worlds=1, paths=16, v_only=values["union_count"] - values["direct_count"],
                          elsewhere=values["all_count"] - values["union_count"])
            assert min(values.values()) >= 0
            summaries[arm].update(values)
            for stratum in ("v_odd" if odd else "v_even", str(n)):
                strata[stratum+"/"+arm].update(values)
            if arm != "free":
                armed[world][arm] = (n, odd, values)
    for arms in armed.values():
        n, odd, help_w = arms["help"]
        assert all((size, parity) == (n, odd) for size, parity, _ in arms.values())
        assert help_w["initial_p"] - arms["other"][2]["initial_p"] == 2*(1-odd)
    for label, k, control in [("direct","w_hit","other"), ("union","union_count","other"),
                               ("all","all_count","other"), ("placement","w_hit","double")]:
        test = result["tests"][label]
        groups = defaultdict(list)
        for pair in armed.values():
            n, odd, a = pair["help"]
            groups[n].append(a[k] - pair[control][2][k])
        diffs = groups[64] + groups[96]
        m = len(diffs)
        assert m == test["worlds"] and test["control"] == control and test["metric"] == k
        assert sum(diffs)/(16*m) == test["difference"]
        minus = sum(x < 0 for x in diffs)
        plus = sum(x > 0 for x in diffs)
        assert [plus, m-minus-plus, minus] == test["signs"]
        p = sum(math.comb(plus+minus,j) for j in range(minus+1))/2**(plus+minus)
        assert p == test["p"]
        rng = Random(20261216)
        sampled = sorted(sum(a[int(rng.random()*len(a))] for a in (groups[64],groups[96])
                             for _ in a)/(16*m) for _ in range(20000))
        assert test["interval"] == [sampled[499], sampled[19499]]
        decision = ("insufficient" if m<128 else "supported"
                    if sampled[499]>0 and p <= 0.05/4 else "not_demonstrated")
        assert test["verdict"] == decision
    return dict(verified=True, totals=summaries, subgroups=strata,
                early_stops={a:totals[a,"natural"]["stopped"] for a in summaries},
                tests=result["tests"])


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    d = Path(sys.argv[1])
    summary = summarize(d)
    (d/"UC4P_summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True)+"\n")
    print(json.dumps(summary["totals"], sort_keys=True))
