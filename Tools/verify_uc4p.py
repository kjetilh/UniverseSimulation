"""Replay UC4P from the seed schedule without importing its outcome observer."""
import argparse
from collections import Counter
import csv
import gzip
import hashlib
import json
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from Tools import local_growth_candidate as law
from Tools.verify_uc3g import check, compact, component, sha
from Tools.verify_uc4e import project
from Tools.verify_uc4e_later import extract

MODES = ("null", "positive", "natural")
REPS = 16
METRICS = ("w_bud", "w_even", "w_active", "w_used", "w_hit", "w_source", "w_anchor",
           "union_hit", "all_hit", "w_both", "w_next", "direct_count", "union_count",
           "all_count", "protected_source", "protected_anchor")


def ledger(state):
    units = Counter(state.units)
    return {v: len(ns) - units[v] for v, ns in state.adjacency.items()}


def setups(found):
    """Apply interventions to the full prefix, verify the split, then project once."""
    for key, arms in (("free", ("free",)), ("pair", ("other", "help", "double"))):
        if key not in found:
            continue
        rec = found[key]
        saved = rec["state"]
        parent = law.make_state(saved["nodes"], saved["edges"], saved["units"], saved["next_node_id"])
        parent.attempts, parent.ticks = saved["attempts"], saved["ticks"]
        u, w, v, j = (rec[k] for k in ("u", "w", "v", "helper"))
        v_odd = ledger(parent)[v] % 2
        for arm in arms:
            s = law.clone_state(parent)
            edges, hosts = set(law.edge_set(parent)), parent.units.copy()
            count = 0
            if arm != "free":
                anchor = v if arm == "other" else w
                y = parent.next_node_id
                law.apply_event(s, j, "bud", anchor)
                law.apply_event(s, j, "bud", w if arm == "double" else u)
                hosts[j] = w if arm == "double" else y
                law.apply_event(s, j, "collapse", hosts[j])
                edges.update(((anchor, y), (u, y)))
                count = 3
            check(law.edge_set(s) == edges and s.units == hosts and
                  s.ticks == parent.ticks + count and s.attempts == parent.attempts + count
                  and s.next_node_id == parent.next_node_id + (2 if count else 0), "Setup mismatch")
            part = component(s.adjacency, w)
            actor = sum(h in part for h in hosts[:rec["actor"]])
            state = project(s, w)
            check(state.units[actor] == w and state.units == [h for h in hosts if h in part]
                  and set(state.adjacency) == part, "Wrong projection or actor")
            yield arm, (state, actor, w, u, v), v_odd


def active_cores(state):
    """Erase leaves synchronously; require a movable unit anywhere in the original component."""
    adj = state.adjacency
    live = {}
    for h in state.units:
        if adj[h] and h not in live:
            live.update(dict.fromkeys(component(adj, h), h))
    keep = set(live)
    while keep:
        retained = {x for x in keep if len(adj[x] & keep) >= 2}
        if retained == keep:
            break
        keep = retained
    return {x: live[x] for x in keep}


def indicators(s, w, v, births, used):
    even = {x for x, q in ledger(s).items() if q % 2 == 0}
    core = active_cores(s)
    early = {x: (src, anchor, protected) for t, x, src, anchor, protected in births if t <= 24}
    direct = {x for x, (src, anchor, _) in early.items() if w in (src, anchor)}
    union = direct | {x for x, (src, anchor, _) in early.items() if v in (src, anchor)}
    hits = even & core.keys() & used & early.keys()
    kids = direct & hits
    sources = {x for x in kids if early[x][0] == w}
    anchors = kids - sources
    active_even = even & core.keys()
    both = w in active_even and any(core[x] == core[w] for x in kids)
    further = any(t > 24 and x in active_even and (src in kids or anchor in kids)
                  for t, x, src, anchor, _ in births)
    return dict(w_bud=int(bool(direct)), w_even=int(bool(direct & even)),
                w_active=int(bool(direct & active_even)), w_used=int(bool(direct & core.keys() & used)),
                w_hit=int(bool(kids)), w_source=int(bool(sources)), w_anchor=int(bool(anchors)),
                union_hit=int(bool(union & hits)), all_hit=int(bool(hits)), w_both=int(both),
                w_next=int(further), direct_count=len(kids), union_count=len(union & hits),
                all_count=len(hits), protected_source=int(any(early[x][2] for x in sources)),
                protected_anchor=int(any(early[x][2] for x in anchors)), final_p=len(even))


def reference(mode, first_id, u, w):
    if mode == "null":
        return [("bud", u), ("collapse", w)] * 24
    return ([("bud", u), ("bud", u), ("collapse", u)] +
            [("bud", first_id), ("collapse", u)] * 22 + [("bud", w)])


def update(q, e, state):
    """Account for all changes in degree minus occupancy, checking each involved vertex."""
    src, dst, side = e.source, e.target, e.carried
    if e.kind == "bud":
        check(dst == e.born and dst not in q, "Reused birth ID")
        q[src] += 2
        q[side] += 1
        q[dst] = 1
    elif e.kind == "collapse":
        check(src == e.removed and q.pop(src) == 1 and src not in state.adjacency, "Illegal collapse")
        q[dst] -= 2
        q[side] -= 1
    elif e.kind == "cut":
        q[dst] -= 2
    else:
        check(e.kind == "slide", "Unknown event")
    for v in (src, dst, side):
        if v is not None and v != e.removed:
            check(q[v] == len(state.adjacency[v]) - state.units.count(v), "Local q imbalance")


def replay(start, mode, seed):
    state, actor, w, u, v = start
    s = law.clone_state(state)
    rng = random.Random(seed)
    plan = reference(mode, s.next_node_id, u, w) if mode != "natural" else None
    q = ledger(s)
    initial_p = sum(value % 2 == 0 for value in q.values())
    used, births = set(), []
    t = attempts = 0
    digest = hashlib.sha256()
    while t < 48 and any(s.adjacency[h] for h in s.units):
        check(attempts < 16384, "Attempt cap reached")
        e = law.attempt_step(s, rng) if plan is None else law.apply_event(s, actor, *plan[t])
        attempts += 1
        # StepEvent has only scalar fields, in dataclass definition order.
        digest.update((compact(tuple(vars(e).values())) + "\n").encode())
        if not e.changed:
            continue
        t += 1
        if e.kind == "bud":
            births.append((t, e.born, e.source, e.carried, w in q and q[w] % 2 == 0))
        if t > 24:
            used.update((e.source, e.target))
            if e.kind == "bud":
                used.add(e.carried)
        update(q, e, s)
    check(s.attempts == state.attempts + attempts and s.ticks == state.ticks + t
          and len(s.units) == len(state.units) and s.next_node_id == state.next_node_id + len(births)
          and ledger(s) == q, "Final counters or ledger mismatch")
    results = indicators(s, w, v, births, used)
    if plan is not None:
        check(t == 48 and results["w_hit"] == int(mode == "positive"), "Reference failed")
    return dict(ticks=t, attempts=attempts, trace_sha256=digest.hexdigest(),
                initial_p=initial_p, **results)


def compare(actual, expected, label):
    check(actual is not None and actual.keys() == expected.keys(), f"{label}: missing row or schema mismatch")
    for key, value in expected.items():
        if actual[key] != str(value):
            raise ValueError(f"{label}: {key} {actual[key]!r} != {value!r}")


def verify(out: Path):
    schedule = {f"p{n}-{i:02d}": (n, i) for n in (64, 96) for i in range(128)}
    starts, totals = {}, {}
    prefix_attempts = 0
    with (out / "UC4P_births.jsonl").open() as stream:
        for line in stream:
            rec = json.loads(line)
            world = rec["world"]
            check(world in schedule, f"Duplicate or unplanned prefix {world}")
            n, i = schedule.pop(world)
            found = extract(rec, n, i, 202612230000, "p")
            prefix_attempts += rec["attempts"]
            for arm, start, v_odd in setups(found):
                starts[world, arm] = start
                totals[world, arm] = dict(world=world, n=n, arm=arm, v_odd=v_odd,
                                          initial_p=sum(x % 2 == 0 for x in ledger(start[0]).values()),
                                          **dict.fromkeys(METRICS, 0))
    check(not schedule, "Missing prefixes")
    attempts, counts, hits, replays = Counter(), Counter(), Counter(), Counter()
    with gzip.open(out / "UC4P_paths.csv.gz", "rt", newline="") as stream:
        rows = csv.DictReader(stream)
        for mode in MODES:
            for (world, arm), start in starts.items():
                result = None
                for rep in range(REPS):
                    seed = int(sha(f"UC4P/{world}/{rep}/{mode}".encode())[:16], 16)
                    # References are fixed legal sequences independent of seed.
                    # Compare every replicate with the reconstructed trace for its own setup.
                    if rep == 0 or mode == "natural":
                        result = replay(start, mode, seed)
                        replays[mode] += 1
                    expected = dict(world=world, arm=arm, rep=rep, mode=mode, seed=seed, **result)
                    compare(next(rows, None), expected, f"{world}/{arm}/{mode}/{rep}")
                    counts[mode] += 1
                    attempts[mode] += result["attempts"]
                    hits[mode] += result["w_hit"]
                    if mode == "natural":
                        total = totals[world, arm]
                        for k in METRICS:
                            total[k] += result[k]
        check(next(rows, None) is None, "Unexpected extra path")
    with (out / "UC4P_worlds.csv").open(newline="") as stream:
        for row in csv.DictReader(stream):
            key = row["world"], row["arm"]
            check(key in totals, f"Duplicate or unplanned world/arm {key}")
            compare(row, totals.pop(key), str(key))
    check(not totals, "Missing world-level rows")
    names = ("UC4P_births.jsonl", "UC4P_paths.csv.gz", "UC4P_worlds.csv")
    audit = dict(verified=True, prefixes=256, prefix_attempts=prefix_attempts,
                 starts=Counter(a for _, a in starts), world_rows=len(starts),
                 paths=sum(counts.values()), by_mode=counts, w_hits=hits,
                 attempts=sum(attempts.values()), attempts_by_mode=attempts,
                 replays_by_mode=replays,
                 sha256={name: sha((out / name).read_bytes()) for name in names})
    (out / "UC4P_audit.json").write_text(json.dumps(audit, indent=2, sort_keys=True) + "\n")
    return audit


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    print(compact(verify(parser.parse_args().out)))
