"""Replay UC4E from its tree seeds and check every node-centred path independently."""
import argparse
from collections import Counter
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
from Tools import local_growth_candidate as law
from Tools.run_local_growth_candidate import initialize
from Tools.verify_uc3g import check, compact, component, core, pack, sha

ARMS = ("bare_on", "bare_off", "two_on", "two_off", "three_on", "three_off")
MODES = ("null", "positive", "natural")


def log_event(digest, event):
    digest.update((compact(astuple(event)) + "\n").encode())


def replay_prefix(record):
    n, i, name = record["n"], record["index"], record["world"]
    seed = 202612160000 + 1000*n + i
    check(name == f"e{n}-{i:02d}" and record["seed"] == seed, f"{name}: seed schedule")
    state, rng, _ = initialize(dict(run_id=name, role="candidate", n=n, seed=seed, units=n//4))
    digest = hashlib.sha256()
    born = False
    while state.attempts < 4096 and any(state.adjacency[v] for v in state.units):
        event = law.attempt_step(state, rng)
        log_event(digest, event)
        if event.born is not None:
            born = True
            check((event.born, event.source, event.carried, event.unit_index) ==
                  tuple(record[k] for k in ("w", "u", "v", "actor")), f"{name}: first birth")
            check(compact(pack(state)) == compact(record["state"]), f"{name}: birth snapshot")
            break
    check(born == ("state" in record) and record["attempts"] == state.attempts and
          record["prefix_sha256"] == digest.hexdigest(), f"{name}: prefix or exclusion")
    return state if born else None


def project(state, w):
    """Retain W's component, preserving unit order and the global birth counter."""
    part = component(state.adjacency, w)
    if len(part) == len(state.adjacency):
        return state
    return law.GrowthState({v: state.adjacency[v].copy() for v in part},
                           [h for h in state.units if h in part],
                           state.ticks, state.attempts, state.next_node_id)


def setup(start, rec, arm):
    w, u, v, actor = (rec[k] for k in ("w", "u", "v", "actor"))
    target = w if arm.endswith("_on") else u
    ops = [("bud", u), ("collapse", target)]
    expected_edges = set(law.edge_set(start))
    y = None
    if not arm.startswith("bare"):
        anchor = w if arm.startswith("three") else v
        y = start.next_node_id + 1
        expected_edges.update({(anchor, y), (u, y)})
        ops = [("bud", u), ("collapse", u), ("bud", anchor), ("bud", u),
               ("collapse", u), ("bud", w), ("collapse", target)]
    state = law.clone_state(start)
    for kind, destination in ops:
        law.apply_event(state, actor, kind, destination)
    expected_units = list(start.units)
    expected_units[actor] = target
    check(state.units == expected_units and law.edge_set(state) == expected_edges and
          state.ticks == start.ticks + len(ops) and state.attempts == start.attempts + len(ops)
          and state.next_node_id == start.next_node_id + (1 if y is None else 4), "Setup mismatch")
    before = core(start.adjacency, component(start.adjacency, w))
    local_actor = sum(host in component(state.adjacency, w) for host in state.units[:actor])
    local = project(state, w)
    check(core(local.adjacency, local.adjacency) == before | ({y} if y is not None else set()),
          "Unexpected component core after intervention")
    return local, local_actor, y


def reference_path(mode, source, u, w, y):
    if mode == "positive":
        other = u if source == w else w
        return [("bud", other), ("collapse", source)] * 24
    # Follow a route through Y when present. Each move uses a bud and a
    # collapse, except for the actual deletions of Y and W.
    path = []
    if y is not None:
        if source == w:
            path.extend([("bud", u), ("collapse", u)])
        path.extend([("bud", y), ("collapse", y), ("collapse", u)])
        source = u
    if source == u:
        path.extend([("bud", w), ("collapse", w)])
    return path + [("collapse", u)]


def can_collapse(state, w):
    if len(state.adjacency[w]) != 2 or state.units.count(w) != 1:
        return False
    a, b = state.adjacency[w]
    return a in state.adjacency[b]


def replay(start, actor, y, rec, row):
    w, u = rec["w"], rec["u"]
    mode = row["mode"]
    seed = int(sha(f"UC4E/{rec['world']}/{row['rep']}/{mode}".encode())[:16], 16)
    rng = random.Random(seed)
    state = law.clone_state(start)
    plan = reference_path(mode, state.units[actor], u, w, y) if mode != "natural" else []
    digest = hashlib.sha256()
    q0 = len(state.adjacency[w]) - state.units.count(w)
    exposed = can_collapse(state, w)
    first = dict(third=0 if len(state.adjacency[w]) >= 3 else -1, flip=-1, departure=-1,
                 collapse=-1, first_relief="", first_relief_tick=-1)
    visits = set()
    attempts = t = 0
    results = dict(seed=seed, initial_q=q0)
    for horizon in (16, 48):
        while (t < horizon and attempts < 16384 and w in state.adjacency
               and state.adjacency[w] and state.units):
            degree, count = len(state.adjacency[w]), state.units.count(w)
            if mode == "natural":
                e = law.attempt_step(state, rng)
            else:
                e = law.apply_event(state, actor, *plan[t])
            attempts += 1
            log_event(digest, e)
            if not e.changed:
                continue
            t += 1
            if w == e.source or w == e.target or (e.kind == "bud" and w == e.carried):
                visits.add(t)
            if w not in state.adjacency:
                check(e.removed == w and degree == 2 and count == 1 and
                      (q0 % 2 or first["flip"] > 0), "Invalid collapse")
                first["collapse"] = t
                break
            if e.kind == "cut":
                state = project(state, w)
            parity_change = (degree + count + len(state.adjacency[w]) + state.units.count(w)) % 2
            check(bool(parity_change) == (e.carried == w and e.kind in ("bud", "collapse")),
                  "Unexpected parity transition")
            if parity_change and first["flip"] == -1:
                first["flip"] = t
            if first["third"] == -1 and len(state.adjacency[w]) >= 3:
                first["third"] = t
            if first["departure"] == -1 and e.source == w:
                first["departure"] = t
            if exposed and not can_collapse(state, w):
                first["first_relief_tick"] = t
                first["first_relief"] = ("departure_" if e.source == w else "external_") + e.kind
                exposed = False
        if w not in state.adjacency:
            status = "collapsed"
        elif not state.adjacency[w] or not state.units:
            status = "inactive"
        elif t < horizon:
            status = "cap"
        else:
            status = "core" if w in core(state.adjacency, state.adjacency) else "outside"
        used = status == "core" and not visits.isdisjoint(range(horizon//2+1, horizon+1))
        results[f"state{horizon}"] = status
        results[f"used{horizon}"] = int(used)
        if mode != "natural":
            check((status, used) == (("core", True) if mode == "positive" else ("collapsed", False)),
                  f"Failed reference {mode} at {horizon}")
    results.update(first, ticks=t, attempts=attempts, trace_sha256=digest.hexdigest())
    for field, value in results.items():
        check(row[field] == str(value),
              f"{rec['world']}/{row['arm']}/{mode}/{row['rep']}: {field} {row[field]!r} != {value!r}")
    return attempts


def verify(folder):
    records = {}
    starts = {}
    schedule = {f"e{n}-{i:02d}" for n in (16,32) for i in range(64)}
    for line in (folder/"UC4E_births.jsonl").read_text().splitlines():
        rec = json.loads(line)
        world = rec["world"]
        check(world in schedule and world not in records, "Duplicate or unexpected world")
        records[world] = rec
        state = replay_prefix(rec)
        if state is not None:
            for arm in ARMS:
                starts[world,arm] = setup(state,rec,arm)
    check(set(records) == schedule, "Incomplete 128-world prefix schedule")
    expected = {(world,arm,mode,str(rep)) for world,arm in starts for mode in MODES for rep in range(8)}
    attempts = 0
    counts = Counter()
    with gzip.open(folder/"UC4E_paths.csv.gz", "rt", newline="") as f:
        for row in csv.DictReader(f):
            key = tuple(row[k] for k in ("world","arm","mode","rep"))
            check(key in expected, f"Duplicate or unexpected path {key}")
            expected.remove(key)
            world, arm, mode, _ = key
            attempts += replay(*starts[world,arm], records[world], row)
            counts[mode] += 1
    check(not expected, f"{len(expected)} missing paths")
    print(compact(dict(verified=True, prefixes=len(records), births=len(starts)//len(ARMS),
                       setups=len(starts), paths=sum(counts.values()), by_mode=dict(counts),
                       attempts=attempts)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    verify(parser.parse_args().folder)
