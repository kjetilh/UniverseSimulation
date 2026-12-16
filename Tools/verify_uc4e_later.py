"""Replay the UC4E later-birth selection and independent helper interventions."""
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
from Tools.run_local_growth_candidate import initialize
from Tools.verify_uc3g import check, compact, core, pack, sha
from Tools.verify_uc4e import MODES, log_event, project, replay


def extract(record, n, i, offset=202612180000, prefix="late"):
    name = f"{prefix}{n}-{i:02d}"
    seed = offset + 1000*n + i
    check(record["n"] == n and record["seed"] == seed, f"{name}: wrong seed or size")
    state, rng, _ = initialize(dict(run_id=name, role="candidate", n=n, seed=seed, units=n//4))
    digest = hashlib.sha256()
    found = {}
    while state.ticks < 512 and state.attempts < 4096 and any(state.adjacency[h] for h in state.units):
        event = law.attempt_step(state, rng)
        log_event(digest, event)
        if event.born is None or state.ticks < n//2:
            continue
        w = event.born
        neighbors = state.adjacency[w]
        check(neighbors == {event.source, event.carried}, "Wrong incident edges at later birth")
        if "free" not in found:
            found["free"] = dict(world=name+"-free", state=pack(law.clone_state(state)),
                                 actor=event.unit_index,
                                 w=w, u=event.source, v=event.carried, helper=None)
        helper = next((j for j, h in enumerate(state.units) if h in neighbors), None)
        if helper is not None:
            u = state.units[helper]
            v, = neighbors - {u}
            found["pair"] = dict(world=name+"-pair", state=pack(state), actor=event.unit_index,
                                 w=w, u=u, v=v, helper=helper)
            break
    check(record["trace"] == digest.hexdigest() and record["attempts"] == state.attempts
          and record["ticks"] == state.ticks and compact(found) == compact(record["found"]),
          f"{name}: prefix digest or selected checkpoints")
    return found


def make_starts(found):
    for kind, rec in found.items():
        snapshot = rec["state"]
        parent = law.make_state(snapshot["nodes"], snapshot["edges"], snapshot["units"],
                                snapshot["next_node_id"])
        parent.attempts, parent.ticks = snapshot["attempts"], snapshot["ticks"]
        w, u, v = rec["w"], rec["u"], rec["v"]
        local = project(parent, w)
        actor = local.units.index(w)
        if kind == "free":
            yield "free", (local, actor, None, rec)
            continue
        initial_core = core(local.adjacency, local.adjacency)
        restored = []
        for arm, anchor in (("other", v), ("help", w)):
            state = law.clone_state(parent)
            y = state.next_node_id
            law.apply_event(state, rec["helper"], "bud", anchor)
            check(law.edge_set(state) == law.edge_set(parent) | {(u,y), (anchor,y)}
                  and state.units[rec["actor"]] == w and state.units[rec["helper"]] == y,
                  "Unexpected helper intervention")
            view = project(state, w)
            check(core(view.adjacency, view.adjacency) == initial_core | {y}
                  and view.units[actor] == w and len(view.adjacency[w]) == 2 + (arm == "help"),
                  "Wrong projected core or actor")
            undo = law.clone_state(state)
            law.apply_event(undo, rec["helper"], "collapse", u)
            check(undo.adjacency == parent.adjacency and undo.units == parent.units,
                  "Undo failed to restore parent")
            restored.append(pack(undo))
            yield arm, (view, actor, y, rec)
        check(restored[0] == restored[1], "Helper arms differ after undo")


def check_paired_null(start, actor, y, rec, row):
    s = law.clone_state(start)
    w, u = rec["w"], rec["u"]
    helper = s.units.index(y)
    q0 = len(s.adjacency[w]) - s.units.count(w)
    digest = hashlib.sha256()
    first = law.apply_event(s, helper, "collapse", u)
    log_event(digest, first)
    check(first.removed == y and y not in s.adjacency and s.units[actor] == w
          and s.adjacency[w] == {u, rec["v"]} and s.units.count(w) == 1,
          "Null must first remove Y and expose W")
    change = (q0 - (len(s.adjacency[w]) - s.units.count(w))) % 2
    check(bool(change) == (first.carried == w) == (row["arm"] == "help"),
          "Incorrect parity after Y collapse")
    last = law.apply_event(s, actor, "collapse", u)
    log_event(digest, last)
    check(last.removed == w and w not in s.adjacency, "Null must remove W on step two")
    expected = dict(seed=int(sha(f"UC4E/{rec['world']}/{row['rep']}/null".encode())[:16], 16),
                    initial_q=q0, third=0 if q0 == 2 else -1, departure=-1,
                    flip=1 if change else -1, collapse=2, first_relief="", first_relief_tick=-1,
                    state16="collapsed", state48="collapsed", used16=0, used48=0, ticks=2,
                    attempts=2, trace_sha256=digest.hexdigest())
    for key, value in expected.items():
        check(row[key] == str(value), f"{rec['world']}/{row['arm']}: null {key}")
    return 2


def external_third(start, rec, row):
    """Locate the first third neighbour before departure directly in the natural prefix."""
    w = rec["w"]
    if row["mode"] != "natural" or len(start.adjacency[w]) >= 3:
        return ""
    state = law.clone_state(start)
    rng = random.Random(int(row["seed"]))
    t = 0
    for _ in range(int(row["attempts"])):
        event = law.attempt_step(state, rng)
        if not event.changed:
            continue
        t += 1
        if event.source == w:
            break
        if len(state.adjacency[w]) >= 3:
            check((event.kind == "bud" and event.carried == w) or
                  (event.kind == "slide" and event.target == w), "Unexpected third-neighbour event")
            return event.kind
        if t == 16:
            break
        if event.kind == "cut":
            state = project(state, w)
    return ""


def verify(folder):
    schedule = {f"late{n}-{i:02d}":(n,i) for n in (64,96) for i in range(40)}
    starts = {}
    for line in (folder/"UC4E_later_births.jsonl").read_text().splitlines():
        record = json.loads(line)
        name = record["world"]
        check(name in schedule, f"Unknown or duplicate prefix {name}")
        found = extract(record, *schedule.pop(name))
        for arm, start in make_starts(found):
            starts[name,arm] = start
    check(not schedule, "Missing later-birth prefixes")
    expected = {(world,arm,mode,str(rep)) for world,arm in starts for mode in MODES for rep in range(8)}
    modes, external = Counter(), Counter()
    attempts = 0
    with gzip.open(folder/"UC4E_later_paths.csv.gz", "rt", newline="") as stream:
        for row in csv.DictReader(stream):
            key = tuple(row[k] for k in ("world","arm","mode","rep"))
            check(key in expected, f"Unexpected or duplicate path {key}")
            expected.remove(key)
            name, arm, mode, _ = key
            start, actor, y, rec = starts[name,arm]
            if y is not None and mode == "null":
                attempts += check_paired_null(start, actor, y, rec, row)
            else:
                attempts += replay(start, actor, y, rec, row)
            cause = external_third(start, rec, row)
            check(cause == row["external_third"], f"{key}: wrong external third neighbour")
            if cause:
                external[arm+"/"+cause] += 1
            modes[mode] += 1
    check(not expected, f"Missing {len(expected)} paths")
    print(compact(dict(verified=True, prefixes=80, starts=Counter(a for _,a in starts),
                       paths=sum(modes.values()), by_mode=modes, attempts=attempts, external=external)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    verify(parser.parse_args().folder)
