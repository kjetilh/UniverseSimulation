"""Post-hoc ordering check, restricted to the preregistered direct hits.

Each recorded row is the history of a distinct successful child.
Rows with a second-generation example include all events needed to locate it.
"""
from collections import Counter, defaultdict
import csv
from dataclasses import astuple
import gzip
import hashlib
import json
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from Tools.run_uc4p import active_core, compact, even_nodes, law, q, setups, sha


def ordering(c, start, record):
    w = c["w"]
    s = law.clone_state(start)
    rng = random.Random(int(record["seed"]))
    history = []
    digest = hashlib.sha256()
    parity = even_nodes(s)
    for _ in range(int(record["attempts"])):
        event = law.attempt_step(s, rng)
        digest.update((compact(astuple(event))+"\n").encode())
        if not event.changed:
            continue
        after = even_nodes(s)
        assert (parity ^ after) == ({event.carried} if event.kind in ("collapse", "bud") else set())
        history.append((event, parity, after))
        parity = after
    assert digest.hexdigest() == record["trace_sha256"] and len(history) == 48
    active = parity & active_core(s)
    children = []
    for i, (e, prior, _) in enumerate(history[:24], 1):
        b = e.born
        if b not in active or w not in (e.source, e.carried):
            continue
        flips = [(t, ev.kind) for t, (ev, pre, post) in enumerate(history, 1) if b in (pre ^ post)]
        assert len(flips) % 2 == 1 and flips[0][0] > i
        last, cause = flips[-1]
        use = [(t, "source" if b == ev.source else "target" if b == ev.target else "anchor")
               for t, (ev, _, _) in enumerate(history, 1)
               if t > 24 and (b in (ev.source, ev.target) or (ev.kind == "bud" and ev.carried == b))]
        if not use:
            continue
        own = [t for t, role in use if role in ("source", "target")]
        subsequent = [t for t in own if t > last]
        also = [(t, ev.born) for t, (ev, _, _) in enumerate(history, 1)
                if t > 24 and ev.born in active and b in (ev.source, ev.carried)]
        children.append(dict(child=b, birth=i, parent_role="source" if e.source == w else "anchor",
                             parent_even=w in prior, flips=flips, last=last, cause=cause,
                             used=use, moves=own, later_moves=subsequent, next_birth=also,
                             child_q48=q(s,b)))
    assert len(children) == int(record["direct_count"]) > 0
    assert int(any(row["next_birth"] for row in children)) == int(record["w_next"])
    info = dict(world=record["world"], arm=record["arm"], rep=int(record["rep"]), w=w,
                trace_sha256=record["trace_sha256"], children=children)
    if any(row["next_birth"] for row in children):
        info["changes"] = [astuple(ev)[1:8] for ev, _, _ in history]
    return info


def run(out):
    original = json.loads((out/"UC4P_audit.json").read_bytes())
    assert original["verified"]
    for path, expected in original["sha256"].items():
        assert sha((out/path).read_bytes()) == expected
    starts = {}
    for line in (out/"UC4P_births.jsonl").read_text().splitlines():
        rec = json.loads(line)
        for arm, c, state, _, _ in setups(rec):
            starts[rec["world"],arm] = c, state
    series = []
    counts = defaultdict(Counter)
    with gzip.open(out/"UC4P_paths.csv.gz", "rt") as stream:
        for record in csv.DictReader(stream):
            if record["mode"] != "natural" or record["w_hit"] != "1":
                continue
            arm = record["arm"]
            result = ordering(*starts[record["world"],arm], record)
            series.append(result)
            kids = result["children"]
            count = counts[arm]
            count.update(hits=1, children=len(kids))
            for name, rule in (
                    ("already_protected", lambda x: x["last"] <= 24),
                    ("last_flip_bud", lambda x: x["cause"] == "bud"),
                    ("parent_protected", lambda x: x["parent_even"]),
                    ("only_anchor", lambda x: not x["moves"]),
                    ("moves", lambda x: x["moves"]),
                    ("after", lambda x: x["later_moves"]),
                    ("stable_move", lambda x: x["last"] <= 24 and x["moves"]),
                    ("protected_pair", lambda x: x["parent_even"] and x["later_moves"]),
                    ("next", lambda x: x["next_birth"]),
                    ("prior_to_next", lambda x: any(t > x["last"] for t, _ in x["next_birth"]))):
                count[name] += int(any(rule(x) for x in kids))
    assert len(series) == original["w_hits"]["natural"]
    data = dict(post_hoc=True, path_counts=counts, hits=series, script_sha256=sha(Path(__file__).read_bytes()))
    (out/"UC4P_timing.json").write_text(json.dumps(data, ensure_ascii=False, sort_keys=True,
                                                   separators=(",", ":"))+"\n")
    print(compact(counts))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    run(Path(sys.argv[1]))
